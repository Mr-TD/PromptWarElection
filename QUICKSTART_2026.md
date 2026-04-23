# 2026 Midterm Election Assistant - Setup Guide

**Election Date: November 3, 2026**
**Campaign Season Start: May 1, 2026**

## Quick Start (5 Minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Reset Database for 2026 Election
```bash
# Delete old database to load new 2026 data
del election_assistant.db

# Or on macOS/Linux:
rm election_assistant.db
```

### Step 3: Setup Environment
```bash
copy .env.template .env
```

### Step 4: Run the Application
```bash
python run.py
```

### Step 5: Access in Browser
```
http://localhost:5000
```

## Pages Available

### Home Page
```
http://localhost:5000/
```
Welcome page with election overview and quick links

### Timeline Page (Real-Time) ⭐
```
http://localhost:5000/timeline
```
**Live tracking of 25 election events from May 1, 2026 to January 20, 2027**
- Real-time status updates
- Connected users counter
- Event progress tracking
- Status: Pending (gray), In-Progress (amber), Completed (green)

**Key Events:**
- May 1, 2026: Campaign Season Begins
- June-July 2026: Primary Elections
- August 1, 2026: Party Conventions
- September-October 2026: Debates (4 total)
- October 20: Early Voting Begins
- **November 3, 2026: GENERAL ELECTION DAY** 🗳️
- December 14, 2026: Electoral College Votes
- January 6, 2027: Congress Electoral Count
- January 20, 2027: Inauguration Day

### Process Guide
```
http://localhost:5000/process
```
5 detailed steps for participating in the 2026 election:
1. **Register to Vote** (Deadline: ~October 4, 2026)
2. **Research Candidates** (Watch debates Sept 15-Oct 15)
3. **Decide When/How to Vote** (Early voting: Oct 20-Nov 2)
4. **Cast Your Vote** (Election Day: Nov 3, 2026)
5. **Follow Results** (Nov 3 through Jan 20)

### FAQ Page
```
http://localhost:5000/faq
```
10 comprehensive questions covering:
- Key dates for 2026 election
- Voter registration deadline (October 4, 2026)
- Early voting (October 20 - November 2)
- Voting requirements and eligibility
- Electoral College process
- Inauguration details
- Election debate schedule

## 25 Timeline Events (May 1, 2026 - Jan 20, 2027)

### Campaign Launch Phase (May 2026)
- **May 1**: Election Season Begins (Campaign Kickoff)
- **May 15**: First Campaign Events
- **June 1**: Registration Drives Begin

### Primary Phase (June-July 2026)
- **June 15**: Party Primary Elections Start
- **July 1**: Mid-Summer Primaries
- **July 15**: VP Candidate Selection

### Convention & General Campaign (August-September 2026)
- **Aug 1**: Summer Party Conventions (DNC & RNC)
- **Sep 1**: Fall Campaign Begins
- **Sep 15**: 1st Presidential Debate ⭐
- **Sep 25**: VP Debate ⭐

### Debate & Voting Phase (October 2026)
- **Oct 1**: 2nd Presidential Debate
- **Oct 15**: 3rd Presidential Debate (Final)
- **Oct 20**: Early Voting Begins
- **Oct 31**: Campaign Finale

### Election & Results (November 2026)
- **Nov 3**: GENERAL ELECTION DAY 🗳️ (CRITICAL)
- **Nov 4**: Results Begin
- **Nov 5**: Results Called
- **Nov 10**: Recount Verification
- **Nov 25**: Certification Deadline (Safe Harbor Day)

### Electoral Process (December 2026 - January 2027)
- **Dec 14**: Electoral College Votes
- **Dec 23**: Electoral Votes to Congress
- **Jan 3**: Congress Convenes
- **Jan 6**: Electoral Vote Count (Congress Joint Session)
- **Jan 20**: INAUGURATION DAY 👏

## Important Dates to Remember

| Event | Date | Importance |
|-------|------|-----------|
| Campaign Season Starts | May 1, 2026 | 🔴 Critical |
| Voter Registration Deadline | ~Oct 4, 2026 | 🔴 Critical |
| Early Voting Begins | Oct 20, 2026 | 🟠 High |
| **ELECTION DAY** | **Nov 3, 2026** | 🔴 **CRITICAL** |
| Electoral College Votes | Dec 14, 2026 | 🟠 High |
| Congress Electoral Count | Jan 6, 2027 | 🟠 High |
| **INAUGURATION DAY** | **Jan 20, 2027** | 🔴 **CRITICAL** |

## API Endpoints

### Page Endpoints
```
GET  /                   Home page
GET  /timeline           Live timeline with WebSocket
GET  /process            Process guide (5 steps)
GET  /faq                FAQ page (10 questions)
```

### API Endpoints
```
GET  /api/election-process        Get full election process
GET  /api/steps                   Get all 5 process steps
GET  /api/timeline                Get all 25 timeline events
GET  /api/faq                     Get all 10 FAQs (with ?category filter)
GET  /api/health                  Health check
```

