# Dashboard System Development Instructions

## Overview
This document provides comprehensive instructions for developers to develop, maintain, and extend the Dashboard System. The system consists of a Python/FastAPI backend for metrics management and a React frontend for visualization and user interaction.

## Project Structure
```
server/
├── backend/                 # Python FastAPI application
│   ├── app/
│   │   ├── models/         # Data models and schemas
│   │   ├── routes/         # API endpoints
│   │   ├── services/       # Business logic (metrics)
│   │   ├── utils/          # Utility functions
│   │   └── config.py       # Configuration settings
│   ├── main.py             # Application entry point
│   └── requirements.txt     # Python dependencies
├── frontend/                # React/Vite application
│   ├── src/
│   │   ├── components/     # Reusable React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API and state management
│   │   └── styles/         # CSS stylesheets
│   ├── package.json        # NPM dependencies
│   └── vite.config.js      # Vite configuration
├── config/                  # Configuration files
├── docs/                    # Documentation
└── README.md               # Project README
```

## Technology Stack

### Backend
- **Framework**: FastAPI (async Python web framework)
- **Server**: Uvicorn (ASGI server)
- **Validation**: Pydantic (data validation)
- **Data Processing**: pandas, numpy
- **Database**: PostgreSQL (recommended)
- **ORM**: SQLAlchemy

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Router**: React Router v6
- **HTTP Client**: Axios
- **State Management**: Zustand
- **Charting**: Recharts
- **Data Fetching**: TanStack Query

## Development Phases

### Phase 1: Backend Setup (COMPLETED)
**Objective**: Initialize FastAPI backend with core structure

**Tasks**:
- ✅ Create Python virtual environment and install dependencies
- ✅ Set up FastAPI application structure
- ✅ Create configuration system with environment variables
- ✅ Implement health check endpoints
- ✅ Create API route structure
- ✅ Set up logging

**Deliverables**:
- Working FastAPI server on port 8000
- Health check endpoints (`/health/`, `/health/live`, `/health/ready`)
- Proper error handling and logging

### Phase 2: Frontend Setup (COMPLETED)
**Objective**: Initialize React frontend with core components

**Tasks**:
- ✅ Set up Vite + React project
- ✅ Create Layout component with navigation
- ✅ Set up API client service
- ✅ Create Zustand state stores
- ✅ Build dashboard page with metrics
- ✅ Style components with CSS

**Deliverables**:
- React development server on port 3000
- Dashboard page showing metrics
- Reusable components (MetricsCard, TrendChart)

### Phase 3: Database Integration (NEXT)
**Objective**: Connect application to PostgreSQL database

**Instructions**:
1. Create database schema
   - Define tables for metrics, audit logs
   - Set up indices for query performance
   - Create migration scripts

2. Implement SQLAlchemy models
   - Create ORM models in `backend/app/models/database.py`
   - Define relationships between tables
   - Add validation constraints

3. Add database operations
   - Implement CRUD operations for all entities
   - Add transaction management
   - Implement connection pooling

**Success Criteria**:
- Database connects without errors
- Data persists correctly
- Queries execute in <100ms
- Migrations run cleanly

### Phase 4: Metrics Service Implementation
**Objective**: Implement dashboard metrics calculation

**Instructions**:
1. Complete `MetricsService._compute_metrics()` method
   - Connect to database or data source
   - Calculate metrics indicators
   - Compute performance indicators
   - Support time-range filtering

2. Implement caching mechanism
   - Cache metrics for 5 minutes
   - Invalidate cache on new data
   - Track cache hit/miss rates

3. Add historical data retrieval
   - Query time-series data from database
   - Format data for charting
   - Support date range queries

**Success Criteria**:
- Metrics calculated accurately
- Response time <1000ms
- Historical data returns 7-30 days of history
- Proper error handling for missing data

### Phase 5: Authentication & Authorization
**Objective**: Implement secure API access

**Instructions**:
1. Implement JWT authentication
   - Create `/api/auth/login` endpoint
   - Generate JWT tokens
   - Validate tokens on protected routes

2. Add role-based access control
   - Define user roles (admin, analyst, viewer)
   - Implement permission checking
   - Add role validation middleware

3. Secure database credentials
   - Use environment variables
   - Implement secrets management
   - Add audit logging for access

**Success Criteria**:
- Authentication works correctly
- Unauthorized requests rejected
- Tokens expire properly
- Audit logs track all access

### Phase 6: Frontend Integration
**Objective**: Connect frontend to backend APIs

**Instructions**:
1. Complete API client implementation
   - Test all API endpoints
   - Implement retry logic
   - Add proper error handling

2. Update React components
   - Fetch real data from API
   - Handle loading states
   - Display errors properly
   - Update stores with real data

3. Add real-time updates
   - Implement WebSocket for live metrics
   - Update dashboard automatically
   - Handle connection losses

**Success Criteria**:
- All API calls work correctly
- UI updates with real data
- Errors display user-friendly messages
- Performance acceptable (< 2s page load)

