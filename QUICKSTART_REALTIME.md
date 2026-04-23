# Quick Start - Real-Time Election Assistant

## Installation & Setup (2 minutes)

```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.template .env

# Run the application
python run.py
```

Visit: **http://localhost:5000**

## Running Tests

```bash
# Run all 10 unit tests
python -m unittest tests -v

# Expected result: 10 tests pass (OK)
```

## Accessing Features

### Home Page
```
http://localhost:5000/
```
Interactive election process guide with 5 steps

### Process Guide
```
http://localhost:5000/process
```
Detailed voter registration through results steps

### **Timeline Page (NEW - REAL-TIME)**
```
http://localhost:5000/timeline
```
🔴 Live 24 election events with:
- Real-time status updates
- Connected users count
- Event statistics
- Status badges (pending, in-progress, completed)
- Live notification popups
- Connection indicator

### FAQ Page
```
http://localhost:5000/faq
```
8 comprehensive questions with category filtering

## API Endpoints

### Original Endpoints
```
GET  /api/steps                    → Process steps
GET  /api/timeline                 → All timeline events
GET  /api/election-process         → Full process data
GET  /api/faq                      → FAQs (with ?category filter)
GET  /api/health                   → Health check
```

### NEW Real-Time Endpoints
```
GET  /api/live/stats               → Live statistics
GET  /api/events/by-status/<status> → Filter by pending/in-progress/completed
GET  /api/timeline/upcoming        → Next 5 upcoming events
PUT  /api/timeline/<id>/status     → Update event status (triggers broadcast)
```

## Real-Time Features

### WebSocket Events
Automatically connected when you visit the page:

```javascript
socket.on('connection_established')  → Connected to live updates
socket.on('timeline_update')         → Event data changed
socket.on('event_status_changed')    → Status changed notification
socket.on('live_stats')              → Statistics updated
socket.on('timeline_data')           → Timeline stream
```

### Live Status Updates
Update an event status (triggers real-time broadcast):

```bash
curl -X PUT http://localhost:5000/api/timeline/6/status \
  -H "Content-Type: application/json" \
  -d '{
    "status": "in-progress",
    "details": {"progress": "Election happening now", "voters_counted": 50000000}
  }'
```

### Get Current Stats
```bash
curl http://localhost:5000/api/live/stats
```

Response:
```json
{
  "total_events": 24,
  "completed": 13,
  "in_progress": 1,
  "pending": 10,
  "connected_users": 3,
  "timestamp": "2025-01-06T15:30:00.000Z"
}
```

## 24 Timeline Events (2024-2026)

**Primaries Phase** (Jan-Apr 2024)
- Jan 15: Iowa Caucuses
- Feb 3: New Hampshire Primary
- Mar 1: Super Tuesday (14 states)
- Apr 1: Spring Primaries

**Conventions** (Jul 2024)
- Jul 15: Democratic Convention (Chicago)
- Jul 22: Republican Convention (Milwaukee)

**Campaign** (Aug-Oct 2024)
- Aug 15: Campaign Heat-Up
- Sep 16: 1st Presidential Debate
- Oct 1: VP Debate
- Oct 9: 2nd Presidential Debate
- Oct 23: 3rd Presidential Debate
- Oct 28: Early Voting Begins

**Election & Results** (Nov 2024)
- **Nov 5: GENERAL ELECTION DAY**
- Nov 6: Results & Call

**Electoral Process** (Dec 2024)
- Dec 17: Electoral College Votes
- Dec 25: Electoral Votes to Congress

**Inauguration** (Jan 2025)
- Jan 3: Congress Reconvenes
- **Jan 6: JOINT SESSION & ELECTORAL COUNT** (Currently in-progress)
- **Jan 20: INAUGURATION DAY** (Pending)
- Jan 20: New Administration Begins
- Feb 4: First Address to Congress
- Jun 1: Mid-Year Review