### Real-Time API Endpoints
```
GET  /api/live/stats                    Live statistics
GET  /api/events/by-status/<status>     Filter by pending/in-progress/completed
GET  /api/timeline/upcoming             Next 5 upcoming events
PUT  /api/timeline/<id>/status          Update event status (broadcasts)
```

## WebSocket Events (Real-Time)

The app uses WebSocket for real-time updates:

```javascript
socket.on('connection_established')  // Connected to live updates
socket.on('timeline_update')         // Event data changed
socket.on('event_status_changed')    // Status changed notification
socket.on('live_stats')              // Statistics updated
socket.on('timeline_data')           // Timeline stream
```

## Running Tests

```bash
# Run all 10 unit tests
python -m unittest tests -v

# Expected output: 10 tests pass (OK)
```

Tests cover:
- ✅ Page loading (home, process, timeline, faq)
- ✅ API endpoints
- ✅ Timeline event retrieval
- ✅ FAQ filtering
- ✅ Health checks

## Project Structure

```
election/
├── app/
│   ├── __init__.py           Flask app with SocketIO
│   ├── models.py             Database models (25 events, 5 steps, 10 FAQs)
│   ├── routes.py             API and web routes
│   ├── realtime.py           WebSocket handlers
│   └── utils.py              Utility functions
├── static/
│   ├── css/
│   │   └── main.css          Responsive styling
│   └── js/
│       └── main.js           WebSocket client & interactivity
├── templates/
│   ├── base.html             Base layout
│   ├── index.html            Home page
│   ├── timeline.html         Real-time timeline 🔴 USE THIS FOR LIVE UPDATES
│   ├── process.html          Process guide
│   └── faq.html              FAQ page
├── tests.py                  10 unit tests
├── run.py                    Flask app runner (with WebSocket)
├── requirements.txt          Dependencies
├── .env                      Environment variables
├── QUICKSTART_2026.md        This file
└── README.md                 Full documentation
```

## Database

The app uses **SQLite** for development:
```
election_assistant.db
```

When you delete this file and restart the app, it will automatically:
1. Create new database
2. Load **25 new timeline events for 2026 election**
3. Load **5 detailed process steps**
4. Load **10 comprehensive FAQs**

## Environment Variables (.env)

```ini
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///election_assistant.db
GOOGLE_MAPS_API_KEY=your-google-maps-key
GOOGLE_CALENDAR_CREDENTIALS=your-calendar-credentials
```

## Real-Time Features

### Connection Indicator
- 🟢 **Green**: Connected to live updates
- 🔴 **Red**: Disconnected (auto-reconnect)

### Live Statistics
- Connected users
- Events completed
- Events in progress
- Upcoming events

### Event Status Tracking
- **Pending** (gray): Future events
- **In-Progress** (amber glow): Happening now
- **Completed** (green): Past events

### Live Notifications
Pop-up alerts when:
- Event status changes
- Connection status changes
- Statistics update

## Troubleshooting

### Issue: Old 2024 Data Still Showing
**Solution:**
```bash
# Delete database and restart
del election_assistant.db
python run.py
```

### Issue: WebSocket Not Connecting
**Solution:**
1. Check firewall allows WebSocket
2. Hard refresh browser (Ctrl+Shift+R)
3. Check browser console for errors (F12)

### Issue: Tests Failing
**Solution:**
```bash
pip install -r requirements.txt --force-reinstall
python -m unittest tests -v
```

## Production Deployment

For production with WebSocket support:

```bash
# Install production server
pip install gunicorn eventlet

# Run with Gunicorn
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 run:app
```

Or use Docker - see REALTIME_FEATURES.md

## Key Features for 2026 Election

✅ **25 Timeline Events** from campaign start to inauguration
✅ **Real-time WebSocket** updates for live tracking
✅ **Live Statistics** - see connected users and progress
✅ **5 Process Steps** with 2026-specific dates
✅ **10 FAQs** with 2026 dates and deadlines
✅ **Debate Schedule** - 4 debates (Sep 15, 25, Oct 1, 15)
✅ **Voter Registration** deadline: ~October 4, 2026
✅ **Early Voting** dates: October 20 - November 2
✅ **Election Day** highlighted: November 3, 2026
✅ **Inauguration** tracked: January 20, 2027

## Support & Documentation

- **Full Documentation**: See README.md
- **Real-Time Features**: See REALTIME_FEATURES.md
- **Quick Start**: This file (QUICKSTART_2026.md)
- **Code Comments**: See app/ modules

## Next Steps

1. ✅ Delete old database
2. ✅ Install requirements
3. ✅ Create .env file
4. ✅ Run `python run.py`
5. ✅ Visit http://localhost:5000/timeline
6. ✅ Watch the 2026 election unfold in real-time!

---

**Ready for the 2026 Election!** 🗳️

Questions? Check the FAQ or documentation files!
