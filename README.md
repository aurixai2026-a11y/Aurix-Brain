# 🤖 AURIX Brain Server

A Flask-based backend server for the AURIX AI Assistant, designed to manage device registration, query processing, and search result storage. Optimized for deployment on Render.

## Features

- ✅ **Device Registration & Authentication** - Secure HMAC-based device authentication
- ✅ **Query Processing** - Wikipedia and DuckDuckGo search integration
- ✅ **Result Storage** - Persistent storage of all queries and commands
- ✅ **Admin Dashboard** - Beautiful web interface to monitor users and search history
- ✅ **RESTful API** - Comprehensive API for all operations
- ✅ **Scalable** - Designed for PostgreSQL on Render
- ✅ **CORS Support** - Cross-origin requests enabled

## Project Structure

```
brain_server/
├── brain_server.py          # Main Flask application
├── models.py                # SQLAlchemy database models
├── requirements.txt         # Python dependencies
├── Procfile                 # Render deployment configuration
├── render.yaml              # Render service configuration
├── .env.example             # Environment variables template
├── Aurix Dashboard.htm      # Admin dashboard (web interface)
└── README.md                # This file
```

## Installation (Local Development)

### Prerequisites
- Python 3.9+
- pip
- SQLite (built-in) or PostgreSQL

### Setup

1. **Clone or download the project**
```bash
cd brain_server
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Initialize database**
```bash
python
>>> from brain_server import app, init_db
>>> init_db()
>>> exit()
```

6. **Run the server**
```bash
python brain_server.py
```

Server runs on `http://localhost:5000`

## Deployment on Render

### Step 1: Prepare Repository

1. Push your code to GitHub (public or private)
2. Ensure `.env` is NOT committed (add to `.gitignore`)
3. Include all files in the root: `brain_server.py`, `models.py`, `requirements.txt`, `Procfile`, etc.

### Step 2: Create Render Service

