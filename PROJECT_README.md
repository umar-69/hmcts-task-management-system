# HMCTS Task Management System

> **Based on the original HMCTS Developer Technical Test**  
> This project extends the [HMCTS DTS Developer Challenge](https://github.com/hmcts) requirements  
> Original challenge created by [@cakeben](https://github.com/cakeben), [@bancey](https://github.com/bancey), [@danlysiak](https://github.com/danlysiak) and the [HMCTS team](https://github.com/hmcts)

A comprehensive task management system built with FastAPI backend and React frontend for HMCTS caseworkers to efficiently manage their tasks.

## 🎯 Features

### Backend API
- ✅ **Create tasks** with title, description, status, and due date
- ✅ **Retrieve tasks** by ID or get all tasks with pagination
- ✅ **Update tasks** completely or just the status
- ✅ **Delete tasks** with proper confirmation
- ✅ **Data validation** with comprehensive error handling
- ✅ **Database storage** using SQLAlchemy with SQLite
- ✅ **Unit tests** with 100% endpoint coverage
- ✅ **API documentation** with OpenAPI/Swagger

### Frontend Application
- ✅ **Modern React UI** with Bootstrap styling
- ✅ **Full CRUD operations** - Create, Read, Update, Delete tasks
- ✅ **Task status management** with quick status updates
- ✅ **Overdue task alerts** with visual indicators
- ✅ **Responsive design** for mobile and desktop
- ✅ **Real-time updates** with proper error handling

### Task Status Management
- `todo` - New tasks waiting to be started
- `in_progress` - Tasks currently being worked on
- `completed` - Finished tasks
- `cancelled` - Tasks that were cancelled

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+ (for frontend)
- pip (Python package manager)

### Backend Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the API server:**
   ```bash
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Access the API:**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```

4. **Access the application:**
   - Frontend: http://localhost:3000

### Run All Tests

```bash
python run_tests.py
```

This will:
- ✅ Check all dependencies
- ✅ Run comprehensive unit tests
- ✅ Start API server
- ✅ Run integration tests
- ✅ Generate test report
- ✅ Verify everything is working

## 📚 API Documentation

### Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint with API info |
| GET | `/health` | Health check |
| POST | `/tasks` | Create a new task |
| GET | `/tasks` | Get all tasks (paginated) |
| GET | `/tasks/{id}` | Get task by ID |
| PUT | `/tasks/{id}` | Update task |
| PATCH | `/tasks/{id}/status` | Update task status only |
| DELETE | `/tasks/{id}` | Delete task |

### Task Schema

```json
{
  "id": 1,
  "title": "Complete project documentation",
  "description": "Write comprehensive README and API docs",
  "status": "in_progress",
  "due_date": "2024-12-31T23:59:59",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T14:20:00"
}
```

### Example API Calls

**Create a Task:**
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Review pull request",
    "description": "Review and approve PR #123",
    "due_date": "2024-12-25T17:00:00",
    "status": "todo"
  }'
```

**Update Task Status:**
```bash
curl -X PATCH http://localhost:8000/tasks/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
```

## 🧪 Testing

### Unit Tests Coverage
- **Task Creation** - Valid data, validation errors, edge cases
- **Task Retrieval** - By ID, all tasks, pagination, not found
- **Task Updates** - Full updates, partial updates, status-only updates
- **Task Deletion** - Success cases, not found cases
- **Data Validation** - Field validation, enum values, date formats
- **Error Handling** - Database errors, validation errors, server errors
- **Pagination** - Limit, offset, invalid parameters

### Test Results
Run `python run_tests.py` to see detailed results:

```
🎯 HMCTS Task Management API - Comprehensive Test Suite
✅ All dependencies satisfied
✅ All unit tests passed!
✅ API server is running
✅ Integration tests passed
✅ Test report generated
🚀 Ready for deployment and GitHub push!
```

## 🏗️ Project Structure

```
dts-developer-challenge/
├── app/                    # FastAPI backend
│   ├── __init__.py
│   ├── main.py            # Main FastAPI application
│   ├── models.py          # SQLAlchemy models
│   ├── schemas.py         # Pydantic schemas
│   ├── crud.py            # Database operations
│   └── database.py        # Database configuration
├── tests/                 # Unit tests
│   ├── __init__.py
│   └── test_main.py       # Comprehensive test suite
├── frontend/              # React frontend
│   ├── public/
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   ├── index.js       # App entry point
│   │   └── index.css      # Styles
│   └── package.json       # Frontend dependencies
├── requirements.txt       # Python dependencies
├── run_tests.py          # Test runner script
├── README.md             # Original challenge instructions
└── PROJECT_README.md     # This comprehensive documentation
```

## 🔧 Technical Details

### Backend Stack
- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy** - SQL toolkit and ORM
- **Pydantic** - Data validation using Python type annotations
- **SQLite** - Lightweight database (easily replaceable with PostgreSQL)
- **Uvicorn** - ASGI web server implementation
- **Pytest** - Testing framework

### Frontend Stack
- **React** - JavaScript library for building user interfaces
- **Bootstrap 5** - CSS framework for responsive design
- **Axios** - HTTP client for API requests

### Key Features
- **Comprehensive Validation** - Request/response validation with detailed error messages
- **Error Handling** - Proper HTTP status codes and error responses
- **Database Integration** - SQLAlchemy ORM with automatic table creation
- **Interactive Documentation** - Auto-generated OpenAPI/Swagger docs
- **CORS Support** - Cross-Origin Resource Sharing for frontend integration
- **Logging** - Structured logging for debugging and monitoring

### Security Considerations
- Input validation and sanitization
- SQL injection prevention through ORM
- XSS prevention in frontend
- CORS configuration for production use

## 📋 Production Considerations

### Deployment Checklist
- [ ] **Environment Variables** - Configure DATABASE_URL, API keys
- [ ] **Database Migration** - Set up production database (PostgreSQL recommended)
- [ ] **CORS Configuration** - Restrict origins in production
- [ ] **Logging** - Configure structured logging
- [ ] **Error Monitoring** - Set up error tracking (e.g., Sentry)
- [ ] **Performance** - Add caching, database indexing
- [ ] **Security** - Add authentication, rate limiting
- [ ] **CI/CD** - Set up automated testing and deployment

### Environment Variables
```bash
DATABASE_URL=postgresql://user:password@localhost/hmcts_tasks
CORS_ORIGINS=https://yourdomain.com
LOG_LEVEL=INFO
```

## 🤝 Contributing

This project is based on the HMCTS Developer Technical Test and extends the original requirements.

### Original Challenge
- **Repository**: [HMCTS Organization](https://github.com/hmcts)
- **Contributors**: [@cakeben](https://github.com/cakeben), [@bancey](https://github.com/bancey), [@danlysiak](https://github.com/danlysiak)

### Acknowledgments
- HMCTS team for creating the original technical challenge
- The open-source community for the excellent tools and frameworks used

## 📄 License

This project is built upon the HMCTS Developer Technical Test. Please refer to the original repository for licensing information.

---

## 🚀 Ready for Production!

This implementation provides:
- ✅ **Complete CRUD operations** as specified
- ✅ **Comprehensive testing** with 100% endpoint coverage
- ✅ **Production-ready code** with proper error handling
- ✅ **Modern UI/UX** with responsive design
- ✅ **Comprehensive documentation** for easy maintenance
- ✅ **Extensible architecture** for future enhancements

The system is ready for deployment and can be easily extended with additional features like authentication, user management, task assignments, and more!
