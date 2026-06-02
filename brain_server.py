"""
AURIX Brain Server - Main Flask Application
Handles device registration, query processing, and result storage
"""
import os
import sys
import json
import hmac
import hashlib
import time
from datetime import datetime, timedelta
from functools import wraps
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS
import secrets
import wikipedia
from duckduckgo_search import DDGS

from models import db, Device, SearchQuery, Command, SystemLog

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'sqlite:///aurix_brain.db'  # Local SQLite for development
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_SORT_KEYS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Initialize extensions
db.init_app(app)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Settings
ENABLE_REGISTRATION = os.getenv('ENABLE_REGISTRATION', 'true').lower() == 'true'
MAX_DEVICES = int(os.getenv('MAX_DEVICES', '100'))
API_TIMEOUT = int(os.getenv('API_TIMEOUT', '30'))


def log_system(level, message):
    """Log system messages to database"""
    with app.app_context():
        log_entry = SystemLog(log_level=level, message=message)
        db.session.add(log_entry)
        db.session.commit()
    print(f"[{level}] {message}")


def verify_device_signature(api_key, device_id, timestamp_str, signature):
    """Verify HMAC signature for request authentication"""
    try:
        timestamp = int(timestamp_str)
        # Check if timestamp is not too old (5 minute window)
        current_time = int(datetime.utcnow().timestamp())
        if abs(current_time - timestamp) > 300:
            return False, "Timestamp expired"
        
        # Verify signature
        message = api_key + device_id + timestamp_str
        expected_sig = hmac.new(
            api_key.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(signature, expected_sig):
            return False, "Invalid signature"
        
        return True, "Valid"
    except Exception as e:
        return False, str(e)


def require_auth(f):
    """Decorator to check API authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        device_id = request.headers.get('X-Device-ID')
        timestamp = request.headers.get('X-Timestamp')
        signature = request.headers.get('X-Signature')
        
        if not all([api_key, device_id, timestamp, signature]):
            return jsonify({'status': 'error', 'message': 'Missing authentication headers'}), 401
        
        # Verify signature
        valid, msg = verify_device_signature(api_key, device_id, timestamp, signature)
        if not valid:
            return jsonify({'status': 'error', 'message': msg}), 401
        
        # Verify device exists
        device = Device.query.filter_by(api_key=api_key, id=device_id).first()
        if not device:
            return jsonify({'status': 'error', 'message': 'Device not found'}), 401
        
        if not device.is_active:
            return jsonify({'status': 'error', 'message': 'Device is inactive'}), 403
        
        # Update last active time
        device.last_active = datetime.utcnow()
        db.session.commit()
        
        return f(device, *args, **kwargs)
    
    return decorated_function


# ==================== AUTH ENDPOINTS ====================

@app.route('/auth/register', methods=['POST'])
def register_device():
    """Register a new device with the brain server"""
    if not ENABLE_REGISTRATION:
        return jsonify({
            'status': 'error',
            'message': 'New device registrations are currently disabled'
        }), 403
    
    try:
        data = request.get_json()
        device_name = data.get('device_name', 'Unknown Device')
        
        # Check device limit
        device_count = Device.query.count()
        if device_count >= MAX_DEVICES:
            return jsonify({
                'status': 'error',
                'message': f'Server has reached maximum device limit ({MAX_DEVICES})'
            }), 429
        
        # Generate unique credentials
        api_key = secrets.token_urlsafe(32)
        device = Device(
            device_name=device_name,
            api_key=api_key
        )
        
        db.session.add(device)
        db.session.commit()
        
        log_system('INFO', f'Device registered: {device_name} (ID: {device.id})')
        
        return jsonify({
            'status': 'success',
            'message': 'Device registered successfully',
            'device_id': device.id,
            'api_key': api_key,
            'device_name': device.device_name
        }), 200
    
    except Exception as e:
        log_system('ERROR', f'Registration error: {str(e)}')
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ==================== QUERY ENDPOINTS ====================

@app.route('/process_query', methods=['POST'])
@require_auth
def process_query(device):
    """Process a query and return results"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'status': 'error', 'message': 'Empty query'}), 400
        
        start_time = time.time()
        result = None
        query_type = 'unknown'
        status = 'failed'
        
        # Try Wikipedia first for better results
        try:
            wikipedia.set_lang("en")
            page = wikipedia.page(query, auto_suggest=False)
            summary = wikipedia.summary(query, sentences=3, auto_suggest=False)
            result = {
                'text': summary,
                'title': page.title,
                'source': 'Wikipedia',
                'images': page.images[:5] if hasattr(page, 'images') else []
            }
            query_type = 'wikipedia'
            status = 'success'
        except (wikipedia.DisambiguationError, wikipedia.PageError):
            # Fallback to DuckDuckGo
            try:
                with DDGS() as ddgs:
                    results = ddgs.text(query, safesearch='Moderate', max_results=1)
                    if results:
                        first_result = next(results, None)
                        if first_result:
                            result = {
                                'text': first_result['body'],
                                'title': first_result.get('title', query),
                                'source': 'DuckDuckGo',
                                'images': []
                            }
                            query_type = 'duckduckgo'
                            status = 'success'
            except Exception as e:
                print(f"DuckDuckGo error: {e}")
        except Exception as e:
            print(f"Wikipedia error: {e}")
        
        # Calculate response time
        response_time_ms = int((time.time() - start_time) * 1000)
        
        # Store query in database
        search_query = SearchQuery(
            device_id=device.id,
            query_text=query,
            result_text=result.get('text') if result else None,
            result_title=result.get('title') if result else None,
            result_source=result.get('source') if result else None,
            query_type=query_type,
            status=status,
            response_time_ms=response_time_ms
        )
        
        db.session.add(search_query)
        db.session.commit()
        
        if result:
            return jsonify({
                'status': 'success',
                'data': result,
                'query_id': search_query.id,
                'response_time_ms': response_time_ms
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Could not find information about this query',
                'query_id': search_query.id
            }), 404
    
    except Exception as e:
        log_system('ERROR', f'Query processing error: {str(e)}')
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ==================== COMMAND ENDPOINTS ====================

@app.route('/send_command', methods=['POST'])
@require_auth
def send_command(device):
    """Receive a single command from a device"""
    try:
        data = request.get_json()
        command_text = data.get('command', '').strip()
        timestamp = data.get('timestamp')
        
        if not command_text:
            return jsonify({'status': 'error', 'message': 'Empty command'}), 400
        
        # Store command
        command = Command(
            device_id=device.id,
            command_text=command_text,
            status='received'
        )
        
        db.session.add(command)
        db.session.commit()
        
        log_system('INFO', f'Command received from {device.device_name}: {command_text[:50]}')
        
        return jsonify({
            'status': 'success',
            'message': 'Command received',
            'command_id': command.id
        }), 200
    
    except Exception as e:
        log_system('ERROR', f'Command error: {str(e)}')
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/send_commands', methods=['POST'])
@require_auth
def send_commands(device):
    """Receive multiple commands from a device"""
    try:
        data = request.get_json()
        
        if not isinstance(data, list):
            return jsonify({'status': 'error', 'message': 'Expected array of commands'}), 400
        
        command_ids = []
        for cmd_data in data:
            command_text = cmd_data.get('command', '').strip()
            if command_text:
                command = Command(
                    device_id=device.id,
                    command_text=command_text,
                    status='received'
                )
                db.session.add(command)
                command_ids.append(command_text[:50])
        
        db.session.commit()
        
        log_system('INFO', f'Batch commands received from {device.device_name}: {len(command_ids)} commands')
        
        return jsonify({
            'status': 'success',
            'message': f'Received {len(command_ids)} commands',
            'count': len(command_ids)
        }), 200
    
    except Exception as e:
        log_system('ERROR', f'Batch command error: {str(e)}')
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ==================== API ENDPOINTS ====================

@app.route('/api/devices', methods=['GET'])
def get_devices():
    """Get all registered devices"""
    try:
        devices = Device.query.order_by(Device.last_active.desc()).all()
        return jsonify({
            'status': 'success',
            'data': [device.to_dict() for device in devices],
            'total': len(devices)
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/devices/<device_id>', methods=['GET'])
def get_device(device_id):
    """Get details of a specific device"""
    try:
        device = Device.query.get(device_id)
        if not device:
            return jsonify({'status': 'error', 'message': 'Device not found'}), 404
        
        return jsonify({
            'status': 'success',
            'data': device.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/devices/<device_id>/queries', methods=['GET'])
def get_device_queries(device_id):
    """Get all queries from a specific device"""
    try:
        device = Device.query.get(device_id)
        if not device:
            return jsonify({'status': 'error', 'message': 'Device not found'}), 404
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        
        queries = SearchQuery.query.filter_by(device_id=device_id)\
            .order_by(SearchQuery.timestamp.desc())\
            .paginate(page=page, per_page=per_page)
        
        return jsonify({
            'status': 'success',
            'data': [query.to_dict() for query in queries.items],
            'total': queries.total,
            'page': page,
            'pages': queries.pages
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/queries', methods=['GET'])
def get_all_queries():
    """Get all queries across all devices"""
    try:
        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 100, type=int)
        
        # Filter by status if provided
        status = request.args.get('status')
        query_obj = SearchQuery.query.order_by(SearchQuery.timestamp.desc())
        
        if status:
            query_obj = query_obj.filter_by(status=status)
        
        queries = query_obj.paginate(page=page, per_page=per_page)
        
        return jsonify({
            'status': 'success',
            'data': [query.to_dict() for query in queries.items],
            'total': queries.total,
            'page': page,
            'pages': queries.pages
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get server statistics"""
    try:
        device_count = Device.query.count()
        active_devices = Device.query.filter_by(is_active=True).count()
        query_count = SearchQuery.query.count()
        command_count = Command.query.count()
        
        # Get stats for last 24 hours
        yesterday = datetime.utcnow() - timedelta(days=1)
        queries_24h = SearchQuery.query.filter(SearchQuery.timestamp >= yesterday).count()
        commands_24h = Command.query.filter(Command.timestamp >= yesterday).count()
        
        # Calculate average response time
        avg_response = db.session.query(db.func.avg(SearchQuery.response_time_ms)).scalar() or 0
        
        return jsonify({
            'status': 'success',
            'data': {
                'total_devices': device_count,
                'active_devices': active_devices,
                'total_queries': query_count,
                'total_commands': command_count,
                'queries_24h': queries_24h,
                'commands_24h': commands_24h,
                'avg_response_time_ms': float(avg_response)
            }
        }), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'AURIX Brain Server'
    }), 200


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'status': 'error', 'message': 'Internal server error'}), 500


# ==================== APP INITIALIZATION ====================

def init_db():
    """Initialize database"""
    with app.app_context():
        db.create_all()
        print("Database initialized")


if __name__ == '__main__':
    init_db()
    
    # Determine if running in production
    is_production = os.getenv('ENVIRONMENT') == 'production'
    
    if is_production:
        # Production: use gunicorn (handled by Render)
        print("Running in production mode")
    else:
        # Development: run Flask development server
        app.run(
            host='0.0.0.0',
            port=int(os.getenv('PORT', 5000)),
            debug=os.getenv('DEBUG', 'false').lower() == 'true'
        )
