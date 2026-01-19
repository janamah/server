# Beacon Detection System

A lightweight, Flask-based web application for tracking student location via Bluetooth beacon detection on local networks. Perfect for deployments on Raspberry Pi or laptops without cloud dependencies.

## Features

✅ **Beacon Event Ingestion** - HTTP API for ESP32 gateways to submit detection events  
✅ **Student Management** - CRUD operations with UUID and MAC address tracking  
✅ **Gateway Management** - Configure multiple beacon detection points  
✅ **Live Monitoring** - Real-time detection dashboard (auto-refresh)  
✅ **Reports**:
- Daily attendance (first detection + total count per student)
- Student movement history (location tracking with date filtering)
- Daily aggregate (detection counts over time)

✅ **SQLite Database** - Zero-setup embedded database, portable and easy to backup  
✅ **Responsive UI** - Clean, minimal dashboard templates (Jinja2 + HTML/CSS)  
✅ **Offline Ready** - Runs completely locally on single node

## Technology Stack

- **Backend:** Flask 3.0.0
- **Database:** SQLite + SQLAlchemy ORM 2.0.23
- **Frontend:** Jinja2 templates + HTML/CSS
- **Language:** Python 3.10+
- **Deployment:** Single-node (Raspberry Pi, laptop, Docker)

## Project Structure

```
beacon-app/
├── app.py                 # Flask app entry point
├── database.py            # Database configuration & session management
├── models.py              # SQLAlchemy ORM models (Student, Gateway, BeaconLog)
├── routes/
│   ├── api.py             # API endpoint: POST /api/beacon-event
│   └── dashboard.py       # Dashboard routes (students, gateways, live, reports)
├── templates/
│   ├── base.html          # Base template (navbar, layout)
│   ├── home.html          # Home page with statistics
│   ├── students/          # Student CRUD templates
│   ├── gateways/          # Gateway CRUD templates
│   ├── live.html          # Live monitoring page
│   └── reports/           # Report templates
├── static/
│   └── css/
│       └── style.css      # Minimal CSS styling
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## Database Schema

### students
| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PK | - |
| student_name | TEXT | - |
| student_number | TEXT | - |
| class_name | TEXT | - |
| uuid | TEXT UNIQUE | Beacon UUID identifier |
| mac_address | TEXT UNIQUE | Optional device MAC |
| active | BOOLEAN | Track if student is active |
| created_at | DATETIME | - |
| updated_at | DATETIME | - |

### gateways
| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PK | - |
| gateway_id | TEXT UNIQUE | e.g., "GATEWAY_DOOR_1" |
| location | TEXT | Physical location |
| created_at | DATETIME | - |
| updated_at | DATETIME | - |

### beacon_logs
| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PK | - |
| student_id | INTEGER FK | Reference to students.id |
| gateway_id | INTEGER FK | Reference to gateways.id |
| rssi | INTEGER | Signal strength (-100 to 0) |
| timestamp | DATETIME | When beacon was detected |
| created_at | DATETIME | - |

## Setup & Installation

### Prerequisites
- Python 3.10+
- pip (Python package manager)

### 1. Clone or Download Project

```bash
cd /home/pi/Desktop/server/beacon-app
# or wherever you placed the project
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize Database

The database is automatically created on first run. To manually initialize:

```bash
python -c "from database import init_db; init_db()"
```

### 5. Run the Application

```bash
python app.py
```

The server will start on `http://0.0.0.0:5000` (accessible from any machine on the network).

```
 * Running on http://0.0.0.0:5000
 * Press CTRL+C to quit
```

### 6. Access Dashboard

Open your browser to:
- **Local:** `http://localhost:5000`
- **Remote:** `http://<your-pi-ip>:5000`

## Quick Start

### 1. Add a Gateway

1. Go to **Gateways** → **+ Add Gateway**
2. Enter:
   - Gateway ID: `GATEWAY_DOOR_1`
   - Location: `Main Entrance`
3. Click "Add Gateway"

### 2. Add a Student

1. Go to **Students** → **+ Add Student**
2. Enter:
   - Student Name: `John Doe`
   - Student Number: `12345`
   - Class: `Class A`
   - UUID: `123e4567-e89b-12d3-a456-426614174000`
   - MAC Address (optional): `AA:BB:CC:DD:EE:FF`
3. Click "Add Student"

### 3. Test API with curl

Send a beacon detection event:

```bash
curl -X POST http://localhost:5000/api/beacon-event \
  -H "Content-Type: application/json" \
  -d '{
    "mac_address": "AA:BB:CC:DD:EE:FF",
    "uuid": "123e4567-e89b-12d3-a456-426614174000",
    "gateway_id": "GATEWAY_DOOR_1",
    "rssi": -48,
    "timestamp": "2026-01-19T08:15:30"
  }'
```

**Success Response:**
```json
{
  "ok": true,
  "log_id": 1
}
```

**Error Responses:**
- 400: Missing/invalid fields
- 404: Unknown student UUID or gateway_id
- 409: MAC address mismatch

### 4. View Live Detections

Go to **Live** to see real-time beacon detections (auto-refreshes every 10 seconds).

### 5. Generate Reports