1. Go to [render.com](https://render.com)
2. Sign up or log in
3. Click **New +** → **Web Service**
4. Connect your GitHub repository
5. Fill in the form:
   - **Name**: `aurix-brain-server`
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn -w 4 -b 0.0.0.0:$PORT brain_server:app`
   - **Plan**: Standard or higher

### Step 3: Add PostgreSQL Database

1. In Render dashboard, click **New +** → **PostgreSQL**
2. Fill in:
   - **Name**: `aurix-db`
   - **Database**: `aurix_brain`
   - **User**: `aurix_user`
   - **Plan**: Standard
3. Render will auto-create a connection string

### Step 4: Configure Environment Variables

In your Render web service, go to **Environment** tab and add:

```
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=your-long-random-secret-key-here
DATABASE_URL=postgresql://user:password@host:5432/aurix_brain
ENABLE_REGISTRATION=true
MAX_DEVICES=1000
API_TIMEOUT=30
```

The `DATABASE_URL` is auto-populated from the PostgreSQL database connection.

### Step 5: Deploy

1. Click **Deploy latest commit** in Render
2. Monitor the logs for any errors
3. Once deployment succeeds, your server is live!
4. Access the dashboard at: `https://your-app.onrender.com/api/health`

## API Endpoints

### Authentication Endpoints

**Register Device**
```
POST /auth/register
Body: {
    "device_name": "AURIX-Desktop"
}
Response: {
    "status": "success",
    "device_id": "uuid",
    "api_key": "secret-key"
}
```

### Query Endpoints

**Process Query** (Requires auth headers)
```
POST /process_query
Headers:
    X-API-Key: api_key
    X-Device-ID: device_id
    X-Timestamp: unix_timestamp
    X-Signature: hmac_signature
Body: {
    "query": "What is Python?"
}
```

**Get Device Queries**
```
GET /api/devices/{device_id}/queries?page=1&per_page=50
```

### Command Endpoints

**Send Single Command**
```
POST /send_command
(Same auth headers as query)
Body: {
    "command": "open notepad",
    "timestamp": "2026-06-02 10:30:00"
}
```

**Send Multiple Commands**
```
POST /send_commands
Body: [
    {"command": "command1"},
    {"command": "command2"}
]
```

### Admin Endpoints

**Get All Devices**
```
GET /api/devices
```

**Get Device Details**
```
GET /api/devices/{device_id}
```

**Get All Queries**
```
GET /api/queries?page=1&per_page=100&status=success
```

**Get Server Statistics**
```
GET /api/stats
```

**Health Check**
```
GET /api/health
```

## Dashboard

The `Aurix Dashboard.htm` file is a standalone web interface that connects to your API.

### Features
- 📊 Real-time statistics
- 📱 List all devices with activity status
- 🔍 Search query history
- 📥 Export data as JSON
- 🔄 Auto-refresh capability
- 📈 Analytics and insights

### Usage
1. Open `Aurix Dashboard.htm` in a browser
2. Dashboard auto-connects to the API at your server URL
3. View all users, their queries, and search results
4. Export data for analysis

## Database Schema

### Devices Table
- `id` (UUID) - Primary key
- `device_name` (String) - User's device name
- `api_key` (String) - Secret authentication key
- `registered_at` (DateTime)
- `last_active` (DateTime)
- `is_active` (Boolean)

### SearchQuery Table
- `id` (UUID)
- `device_id` (Foreign Key)
- `query_text` (Text)
- `result_text` (Text)
- `result_title` (String)
- `result_source` (String) - Wikipedia, DuckDuckGo, etc.
- `query_type` (String)
- `status` (String) - success, failed
- `timestamp` (DateTime)
- `response_time_ms` (Integer)

### Command Table
- `id` (UUID)
- `device_id` (Foreign Key)
- `command_text` (Text)
- `command_type` (String)
- `status` (String) - received, processing, executed, failed
- `timestamp` (DateTime)

### SystemLog Table
- `id` (UUID)
- `log_level` (String) - INFO, WARNING, ERROR
- `message` (Text)
- `timestamp` (DateTime)

## Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `ENVIRONMENT` | development | production or development |
| `DEBUG` | false | Enable Flask debug mode |
| `SECRET_KEY` | dev-key | Flask secret key (change in production!) |
| `DATABASE_URL` | sqlite:///aurix_brain.db | Database connection string |
| `PORT` | 5000 | Server port |
| `ENABLE_REGISTRATION` | true | Allow new device registration |
| `MAX_DEVICES` | 100 | Maximum devices allowed |
| `API_TIMEOUT` | 30 | API request timeout in seconds |

## Security Considerations

1. **HMAC Authentication** - All authenticated requests use HMAC-SHA256 signatures
2. **Timestamp Validation** - Requests with timestamps older than 5 minutes are rejected
3. **Environment Variables** - Never commit `.env` file
4. **Database** - Use PostgreSQL for production (not SQLite)
5. **CORS** - Configure CORS policies based on your frontend domains
6. **HTTPS** - Render provides free SSL/TLS certificates

## Troubleshooting

### Database Connection Error
- Check `DATABASE_URL` environment variable
- Ensure PostgreSQL service is running
- Verify database credentials

### Device Registration Fails
- Check `ENABLE_REGISTRATION` is `true`
- Verify device count hasn't exceeded `MAX_DEVICES`
- Check server logs for specific error

### Queries Not Storing
- Verify database connection
- Check disk space
- Review server logs

### Dashboard Not Connecting
- Ensure API server is running
- Check browser console for CORS errors
- Verify API URL in dashboard matches server URL

## Performance Tips

1. **Database Indexing** - Add indexes on frequently queried columns
2. **Pagination** - Always use pagination for large result sets
3. **Caching** - Implement Redis for frequently requested data
4. **Load Balancing** - Render can auto-scale based on traffic
5. **Connection Pooling** - Flask-SQLAlchemy handles this automatically

## Roadmap

- [ ] WebSocket support for real-time updates
- [ ] Advanced analytics and reporting
- [ ] Device management portal
- [ ] Query filtering and advanced search
- [ ] Multi-language support
- [ ] API rate limiting
- [ ] Webhook support

## Contributing

Feel free to submit issues and enhancement requests!

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
1. Check the FAQ section
2. Review server logs
3. Contact support at support@aurix.ai

---

**Built with ❤️ for AURIX AI Assistant**
