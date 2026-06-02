# Integration Guide: Desktop App ↔ Brain Server

This guide explains how to connect your AURIX Desktop Application (`desktop_app.py`) with the Brain Server backend.

## 1. Update Desktop App Configuration

Open `desktop_app.py` and update the server URLs to point to your Brain Server:

```python
# Old (local testing):
BRAIN_SERVER_URL = "http://192.168.1.2:5000/send_command"
BRAIN_SERVER_QUERY_URL = "http://192.168.1.2:5000/process_query"

# New (Render deployment - example):
BRAIN_SERVER_URL = "https://aurix-brain-server.onrender.com/send_command"
BRAIN_SERVER_QUERY_URL = "https://aurix-brain-server.onrender.com/process_query"
```

## 2. Device Registration Flow

When `desktop_app.py` starts:

1. **Check for existing credentials** (`auth_config.json`)
   ```python
   load_auth_config()  # Loads API_KEY and DEVICE_ID
   ```

2. **If not found, register with server**
   ```python
   register_device_with_server()  # Gets new API_KEY and DEVICE_ID
   ```

3. **Credentials are saved** in `auth_config.json`:
   ```json
   {
       "api_key": "long-random-key",
       "device_id": "device-uuid",
       "device_name": "AURIX-Desktop",
       "created_at": "2026-06-02T10:30:00"
   }
   ```

## 3. Authentication Headers

All authenticated requests from desktop app automatically include:

```python
headers = {
    "X-API-Key": API_KEY,
    "X-Device-ID": DEVICE_ID,
    "X-Timestamp": str(current_timestamp),
    "X-Signature": hmac_signature  # HMAC-SHA256
}
```

The server validates these headers on every request.

## 4. Data Flow Examples

### Example 1: Query Processing

```
Desktop App          →  Brain Server
"What is AI?"        →  POST /process_query
                     ←  Wikipedia/DuckDuckGo result
Result displayed + stored on server
```

### Example 2: Command Logging

```
Desktop App          →  Brain Server
"open notepad"       →  POST /send_command
                     ←  Command received
Command stored in database for analytics
```

## 5. Environment Configuration

### Local Development (192.168.1.2)

**Desktop App:**
```python
BRAIN_SERVER_URL = "http://192.168.1.2:5000/send_command"
```

**Brain Server:**
```bash
python brain_server.py  # Runs on http://localhost:5000
```

### Production (Render)

**Desktop App:**
```python
BRAIN_SERVER_URL = "https://your-app.onrender.com/send_command"
```

The server is automatically deployed and HTTPS-secured by Render.

## 6. Monitor Activity in Dashboard

1. Open `Aurix Dashboard.htm` in your browser
2. Point it to your server (it auto-detects)
3. See all connected devices
4. View all search queries and results
5. Export data for analysis

## 7. Troubleshooting Integration

### "Device not registered" Error

**Problem:** Desktop app can't connect to server

**Solution:**
1. Check `BRAIN_SERVER_QUERY_URL` is correct
2. Ensure server is running
3. Delete `auth_config.json` to force re-registration
4. Check network connectivity

### HMAC Signature Validation Fails

**Problem:** 401 Unauthorized error

**Solution:**
1. Verify `API_KEY` and `DEVICE_ID` in `auth_config.json`
2. Ensure system time is synced (timestamp validation)
3. Check server's `SECRET_KEY` matches
4. Try re-registering the device

### Queries Not Appearing in Dashboard

**Problem:** Searches work but don't show up

**Solution:**
1. Verify `query_brain_server()` is being called
2. Check internet connectivity
3. Review server logs for errors
4. Ensure database has write permissions

## 8. API Endpoint Reference for Desktop Integration

### Register Device
```
POST /auth/register
Response: {api_key, device_id, device_name}
```

### Process Query
```
POST /process_query
Headers: X-API-Key, X-Device-ID, X-Timestamp, X-Signature
Body: {query: "your question"}
```

### Send Command
```
POST /send_command
Headers: X-API-Key, X-Device-ID, X-Timestamp, X-Signature
Body: {command: "your command", timestamp: "2026-06-02 10:30:00"}
```

### Send Batch Commands
```
POST /send_commands
Headers: X-API-Key, X-Device-ID, X-Timestamp, X-Signature
Body: [
    {command: "cmd1"},
    {command: "cmd2"}
]
```

## 9. Testing the Integration

### Step 1: Start Brain Server
```bash
cd brain_server
python run.bat  # Windows
# or
bash run.sh     # Linux/Mac
```

### Step 2: Test Health Endpoint
```
Visit: http://localhost:5000/api/health
Expected: {"status": "healthy"}
```

### Step 3: Register Test Device
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"device_name": "Test-Device"}'
```

### Step 4: Start Desktop App
```bash
python desktop_app.py
```

### Step 5: Make a Query
- Use desktop app to ask a question
- Check dashboard at http://localhost:5000/Aurix%20Dashboard.htm
- Verify query appears in "All Queries" tab

## 10. Production Deployment Checklist

- [ ] Brain Server deployed on Render
- [ ] PostgreSQL database created
- [ ] Environment variables configured
- [ ] HTTPS certificate auto-generated by Render
- [ ] Desktop app updated with new server URL
- [ ] Device registration successful
- [ ] First query processed and stored
- [ ] Dashboard accessible from web browser
- [ ] Auto-sync enabled (queries sync when offline)
- [ ] Monitoring and alerts set up

## 11. Performance Optimization

### For Desktop App
- Queries are queued when offline
- Auto-syncs when reconnected
- 1-minute sync interval for commands

### For Brain Server
- Connection pooling enabled
- Database indexes on device_id, timestamp
- API caching headers set appropriately
- Load balancing supported by Render

## 12. Security Best Practices

1. **Never share API keys** - They're unique to each device
2. **Use HTTPS only** - Render auto-provides SSL certificates
3. **Rotate SECRET_KEY regularly** - Update in production
4. **Keep database credentials secret** - Use Render's secret management
5. **Validate all inputs** - Server-side validation always enabled
6. **Monitor logs** - Review for suspicious activity

## Support & Troubleshooting

For issues with integration:

1. Check `brain_server.py` logs for errors
2. Review `desktop_app.py` query_brain_server() function
3. Verify network connectivity between app and server
4. Test API endpoints directly with curl/Postman
5. Check database for stored queries

---

**Questions?** Refer to README.md in the brain_server directory for more details.