### Phase 7: Testing & Quality
**Objective**: Ensure code quality and reliability

**Instructions**:
1. Backend testing
   - Write unit tests for services
   - Create integration tests for endpoints
   - Aim for >80% code coverage
   - Test error cases

2. Frontend testing
   - Write component tests with React Testing Library
   - Test state management
   - Test API integration
   - Test error scenarios

3. Performance testing
   - Load test API endpoints
   - Measure response times
   - Identify bottlenecks
   - Optimize as needed

**Success Criteria**:
- >80% test coverage
- All tests pass
- No critical performance issues
- Code quality score >A

### Phase 8: Deployment
**Objective**: Prepare application for production

**Instructions**:
1. Backend deployment
   - Create Docker container
   - Set up environment variables
   - Configure reverse proxy
   - Set up monitoring

2. Frontend deployment
   - Build optimized production bundle
   - Set up CDN
   - Configure SSL/TLS
   - Set up analytics

3. DevOps setup
   - Create CI/CD pipeline
   - Set up automated testing
   - Create deployment scripts
   - Set up monitoring and alerts

**Success Criteria**:
- Application runs in Docker
- All tests pass in CI/CD
- Performance acceptable
- Monitoring active

## API Reference

### Health Endpoints
```
GET /health/                    # Full health check
GET /health/live                # Liveness probe
GET /health/ready               # Readiness probe
```

### Metrics Endpoints
```
POST /api/metrics/calculate     # Calculate metrics
GET  /api/metrics/summary       # Get metrics summary
GET  /api/metrics/historical/{days}  # Get historical data
```

## Code Standards

### Python
- Follow PEP 8 style guide
- Use type hints for all functions
- Add docstrings to all modules and functions
- Use async/await for I/O operations
- Maximum line length: 100 characters

### JavaScript/React
- Use functional components with hooks
- Follow airbnb style guide
- Add JSDoc comments for complex functions
- Use meaningful variable names
- Proper error handling in all async operations

### Documentation
- Add docstrings/JSDoc to all public functions
- Include parameter and return type information
- Add examples for complex functions
- Keep documentation up-to-date

## Configuration

### Environment Variables
Create `.env` file in project root:
```
# Backend
FASTAPI_ENV=development
DEBUG=False
SECRET_KEY=your-secret-key

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/dashboard_db

# Frontend
REACT_APP_API_URL=http://localhost:8000
```

## Common Tasks

### Running the Application

**Backend**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**Frontend**:
```bash
cd frontend
npm install
npm run dev
```

### Adding a New API Endpoint
1. Create route file in `backend/app/routes/`
2. Define Pydantic schemas for request/response
3. Implement route handler with proper error handling
4. Add documentation and type hints
5. Include in main.py with `app.include_router()`

### Adding a New Component
1. Create component file in `frontend/src/components/`
2. Add JSDoc comments
3. Use proper React hooks
4. Add corresponding CSS in `styles/`
5. Import and use in pages

## Debugging

### Backend Debug Mode
Set `DEBUG=True` in `.env` to enable:
- Detailed error messages
- Automatic reload on code changes
- Increased logging verbosity

### Frontend Debug Mode
- Open browser DevTools (F12)
- Check React DevTools extension
- Review Network tab for API calls
- Check Application tab for local state

### Common Issues

**Port Already in Use**:
```bash
# Find process using port 8000
lsof -i :8000
# Kill process
kill -9 <PID>
```

**Database Connection Error**:
- Verify DATABASE_URL is correct
- Ensure PostgreSQL is running
- Check credentials

**API Call Fails**:
- Check CORS settings in `app/config.py`
- Verify backend is running
- Check API endpoint URL in frontend

## Maintenance

### Regular Tasks
- Monitor application logs
- Review error rates
- Check database performance
- Update dependencies monthly
- Review and optimize slow queries

### Monitoring Points
- API response times
- System resource usage
- Error rates
- User activity

## Future Enhancements
- Real-time WebSocket updates
- Advanced filtering and search
- Custom metric definitions
- Automated alerts
- Advanced visualizations
- Export functionality

## Support & Resources

- **API Documentation**: http://localhost:8000/docs
- **React Documentation**: https://react.dev
- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **Recharts**: https://recharts.org

## Checklist for New Development

### Before Starting
- [ ] Understand requirements
- [ ] Review existing code
- [ ] Check code standards
- [ ] Set up development environment

### During Development
- [ ] Write tests first (TDD)
- [ ] Follow code standards
- [ ] Add documentation
- [ ] Get code review
- [ ] Test error cases

### Before Committing
- [ ] All tests pass
- [ ] Code meets standards
- [ ] Documentation complete
- [ ] No console errors
- [ ] Performance acceptable

### Deployment
- [ ] All tests pass
- [ ] Code reviewed and approved
- [ ] Documentation updated
- [ ] Performance tested
- [ ] Monitoring configured
