# API Reference

## Overview
Complete API documentation for the Dashboard System backend.

## Base URL
```
http://localhost:8000
```

## Authentication
Currently in development. JWT authentication will be implemented in Phase 5.

## Response Format
All responses are JSON with the following structure:
```json
{
  "data": {},
  "status": "success",
  "timestamp": "2026-01-19T10:00:00Z"
}
```

## Health Endpoints

### Check Health
Get general health status of the API.

**Request:**
```
GET /health/
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-01-19T10:00:00Z"
}
```

**Status Code:** 200

---

### Liveness Probe
Kubernetes liveness check - returns 200 if service is running.

**Request:**
```
GET /health/live
```

**Response:**
```json
{
  "status": "alive"
}
```

**Status Code:** 200

---

### Readiness Probe
Kubernetes readiness check - returns 200 if service is ready for requests.

**Request:**
```
GET /health/ready
```

**Response:**
```json
{
  "status": "ready"
}
```

**Status Code:** 200

---

## Metrics Endpoints

### Calculate Metrics
Calculate metrics for a specified time period.

**Request:**
```
POST /api/metrics/calculate
Content-Type: application/json

{
  "start_date": "2026-01-12T00:00:00Z",
  "end_date": "2026-01-19T23:59:59Z",
  "metric_type": "all"
}
```

**Parameters:**
- `start_date` (datetime, optional): Start of period. Default: 7 days ago
- `end_date` (datetime, optional): End of period. Default: now
- `metric_type` (string, optional): Type of metrics. Default: "all"

**Response:**
```json
{
  "metrics": {
    "total_predictions": 1523,
    "average_accuracy": 0.92,
    "active_models": 3,
    "system_uptime": "99.5%",
    "average_response_time_ms": 145,
    "prediction_distribution": {
      "success": 1490,
      "errors": 33
    }
  },
  "timestamp": "2026-01-19T10:00:00Z"
}
```

**Status Code:** 200

---

### Get Metrics Summary
Get a quick summary of all current metrics.

**Request:**
```
GET /api/metrics/summary
```

**Response:**
```json
{
  "status": "operational",
  "total_models": 3,
  "active_predictions_last_hour": 234,
  "total_predictions": 45678,
  "average_confidence": 0.91,
  "system_health": "good"
}
```

**Status Code:** 200

---

### Get Historical Metrics
Get historical metric data for the specified number of days.

**Request:**
```
GET /api/metrics/historical/{days}
```

**Path Parameters:**
- `days` (integer, required): Number of days of historical data (1-365)

**Response:**
```json
{
  "period_days": 7,
  "start_date": "2026-01-12T00:00:00Z",
  "end_date": "2026-01-19T00:00:00Z",
  "predictions_per_day": [
    {
      "date": "2026-01-19",
      "count": 1700
    },
    {
      "date": "2026-01-18",
      "count": 1600
    }
  ],
  "accuracy_trend": [
    {
      "date": "2026-01-19",
      "accuracy": 0.927
    },
    {
      "date": "2026-01-18",
      "accuracy": 0.925
    }
  ]
}
```

**Status Code:** 200

---

## Error Handling

All errors follow this format:

```json
{
  "detail": "Error description"
}
```

**Common Error Codes:**

| Code | Meaning | Example |
|------|---------|---------|
| 400 | Bad Request | Invalid input format |
| 404 | Not Found | Resource doesn't exist |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Unexpected error |
| 503 | Service Unavailable | Server overloaded |

---

## Rate Limiting
To be implemented in Phase 7: Testing & Quality

Planned limits:
- 100 requests per minute per IP
- 10000 requests per day per API key

---

## Pagination
Not currently applicable. Will be added when needed for list endpoints.

**Planned Format:**
```json
{
  "data": [],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 100
  }
}
```

---

## Versioning
Current API version: 1.0.0

Future versions will use URL versioning:
- `/api/v1/...`
- `/api/v2/...`

---

## CORS Headers
The API allows requests from:
- `http://localhost:3000` (development)
- `http://localhost:5173` (Vite dev server)

Additional origins can be configured in `.env`.

---

## Examples

### Python Request
```python
import requests

# Get metrics
response = requests.get('http://localhost:8000/api/metrics/summary')
metrics = response.json()
print(f"System Status: {metrics['status']}")
```

### JavaScript/Fetch Request
```javascript
// Get metrics
const metricsResponse = await fetch('http://localhost:8000/api/metrics/summary');
const metrics = await metricsResponse.json();
console.log(`System Status: ${metrics.status}`);
```

### cURL Request
```bash
# Get metrics summary
curl http://localhost:8000/api/metrics/summary

# Get historical metrics
curl http://localhost:8000/api/metrics/historical/7
```

---

## Interactive Documentation
Visit http://localhost:8000/docs for interactive API documentation with Swagger UI.
