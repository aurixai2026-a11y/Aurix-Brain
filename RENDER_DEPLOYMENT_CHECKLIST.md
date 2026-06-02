# AURIX Brain Server - Render Deployment Checklist

Complete this checklist to deploy your Brain Server to Render.

## Pre-Deployment (Local Testing)

- [ ] Clone/download brain_server folder
- [ ] Review README.md for understanding
- [ ] Test locally:
  ```bash
  cd brain_server
  run.bat  # Windows, or bash run.sh for Linux/Mac
  ```
- [ ] Access http://localhost:5000/api/health
- [ ] Verify dashboard opens at http://localhost:5000/Aurix%20Dashboard.htm
- [ ] Test device registration:
  ```bash
  curl -X POST http://localhost:5000/auth/register \
    -H "Content-Type: application/json" \
    -d '{"device_name":"TestDevice"}'
  ```
- [ ] Stop server (Ctrl+C)

## Prepare GitHub Repository

- [ ] Create new GitHub repository (or use existing)
- [ ] Create `.gitignore` file (included in project)
- [ ] Add these files to repository:
  - [ ] `brain_server.py`
  - [ ] `models.py`
  - [ ] `requirements.txt`
  - [ ] `Procfile`
  - [ ] `render.yaml`
  - [ ] `.env.example`
  - [ ] `.gitignore`
  - [ ] `README.md`
  - [ ] `INTEGRATION_GUIDE.md`
  - [ ] `run.bat`
  - [ ] `run.sh`

- [ ] DO NOT commit:
  - [ ] `.env` (only .env.example)
  - [ ] `__pycache__/`
  - [ ] `*.db` (database files)
  - [ ] `venv/` (virtual environment)

- [ ] Commit and push to GitHub:
  ```bash
  git add .
  git commit -m "Initial commit: AURIX Brain Server"
  git push origin main
  ```

## Create Render Account

- [ ] Go to https://render.com
- [ ] Sign up (use GitHub to login is easiest)
- [ ] Verify email
- [ ] Set up account

## Deploy on Render - Part 1: Web Service

- [ ] Click **New +** → **Web Service**
- [ ] Connect your GitHub account
- [ ] Select brain_server repository
- [ ] Fill in deployment form:
  - [ ] **Name:** `aurix-brain-server` (or your name)
  - [ ] **Environment:** Python
  - [ ] **Runtime:** Python 3.11 (select if needed)
  - [ ] **Build Command:** `pip install -r requirements.txt`
  - [ ] **Start Command:** `gunicorn -w 4 -b 0.0.0.0:$PORT brain_server:app`
  - [ ] **Plan:** Standard ($12/month) or higher

- [ ] Click **Create Web Service**
- [ ] Wait for deployment to complete (usually 5-10 minutes)
- [ ] Note down your service URL: `https://aurix-brain-server.onrender.com`

## Deploy on Render - Part 2: PostgreSQL Database

- [ ] In Render dashboard, click **New +** → **PostgreSQL**
- [ ] Fill in database form:
  - [ ] **Name:** `aurix-db`
  - [ ] **Database:** `aurix_brain`
  - [ ] **User:** `aurix_user`
  - [ ] **Region:** Same as web service
  - [ ] **Plan:** Standard ($15/month) or higher