**Daily Attendance:**
- Go to **Reports** → **Daily Attendance Report**
- Select a date
- See first detection and total count per student

**Student History:**
- Go to **Reports** → **Student Movement History**
- Select a student and date range
- View all gateway detections with RSSI

**Daily Aggregate:**
- Go to **Reports** → **Daily Aggregate Report**
- Select date range
- See total detections per day

## API Documentation

### POST /api/beacon-event

Ingest beacon detection event from ESP32 gateway.

**Request:**
```json
{
  "mac_address": "AA:BB:CC:DD:EE:FF",
  "uuid": "123e4567-e89b-12d3-a456-426614174000",
  "gateway_id": "GATEWAY_DOOR_1",
  "rssi": -48,
  "timestamp": "2026-01-19T08:15:30"
}
```

**Response (200 OK):**
```json
{
  "ok": true,
  "log_id": 123
}
```

**Errors:**
- **400 Bad Request:** Missing or invalid fields
- **404 Not Found:** Unknown student UUID or gateway_id
- **409 Conflict:** MAC address mismatch (if student has MAC stored)
- **500 Internal Error:** Server error

**Validation Rules:**
- `uuid` must match a registered student's UUID
- `gateway_id` must match a registered gateway
- Student must be marked as "active"
- If student has a MAC stored, it must match the incoming MAC
- All fields are required
- `rssi` must be an integer
- `timestamp` must be ISO 8601 format

## Environment Configuration

Create a `.env` file in the app root:

```
# .env
FLASK_ENV=development
DEBUG=True
SECRET_KEY=your-secret-key-here
PORT=5000
DB_FILE=beacon_system.db
```

## Database Management

### Backup Database

```bash
cp beacon_system.db beacon_system.db.backup
```

### Reset Database (WARNING: Deletes all data!)

```bash
python -c "from database import reset_db; reset_db()"
```

### View Database (if sqlite3 installed)

```bash
sqlite3 beacon_system.db
.tables
.schema
SELECT COUNT(*) FROM beacon_logs;
```

## Deployment

### Raspberry Pi (recommended)

```bash
# Install Python 3.10+
sudo apt-get update
sudo apt-get install python3-pip python3-venv

# Clone/download project
cd /home/pi/projects/beacon-app

# Setup and run
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

### systemd Service (for auto-start)

Create `/etc/systemd/system/beacon-app.service`:

```ini
[Unit]
Description=Beacon Detection System
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/projects/beacon-app
ExecStart=/home/pi/projects/beacon-app/venv/bin/python app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable beacon-app
sudo systemctl start beacon-app
sudo systemctl status beacon-app
```

### Docker (optional)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["python", "app.py"]
```

```bash
docker build -t beacon-app .
docker run -p 5000:5000 -v $(pwd)/data:/app/data beacon-app
```

## Troubleshooting

### Database Locked Error

SQLite has single-writer limitation. If you get "database is locked":
- Ensure only one Flask instance is running
- Restart the application

### API Returns 404 for Known Student

Check:
- Student UUID is exactly as registered (case-sensitive)
- Student is marked as "active"
- Gateway is registered with correct gateway_id

### No Data in Reports

- Verify beacon events are being POSTed to API
- Check "Live" page to confirm detections are recorded
- Verify timestamps are correct

### Port Already in Use

Change port in code or use environment:

```bash
PORT=8000 python app.py
```

## Development Notes

### Adding New Report Type

1. Create template in `templates/reports/new_report.html`
2. Add route in `routes/dashboard.py`:
   ```python
   @dashboard_bp.route('/reports/new-report')
   def report_new():
       # Query and render
       return render_template('reports/new_report.html', data=data)
   ```
3. Link from `templates/reports/index.html`

### Database Queries

Use in routes:

```python
from database import SessionLocal
from models import BeaconLog, Student, Gateway
from sqlalchemy import func

db = SessionLocal()
try:
    logs = db.query(BeaconLog).filter(...).all()
finally:
    db.close()
```

## Limitations & Future Enhancements

### Current Limitations
- Single-node SQLite (not ideal for high concurrency)
- No user authentication
- No API rate limiting
- Limited to local network (no cloud sync)

### Future Enhancements
- PostgreSQL support for production scale
- User authentication & access control
- Redis caching for reports
- Batch import/export
- Webhook notifications
- Mobile app companion
- Advanced analytics (heatmaps, dwell time)

## License

MIT License - Use freely in educational and commercial projects.

## Support

For issues or feature requests:
1. Check the troubleshooting section
2. Review database logs in `beacon_system.db`
3. Enable DEBUG mode and check Flask output

## Quick Commands Reference

```bash
# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run
python app.py

# Test API
curl -X POST http://localhost:5000/api/beacon-event \
  -H "Content-Type: application/json" \
  -d '{"mac_address":"AA:BB:CC:DD:EE:FF","uuid":"123e4567-e89b-12d3-a456-426614174000","gateway_id":"GATEWAY_DOOR_1","rssi":-48,"timestamp":"2026-01-19T08:15:30"}'

# Reset database
python -c "from database import reset_db; reset_db()"

# View database
sqlite3 beacon_system.db ".tables"
```

---

Built with ❤️ for offline, local network beacon tracking systems.