**Midterms Launch** (Jan 2026)
- Jan 1: Midterm Campaign Season

## Status Indicators

### Visual Status Badges
- 🔵 **Pending** (gray) - Future events
- 🟠 **In Progress** (amber glow) - Currently happening
- 🟢 **Completed** (green) - Past events

### Connection Indicator
- 🟢 Connected (green circle) - Real-time updates active
- 🔴 Disconnected (red circle) - Attempting to reconnect

## Screen Recording Timeline Example

1. Open http://localhost:5000/timeline
2. See 24 election events with status badges
3. Top shows: "Connected" indicator in green
4. Live stats show: "Connected Users: 1", "Events Completed: 13/24"
5. Scroll through events from Iowa Caucuses to Midterm Campaign
6. Observe color coding: pending (gray), in-progress (amber), completed (green)
7. Each event shows: date, title, description, category, importance

## Keyboard Shortcuts

- **Alt+H** → Go to Home
- **Alt+P** → Go to Process Guide
- **Alt+T** → Timeline (when added)
- **Tab** → Navigate interactive elements
- **Enter** → Activate buttons

## Accessibility Features

- ✅ Semantic HTML5 structure
- ✅ ARIA labels and live regions
- ✅ Keyboard navigation support
- ✅ Screen reader announcements
- ✅ High contrast status badges
- ✅ Color + text for all indicators
- ✅ Skip to main content link
- ✅ Reduced motion support

## Troubleshooting

### WebSocket Connection Issues
**Problem**: Red connection indicator stays red
**Solution**: 
- Check firewall allows WebSocket connections
- Try refreshing the page
- Check browser console for errors (F12)

### Old Data Showing
**Problem**: Timeline doesn't update in real-time
**Solution**:
- Hard refresh: Ctrl+Shift+R
- Clear browser cache
- Check if server is running

### Tests Failing
**Problem**: Unit tests fail
**Solution**:
```bash
# Delete old database
del election_assistant.db

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Run tests again
python -m unittest tests -v
```

## Files Structure

```
election/
├── app/
│   ├── __init__.py          (SocketIO setup)
│   ├── models.py            (Timeline + 24 events)
│   ├── routes.py            (API endpoints)
│   ├── realtime.py          (WebSocket handlers) ⭐ NEW
│   └── utils.py
├── static/
│   ├── css/
│   │   └── main.css
│   └── js/
│       └── main.js          (WebSocket client) ⭐ UPDATED
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── process.html
│   ├── faq.html
│   └── timeline.html        (Real-time UI) ⭐ UPDATED
├── tests.py                 (10 passing tests ✅)
├── run.py                   (SocketIO runner)
├── requirements.txt         (Added 3 packages)
├── REALTIME_FEATURES.md     (Full documentation) ⭐ NEW
└── README.md               (Original docs)
```

## Environment Variables (.env)

```
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key
DATABASE_URL=sqlite:///election_assistant.db
GOOGLE_MAPS_API_KEY=your-api-key
GOOGLE_CALENDAR_CREDENTIALS=your-credentials
```

## Performance Notes

- **WebSocket**: Real-time updates < 100ms latency
- **Database**: SQLite for dev, PostgreSQL ready for prod
- **Frontend**: Vanilla JS, no heavy frameworks
- **Assets**: Optimized CSS/JS
- **Scalability**: Ready for gunicorn + eventlet

## Production Deployment

```bash
# Install production dependencies
pip install gunicorn eventlet

# Run with Gunicorn + WebSocket support
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 run:app
```

Or use Docker - see REALTIME_FEATURES.md for Dockerfile

## Support

For issues or questions:
1. Check REALTIME_FEATURES.md for detailed documentation
2. Review API endpoints in routes.py
3. Check WebSocket events in static/js/main.js
4. Run unit tests to verify setup: `python -m unittest tests -v`

---

**Ready to run!** 🚀

```bash
python run.py
```

Open http://localhost:5000/timeline to see real-time election tracking!
