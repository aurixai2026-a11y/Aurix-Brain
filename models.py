"""
Database models for AURIX Brain Server
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()


class Device(db.Model):
    """Registered device/user model"""
    __tablename__ = 'devices'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    device_name = db.Column(db.String(255), nullable=False)
    api_key = db.Column(db.String(64), unique=True, nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_active = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    queries = db.relationship('SearchQuery', backref='device', lazy=True, cascade='all, delete-orphan')
    commands = db.relationship('Command', backref='device', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Device {self.device_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'device_name': self.device_name,
            'registered_at': self.registered_at.isoformat(),
            'last_active': self.last_active.isoformat(),
            'is_active': self.is_active,
            'query_count': len(self.queries),
            'command_count': len(self.commands)
        }


class SearchQuery(db.Model):
    """Stores search queries and results"""
    __tablename__ = 'search_queries'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    device_id = db.Column(db.String(36), db.ForeignKey('devices.id'), nullable=False)
    query_text = db.Column(db.Text, nullable=False)
    result_text = db.Column(db.Text)
    result_title = db.Column(db.String(255))
    result_source = db.Column(db.String(255))
    query_type = db.Column(db.String(50))  # 'wikipedia', 'duckduckgo', 'command', etc.
    status = db.Column(db.String(50), default='success')  # 'success', 'failed', 'pending'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    response_time_ms = db.Column(db.Integer)  # Response time in milliseconds
    
    def __repr__(self):
        return f'<SearchQuery {self.query_text[:50]}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'device_id': self.device_id,
            'query_text': self.query_text,
            'result_title': self.result_title,
            'result_text': self.result_text[:200] + '...' if self.result_text and len(self.result_text) > 200 else self.result_text,
            'result_source': self.result_source,
            'query_type': self.query_type,
            'status': self.status,
            'timestamp': self.timestamp.isoformat(),
            'response_time_ms': self.response_time_ms
        }


class Command(db.Model):
    """Stores commands sent by devices"""
    __tablename__ = 'commands'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    device_id = db.Column(db.String(36), db.ForeignKey('devices.id'), nullable=False)
    command_text = db.Column(db.Text, nullable=False)
    command_type = db.Column(db.String(50))  # 'system', 'application', 'query', etc.
    status = db.Column(db.String(50), default='received')  # 'received', 'processing', 'executed', 'failed'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Command {self.command_text[:50]}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'device_id': self.device_id,
            'command_text': self.command_text,
            'command_type': self.command_type,
            'status': self.status,
            'timestamp': self.timestamp.isoformat()
        }


class SystemLog(db.Model):
    """System logs for monitoring and debugging"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    log_level = db.Column(db.String(20))  # 'INFO', 'WARNING', 'ERROR'
    message = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SystemLog {self.log_level}>'
