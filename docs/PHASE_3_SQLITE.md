# Phase 3: Database Integration - SQLite Implementation

## Overview
This document guides you through the SQLite database implementation for the Dashboard System.

## What's Been Created

### 1. Database Models (`backend/app/models/database.py`)
Complete SQLAlchemy ORM models for:

- **Metric** - System and application metrics
- **SystemHealth** - Overall system health status
- **AuditLog** - All system events and user actions
- **Alert** - Triggered alerts and monitoring
- **Configuration** - Application settings
- **Event** - System and application events

### 2. Database Utilities (`backend/app/utils/db.py`)
Helper functions for:

- `get_database_url()` - Get SQLite path
- `get_db()` - FastAPI dependency for getting sessions
- `init_db()` - Initialize database (create tables)
- `drop_db()` - Drop all tables (dev only)
- `reset_db()` - Reset database (dev only)

### 3. Configuration Updates (`backend/app/config.py`)
- Simplified config for SQLite
- `DB_FILE_PATH` - SQLite database file location
- Default: `dashboard.db` in current directory

### 4. Application Initialization (`backend/main.py`)
- Database initialization on startup
- Error handling for database issues

## Database Schema

### Tables Created:

#### 1. metrics
Stores all system metrics
```
- id (Primary Key)
- metric_id (UUID, unique)
- metric_type (Index)
- metric_name
- metric_value (Float)
- unit
- description
- recorded_at (DateTime, Index)
- created_at
- updated_at
```

#### 2. system_health
Tracks overall system health
```
- id (Primary Key)
- status (health, warning, critical)
- uptime_percentage
- response_time_ms
- error_count
- error_rate_percentage
- cpu_usage_percentage
- memory_usage_percentage
- disk_usage_percentage
- recorded_at (DateTime, Index)
- created_at
```

#### 3. audit_logs
Audit trail of all events
```
- id (Primary Key)
- event_type (Index)
- action
- description
- user_id
- source_ip
- status
- status_code
- details (JSON)
- created_at (DateTime, Index)
```

#### 4. alerts
Alert management
```
- id (Primary Key)
- alert_id (UUID, unique)
- alert_type (Index)
- title
- description
- severity
- metric_id (Foreign Key to metrics)
- threshold_value
- actual_value
- is_resolved
- resolution_notes
- triggered_at (DateTime, Index)
- resolved_at
- created_at
```

#### 5. configuration
Application settings
```
- id (Primary Key)
- config_key (unique)
- config_value
- config_type
- description
- is_active
- created_at
- updated_at
```

#### 6. events
System events
```
- id (Primary Key)
- event_id (UUID, unique)
- event_type (Index)
- event_name
- event_data (JSON)
- severity
- source
- occurred_at (DateTime, Index)
- created_at
```

## Setup Instructions

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

This installs:
- `sqlalchemy==2.0.23` - ORM framework
- `alembic==1.13.0` - Database migrations (for future use)
- SQLite support (built-in with Python)

### 2. Update .env File
Create `.env` from `.env.example`:
```bash
cp .env.example .env
```

For SQLite (default):
```
DATABASE_URL=
DB_FILE_PATH=dashboard.db
```

### 3. Run Application
The database will initialize automatically on startup:
```bash
python main.py
```

You should see:
```
INFO:     Database URL: sqlite:///./dashboard.db
INFO:     ✓ Database initialized successfully
INFO:     Application starting up...
```

### 4. Verify Database Creation
Check for `dashboard.db` file:
```bash
ls -lh dashboard.db
```

## Using the Database in Routes

### Example: Querying Metrics
```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.utils.db import get_db
from app.models.database import Metric
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/api/metrics/")
async def get_metrics(db: Session = Depends(get_db)):
    """Get all metrics from last 7 days"""
    last_7_days = datetime.utcnow() - timedelta(days=7)
    
    metrics = db.query(Metric)\
        .filter(Metric.recorded_at >= last_7_days)\
        .all()
    
    return metrics
```

### Example: Creating Records
```python
from app.models.database import Metric

@router.post("/api/metrics/record")
async def record_metric(
    metric_type: str,
    metric_value: float,
    db: Session = Depends(get_db)
):
    """Record a new metric"""
    new_metric = Metric(
        metric_type=metric_type,
        metric_value=metric_value,
        unit="ms"
    )
    
    db.add(new_metric)
    db.commit()
    db.refresh(new_metric)
    
    return new_metric
```

