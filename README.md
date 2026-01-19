# Beacon Detection System

A lightweight Flask-based web application for tracking student location via Bluetooth beacon detection events from ESP32 gateways.

## Quick Start

```bash
cd beacon-app

# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialize database with sample data
python init_sample_data.py

# Run server
python app.py

# Open dashboard
# http://localhost:5000
```

## What's Included

- **Flask Web Application** - Beacon detection dashboard and management system
- **SQLite Database** - Zero-setup embedded database with 3 tables (students, gateways, beacon_logs)
- **REST API** - POST `/api/beacon-event` endpoint for ESP32 gateway integration
- **Dashboard Pages** - Student/gateway management, live monitoring, reports
- **Responsive UI** - Clean HTML/CSS templates, mobile-friendly
- **Sample Data** - Pre-loaded with 4 students, 3 gateways, 73 beacon events

## Features

✅ **Student Management** - CRUD operations, activate/deactivate tracking
✅ **Gateway Management** - Register and manage ESP32 beacon detection points
✅ **Live Monitoring** - Real-time beacon event stream (auto-refreshes)
✅ **Reports**:
  - Daily attendance (first detection + count per student)
  - Student movement history (location tracking with date filtering)
  - Daily aggregate (detection counts over time)
✅ **API Endpoint** - HTTP POST for ESP32 gateway beacon submission
✅ **Offline Ready** - Complete local deployment, no cloud needed

## Technology Stack

- **Backend:** Flask 3.0.0
- **Database:** SQLite + SQLAlchemy ORM 2.0.45
- **Frontend:** Jinja2 templates + HTML/CSS (responsive)
- **Language:** Python 3.10+

## Directory Structure

```
server/
├── beacon-app/              # Main Flask application
│   ├── app.py               # Entry point
│   ├── database.py          # DB configuration
│   ├── models.py            # ORM models
│   ├── routes/              # API & dashboard routes
│   ├── templates/           # Jinja2 HTML
│   ├── static/css/          # Styling
│   ├── beacon_system.db     # SQLite database
│   ├── requirements.txt
│   ├── init_sample_data.py
│   ├── README.md            # Detailed docs
│   └── ACCEPTANCE_TESTS.md
├── docs/                    # Documentation
└── README.md                # This file
```

## Quick API Example

```bash
curl -X POST http://localhost:5000/api/beacon-event \
  -H "Content-Type: application/json" \
  -d '{
    "mac_address": "AA:BB:CC:DD:EE:01",
    "uuid": "550e8400-e29b-41d4-a716-446655440001",
    "gateway_id": "GATEWAY_ENTRANCE",
    "rssi": -48,
    "timestamp": "2026-01-19T21:51:00"
  }'
```

Response: `{"ok": true, "log_id": 75}`

## Documentation

- **[beacon-app/README.md](beacon-app/README.md)** - Complete setup & usage guide
- **[beacon-app/IMPLEMENTATION_COMPLETE.md](beacon-app/IMPLEMENTATION_COMPLETE.md)** - Technical details
- **[beacon-app/ACCEPTANCE_TESTS.md](beacon-app/ACCEPTANCE_TESTS.md)** - All tests documented

## Deployment

### Local Network (Raspberry Pi)
```bash
cd beacon-app
source venv/bin/activate
python app.py
# Access: http://<pi-ip>:5000
```

### Docker
```bash
cd beacon-app
docker build -t beacon-app .
docker run -p 5000:5000 beacon-app
```

## Status

✅ **Production Ready** - Complete, tested, fully documented
✅ **All tests passing** - API, dashboard, database verified
✅ **Zero setup** - Database auto-creates on startup
✅ **Offline capable** - Works completely locally

---

For detailed documentation, see [beacon-app/README.md](beacon-app/README.md)
