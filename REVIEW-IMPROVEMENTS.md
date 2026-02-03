Code Review: Issues & Improvements Found
I've analyzed your FastAPI project and identified several important issues and best practices that should be addressed:

🔴 Critical Issues
Hardcoded Secret Key & Reporter ID

config.py:7: Default secret key should never be in code
incidents.py:20: reporter_id=1 is hardcoded; should come from authenticated user
No Authentication/Authorization

API endpoints have no security protection (POST/PUT operations are unprotected)
No current user context extraction
Anyone can create incidents, users, or teams
Deprecated SQLAlchemy Pattern

database.py:10: Using declarative_base() is deprecated; should use DeclarativeBase
user.py:5: Modern SQLAlchemy uses type hints
Timezone Issues

security.py:17-19: Using datetime.utcnow() is deprecated (use datetime.now(timezone.utc))
🟡 High Priority Issues
Name Collision

users.py:7: Importing both from app.schemas.user import User and using User model creates ambiguity
Missing Validation

No enum validation for severity (should be: "critical", "high", "medium", "low")
No enum validation for status (should be: "open", "in-progress", "resolved", "closed")
No enum validation for role (should be: "analyst", "manager", "admin")
SQLite in Production

SQLite is fine for dev but production should use PostgreSQL/MySQL
No database migrations setup (Alembic installed but not configured)
Missing Error Handling

No logging throughout the application
No global exception handlers
HTTP 500 errors won't have meaningful messages
Incomplete Relationships

Incident model has relationships but no cascading delete behavior
User soft delete not considered
No index on status or severity for queries
🟠 Medium Priority Issues
Inconsistent Response Models

user.py:14: Config should use ConfigDict (new Pydantic v2 style)
Similar issues in incident.py:26 and team.py:14
Missing Pagination Best Practices

Pagination exists but no total_count or cursor-based pagination
No sorting parameters
Missing API Documentation

No docstrings on endpoints
No response descriptions in route decorators
Missing status codes documentation
Test Coverage

conftest.py looks good, but needs actual tests
No test for duplicate email registration
No test for authentication failures