### Example: Updating Records
```python
@router.put("/api/metrics/{metric_id}")
async def update_metric(
    metric_id: int,
    metric_value: float,
    db: Session = Depends(get_db)
):
    """Update a metric"""
    metric = db.query(Metric).filter(Metric.id == metric_id).first()
    
    if not metric:
        raise HTTPException(status_code=404, detail="Metric not found")
    
    metric.metric_value = metric_value
    metric.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(metric)
    
    return metric
```

## Database Development Tools

### View SQLite Database
Using command line:
```bash
# Connect to database
sqlite3 dashboard.db

# List tables
.tables

# View schema
.schema

# Query data
SELECT * FROM metrics LIMIT 10;
```

Using Python:
```python
from app.utils.db import get_engine
import pandas as pd

engine = get_engine()

# Read metrics table
metrics = pd.read_sql_table('metrics', engine)
print(metrics)
```

## Helpful Functions in db.py

### Reset Database (Development Only)
```python
from app.utils.db import reset_db

# This drops all tables and recreates them
reset_db()
```

### Get Direct Session
```python
from app.utils.db import get_session_local

# For scripts/testing (not in routes)
SessionLocal = get_session_local()
db = SessionLocal()

try:
    metrics = db.query(Metric).all()
    print(metrics)
finally:
    db.close()
```

## Next Steps

### Phase 4: Metrics Service Implementation
Update `backend/app/services/metrics_service.py` to:
1. Query real data from database
2. Calculate metrics from stored data
3. Implement caching with Redis
4. Provide historical aggregation

### Example Update:
```python
async def _compute_metrics(self, start_date, end_date, metric_type):
    """
    Compute metrics from database
    """
    from app.utils.db import get_session_local
    from app.models.database import Metric
    
    SessionLocal = get_session_local()
    db = SessionLocal()
    
    try:
        # Query metrics from database
        metrics = db.query(Metric).filter(
            Metric.recorded_at >= start_date,
            Metric.recorded_at <= end_date
        ).all()
        
        # Calculate statistics
        if metrics:
            values = [m.metric_value for m in metrics]
            return {
                "total": len(metrics),
                "average": sum(values) / len(values),
                "min": min(values),
                "max": max(values),
            }
    finally:
        db.close()
```

## Database Migrations (Future)

When you need to modify the schema, use Alembic:

```bash
# Initialize migrations (one time)
alembic init migrations

# Create a migration
alembic revision --autogenerate -m "Add new column"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Troubleshooting

### Database Locked Error
SQLite locks when multiple processes access it. For production, migrate to PostgreSQL.

Solution for development:
```python
# In db.py, the configuration already handles this
connect_args={"check_same_thread": False}
```

### Table Not Created
If tables aren't created, call manually:
```python
from app.utils.db import init_db
init_db()
```

### Clear All Data (Development)
```python
from app.utils.db import reset_db
reset_db()  # WARNING: Deletes all data!
```

## Performance Considerations

### SQLite Strengths
✓ Zero setup
✓ File-based (portable)
✓ Good for development
✓ No server needed
✓ Easy to backup (just copy file)

### SQLite Limitations
✗ Single-writer limitation
✗ Not ideal for high concurrency
✗ Limited to local filesystem
✗ Not suitable for production (scale)

### For Production
Consider migrating to PostgreSQL:
```
DATABASE_URL=postgresql://user:pass@localhost:5432/dashboard_db
```

## File Locations

```
backend/
├── app/
│   ├── models/
│   │   └── database.py          ← ORM Models (NEW)
│   ├── utils/
│   │   └── db.py                ← Database utilities (NEW)
│   └── config.py                ← Updated for SQLite
├── main.py                      ← Updated with init_db()
└── requirements.txt             ← Updated (alembic added)
```

## Verification Checklist

- ✓ `backend/app/models/database.py` - 6 models created
- ✓ `backend/app/utils/db.py` - Database utilities created
- ✓ `backend/app/config.py` - Updated for SQLite
- ✓ `backend/main.py` - Database initialization added
- ✓ `backend/requirements.txt` - Alembic added
- ✓ `.env.example` - Updated for SQLite
- ✓ Database auto-initializes on app startup

## Ready for Phase 4?

Once verified, you're ready to:
1. Integrate metrics_service with database queries
2. Add data collection endpoints
3. Implement caching strategy
4. Build historical data aggregation

Next: **Update backend/app/services/metrics_service.py** to use the database!
