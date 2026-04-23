# Election Assistant App - Complete Setup & Deployment Guide
## May 1, 2026 Election Edition

---

## Table of Contents
1. [Local Development Setup](#local-development-setup)
2. [Reset for 2026 Election Data](#reset-for-2026-election-data)
3. [Running the Application](#running-the-application)
4. [Testing](#testing)
5. [Production Deployment](#production-deployment)
6. [Docker Setup](#docker-setup)
7. [Troubleshooting](#troubleshooting)

---

## Local Development Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Git (for version control)
- ~500MB disk space

### Step 1: Clone/Setup Project

```bash
# Navigate to project directory
cd X:\OngoingProject\election

# Or clone if starting fresh:
# git clone <repository-url>
# cd election
```

### Step 2: Create Virtual Environment

```bash
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt

# Verify installation
pip list
```

**Expected Packages:**
- Flask 2.3.3
- Flask-SQLAlchemy 3.0.5
- Flask-SocketIO 5.3.5
- Flask-CORS 4.0.0
- python-socketio 5.10.0
- python-engineio 4.9.0
- Google APIs
- python-dotenv 1.0.0

### Step 4: Environment Configuration

```bash
# Copy template
copy .env.template .env

# Edit .env with your settings
# Important variables:
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///election_assistant.db
```

### Step 5: Verify Python Environment

```bash
python --version              # Should be 3.8+
pip --version
python -c "import flask; print(flask.__version__)"
```

---

## Reset for 2026 Election Data

### Important: Load New Timeline

The app includes **25 election events for May 1 - January 20, 2027**.

**To load the 2026 election data:**

```bash
# 1. Delete old database
del election_assistant.db

# Or on macOS/Linux:
rm election_assistant.db

# 2. Start the app (creates new database with 2026 data)
python run.py

# 3. Stop the app (Ctrl+C)

# 4. Database now contains:
# - 25 timeline events (May 1, 2026 - Jan 20, 2027)
# - 5 process steps
# - 10 FAQs
# - Full 2026 election information
```

**What happens automatically:**
- Database creates tables
- Seed data loads (25 events, 5 steps, 10 FAQs)
- All events start in "pending" status
- Real-time updates ready

---

## Running the Application

### Development Server (Recommended for Setup)

```bash
# Activate virtual environment first
.\.venv\Scripts\Activate.ps1        # Windows
source .venv/bin/activate            # macOS/Linux

# Run development server
python run.py
```

**Output:**
```
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
 * Debug mode: on
```

**Access in browser:**
- http://localhost:5000/
- http://127.0.0.1:5000/
- http://192.168.x.x:5000/ (network access)

**Key Features:**
- ✅ Debug mode enabled
- ✅ Auto-reload on file changes
- ✅ WebSocket support
- ✅ Real-time timeline
- ✅ Live statistics

### Stop the Server

```bash
# Press Ctrl+C in terminal to stop
^C
```

### Accessing Main Pages

```
Home Page
http://localhost:5000/
Quick overview and navigation

Timeline (Real-Time) ⭐ RECOMMENDED
http://localhost:5000/timeline
25 election events with live updates
Status: May 1, 2026 - Jan 20, 2027

Process Guide
http://localhost:5000/process
5 steps to participate in 2026 election

FAQ
http://localhost:5000/faq
10 questions about 2026 election
```

---

## Testing

### Run Unit Tests

```bash
# Run all tests with verbose output
python -m unittest tests -v

# Expected output:
# test_api_election_process ... ok
# test_api_faq ... ok
# test_api_health ... ok
# test_api_steps ... ok
# test_api_timeline ... ok
# test_faq_filtering ... ok
# test_faq_page ... ok
# test_home_page ... ok
# test_process_page ... ok
# test_timeline_page ... ok
#
# Ran 10 tests in 0.XXXs
# OK
```

### Run Specific Test

```bash
# Test timeline functionality
python -m unittest tests.TestElectionAssistant.test_timeline_page -v

# Test API
python -m unittest tests.TestElectionAssistant.test_api_timeline -v
```

### Test Coverage

**10 Unit Tests covering:**
- ✅ Page rendering (4 tests)
- ✅ API endpoints (5 tests)
- ✅ FAQ filtering (1 test)

**What's tested:**
- HTML page loads
- API returns correct data
- Database queries work
- Error handling
- Integration between components

---

## Production Deployment

### Option 1: Gunicorn + Eventlet (Recommended)

```bash
# Install production server
pip install gunicorn eventlet

# Run with Gunicorn + Eventlet for WebSocket support
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 run:app

# With more workers (for high traffic)
gunicorn --worker-class eventlet -w 4 --bind 0.0.0.0:5000 run:app
```

### Option 2: Gunicorn with Nginx Reverse Proxy

```bash
# Run Gunicorn on localhost:8000
gunicorn -w 4 -b 127.0.0.1:8000 run:app

# Configure Nginx as reverse proxy
# (See Nginx configuration example below)
```

### Nginx Configuration Example

```nginx
server {
    listen 80;
    server_name election.example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Environment for Production

```bash
# Create production .env
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=generate-secure-random-key
DATABASE_URL=postgresql://user:password@host/db
GOOGLE_MAPS_API_KEY=your-actual-key
GOOGLE_CALENDAR_CREDENTIALS=your-credentials
```

---

## Docker Setup

### Build Docker Image

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=run.py
ENV FLASK_ENV=production

EXPOSE 5000

CMD ["gunicorn", "--worker-class", "eventlet", "-w", "1", "--bind", "0.0.0.0:5000", "run:app"]
```

### Build and Run

```bash
# Build image
docker build -t election-assistant:latest .

# Run container
docker run -p 5000:5000 \
  -e FLASK_ENV=production \
  -e SECRET_KEY=your-key \
  -e DATABASE_URL=sqlite:///election_assistant.db \
  election-assistant:latest

# Run with volume for persistence
docker run -p 5000:5000 \
  -v $(pwd):/app \
  election-assistant:latest
```

### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "5000:5000"
    environment:
      FLASK_ENV: production
      SECRET_KEY: your-secret-key
      DATABASE_URL: sqlite:///election_assistant.db
    volumes:
      - .:/app
    command: gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 run:app
```

**Run with Docker Compose:**

```bash
docker-compose up -d
# App runs on http://localhost:5000
```

---

## Database Setup

### SQLite (Development - Default)

```bash
# Automatic setup on first run
python run.py

# Database file created:
election_assistant.db

# Includes:
- 25 timeline events (2026 election)
- 5 process steps
- 10 FAQs
- Relationships between tables
```

### PostgreSQL (Production Recommended)

```bash
# Install PostgreSQL
# Create database
createdb election_2026

# Set DATABASE_URL in .env
DATABASE_URL=postgresql://username:password@localhost/election_2026

# Run app (creates tables automatically)
python run.py
```

### Database Backup

```bash
# Backup SQLite database
copy election_assistant.db election_assistant.db.backup

# Backup PostgreSQL
pg_dump election_2026 > backup.sql

# Restore PostgreSQL
psql election_2026 < backup.sql
```

---

## Configuration Options

### Development (.env)

```ini
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key-not-secure
DATABASE_URL=sqlite:///election_assistant.db
LOG_LEVEL=DEBUG
```

### Production (.env)

```ini
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=generate-with-secrets.token_urlsafe()
DATABASE_URL=postgresql://user:pass@host/db
LOG_LEVEL=INFO
```

### Google Services (Optional)

```ini
GOOGLE_MAPS_API_KEY=your-api-key
GOOGLE_CALENDAR_CREDENTIALS=path/to/credentials.json
GOOGLE_CALENDAR_ID=primary
```

---

## Monitoring & Logging

### View Logs

```bash
# Check Flask logs
# Logs appear in terminal/console output

# Redirect to file
python run.py > logs/app.log 2>&1

# Use logging module
import logging
logging.basicConfig(level=logging.INFO)
```

### Monitor Real-Time

```bash
# Check server status
curl http://localhost:5000/api/health

# Expected response:
# {"status": "healthy"}

# Get live statistics
curl http://localhost:5000/api/live/stats

# Expected response:
# {
#   "total_events": 25,
#   "completed": 0,
#   "in_progress": 0,
#   "pending": 25,
#   "connected_users": X,
#   "timestamp": "2026-05-01T00:00:00"
# }
```

---

## Performance Optimization

### For Production

```bash
# Use worker processes for load distribution
gunicorn -w 4 \
  --worker-class eventlet \
  --worker-connections 1000 \
  --timeout 120 \
  --bind 0.0.0.0:5000 \
  run:app
```

### Database Optimization

```bash
# Add indexes to frequently queried fields
# (Done automatically in models.py)

# Monitor query performance
# Use browser DevTools Network tab
# Check API response times
```

### Asset Caching

```bash
# Compress CSS and JS
# Use CDN for static assets
# Enable browser caching headers
# Minify CSS/JavaScript
```

---

## Security Checklist

### Before Production Deployment

- [ ] Change SECRET_KEY (use `secrets.token_urlsafe()`)
- [ ] Set FLASK_ENV=production
- [ ] Use HTTPS (SSL/TLS certificate)
- [ ] Use PostgreSQL (not SQLite)
- [ ] Enable CORS restrictions
- [ ] Set secure session cookies
- [ ] Validate all user inputs
- [ ] Keep dependencies updated
- [ ] Use strong database passwords
- [ ] Enable firewall
- [ ] Regular backups enabled
- [ ] Monitoring configured
- [ ] Error handling proper
- [ ] Rate limiting enabled

### Update Dependencies

```bash
# Check for updates
pip list --outdated

# Update specific package
pip install --upgrade Flask

# Update all packages
pip install --upgrade -r requirements.txt
```

---

## Troubleshooting

### Database Issues

**Problem: "No such table" error**
```bash
# Solution: Delete database and restart
del election_assistant.db
python run.py
```

**Problem: Stale data or old events**
```bash
# Solution: Clear database and reload 2026 data
del election_assistant.db
# Restart app to reload fresh 2026 data
python run.py
```

### WebSocket Issues

**Problem: Real-time updates not working**
```bash
# Solution 1: Check if WebSocket is connected
# Open browser DevTools (F12)
# Check Console tab for connection messages

# Solution 2: Firewall may be blocking
# Disable firewall or open port 5000

# Solution 3: Refresh page
# Ctrl+Shift+R (hard refresh)
```

### Port Already in Use

**Problem: "Address already in use" error**
```bash
# Solution 1: Use different port
python run.py --port 5001

# Solution 2: Kill existing process
# Windows PowerShell:
Get-Process python | Stop-Process

# macOS/Linux:
lsof -i :5000 | grep LISTEN | awk '{print $2}' | xargs kill
```

### Virtual Environment Issues

**Problem: "ModuleNotFoundError"**
```bash
# Solution: Activate virtual environment
# Windows:
.\.venv\Scripts\Activate.ps1

# macOS/Linux:
source .venv/bin/activate

# Verify activated (should show (.venv) prefix)
which python
```

---

## Maintenance

### Regular Tasks

**Daily:**
- Monitor error logs
- Check server uptime
- Verify WebSocket connections

**Weekly:**
- Check database size
- Review performance metrics
- Test critical features

**Monthly:**
- Update dependencies
- Backup database
- Review security logs
- Performance analysis

### Updating Election Data

```bash
# To update timeline events during election season
# Edit app/models.py seed_election_data() function
# Update event status or add new events
# Delete database and restart
del election_assistant.db
python run.py
```

---

## Support & Resources

### Documentation Files
- `README.md` - Full documentation
- `QUICKSTART_2026.md` - Quick start guide
- `2026_ELECTION_INFO.md` - Election information
- `REALTIME_FEATURES.md` - Real-time features

### API Documentation
```
GET  /api/health                 Server status
GET  /api/timeline               All 25 events
GET  /api/steps                  5 process steps
GET  /api/faq                    10 FAQs
GET  /api/live/stats             Live statistics
GET  /api/events/by-status/<s>   Events by status
```

### Support Channels
- GitHub Issues
- Documentation files
- Comments in code
- Test file examples

---

## Quick Reference

### Most Common Commands

```bash
# Setup
pip install -r requirements.txt
copy .env.template .env
del election_assistant.db

# Development
python run.py

# Testing
python -m unittest tests -v

# Production
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 run:app

# Docker
docker-compose up -d
```

### Key URLs

```
http://localhost:5000/              Home
http://localhost:5000/timeline      Real-time timeline
http://localhost:5000/process       Process guide
http://localhost:5000/faq           FAQ
http://localhost:5000/api/health    API health
```

---

**Ready to launch the 2026 Election Assistant!** 🚀🗳️

For more information, see the documentation files or check the code comments.