- [ ] Click **Create Database**
- [ ] Wait for database to be created (~5 minutes)
- [ ] Copy the connection string from "Connections" section
- [ ] Store this safely (you'll need it)

## Configure Environment Variables

- [ ] Go back to Web Service
- [ ] Click **Environment** tab
- [ ] Add these variables:

```
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=[GENERATE A RANDOM 32+ CHARACTER STRING]
DATABASE_URL=[PASTE THE POSTGRESQL CONNECTION STRING FROM STEP ABOVE]
ENABLE_REGISTRATION=true
MAX_DEVICES=1000
API_TIMEOUT=30
PORT=5000
PYTHON_VERSION=3.11
```

### How to Generate SECRET_KEY:
```bash
# On your computer, run:
python -c "import secrets; print(secrets.token_urlsafe(32))"
# Copy the output and paste as SECRET_KEY value
```

- [ ] Click **Save Changes**
- [ ] Render will auto-redeploy with new environment variables

## Verify Deployment

- [ ] Wait for redeploy to complete (green status)
- [ ] Test health endpoint:
  ```
  https://aurix-brain-server.onrender.com/api/health
  ```
  Expected: `{"status": "healthy", ...}`

- [ ] Test device registration:
  ```bash
  curl -X POST https://aurix-brain-server.onrender.com/auth/register \
    -H "Content-Type: application/json" \
    -d '{"device_name":"TestDevice"}'
  ```
  Expected: `{"status": "success", "device_id": "...", "api_key": "..."}`

- [ ] Open dashboard:
  ```
  https://aurix-brain-server.onrender.com/Aurix%20Dashboard.htm
  ```
  Should see statistics and controls

## Configure Desktop App

- [ ] Open `e:\my AI\assistant\desktop_app.py`
- [ ] Find these lines (around line 60-62):
  ```python
  BRAIN_SERVER_URL = "http://192.168.1.2:5000/send_command"
  BRAIN_SERVER_QUERY_URL = "http://192.168.1.2:5000/process_query"
  ```

- [ ] Replace with:
  ```python
  BRAIN_SERVER_URL = "https://aurix-brain-server.onrender.com/send_command"
  BRAIN_SERVER_QUERY_URL = "https://aurix-brain-server.onrender.com/process_query"
  ```

- [ ] Save file
- [ ] Start desktop app
- [ ] If prompted, allow device registration
- [ ] Make a test query
- [ ] Check dashboard to verify query appears

## Post-Deployment Setup

- [ ] Enable auto-deploy from GitHub:
  - [ ] Go to web service settings
  - [ ] Enable "Auto-deploy" for main branch

- [ ] Set up monitoring (optional):
  - [ ] Go to service settings
  - [ ] Enable error notifications

- [ ] Configure custom domain (optional):
  - [ ] Domain settings
  - [ ] Add your custom domain

- [ ] Set up backups (optional):
  - [ ] Database settings
  - [ ] Enable automated backups

## Create Admin Backup

- [ ] Backup your `.env` file locally (SECURE):
  ```bash
  # Save SECRET_KEY and DATABASE_URL somewhere safe
  # But NEVER commit to Git
  ```

- [ ] Export initial data from dashboard:
  - [ ] Click 📥 **Export Data**
  - [ ] Save the JSON file

## Monitoring & Maintenance

- [ ] Set up weekly checks:
  - [ ] [ ] Check dashboard for errors
  - [ ] [ ] Verify queries are being stored
  - [ ] [ ] Check server logs in Render
  - [ ] [ ] Monitor database size

- [ ] Review server logs:
  - [ ] Go to Web Service
  - [ ] Click **Logs** tab
  - [ ] Look for errors or warnings

- [ ] Monitor database:
  - [ ] Go to PostgreSQL instance
  - [ ] Check storage usage
  - [ ] Verify backups are running

## Troubleshooting Deployment

**Service fails to build:**
- [ ] Check build logs in Render
- [ ] Verify all files are committed
- [ ] Ensure `requirements.txt` is correct
- [ ] Try rebuilding

**Database connection fails:**
- [ ] Verify DATABASE_URL is correctly set
- [ ] Check PostgreSQL status
- [ ] Ensure web service can reach database
- [ ] Test connection string locally

**Health check fails:**
- [ ] Wait 5+ minutes for deployment
- [ ] Check service logs
- [ ] Verify environment variables
- [ ] Try manual redeploy

**Dashboard not loading:**
- [ ] Verify URL is correct
- [ ] Clear browser cache (Ctrl+Shift+Delete)
- [ ] Check browser console for errors
- [ ] Try different browser

## Security Checklist

- [ ] Verified `SECRET_KEY` is strong and unique
- [ ] Confirmed DATABASE_URL is NEVER in Git
- [ ] Checked that `.env` is in `.gitignore`
- [ ] Verified HTTPS is enabled (auto by Render)
- [ ] Confirmed device authentication works
- [ ] Tested API request signing

## Success Indicators

✅ Deployment complete when:
- [ ] Service shows "Live" status in Render
- [ ] Health endpoint returns `{"status": "healthy"}`
- [ ] Device registration works
- [ ] Dashboard loads and shows statistics
- [ ] Desktop app connects successfully
- [ ] Queries appear in dashboard within seconds

## Final Notes

- **Production URL:** `https://aurix-brain-server.onrender.com`
- **Dashboard:** `https://aurix-brain-server.onrender.com/Aurix%20Dashboard.htm`
- **API Docs:** See `README.md` in brain_server folder

## Cost Estimate

- Web Service: $12/month (Standard tier)
- PostgreSQL: $15/month (Standard tier)
- **Total: ~$27/month**

(Prices may vary; check render.com for current pricing)

---

**Congratulations! Your AURIX Brain Server is now live! 🎉**

Questions? Check README.md and INTEGRATION_GUIDE.md for detailed information.
