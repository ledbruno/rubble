# Testing API with cURL Commands

Complete walkthrough to test the new API structure with Organizations, Users with multiple roles, and Incidents with visibility options.

---

## 1. Create an Organization (Public - No Authentication)

```bash
curl -X POST "http://localhost:8000/api/v1/organizations/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Corporation",
    "slug": "acme-corp"
  }' | python3 -m json.tool
```

**Expected Response (200):**
```json
{
  "name": "Acme Corporation",
  "slug": "acme-corp",
  "id": 1,
  "created_at": "2026-01-31T..."
}
```

**Note:** Default roles (REPORTER, ADMIN, PARTICIPANT) are automatically created for the organization.

---

## 2. List All Organizations (Public)

```bash
curl -X GET "http://localhost:8000/api/v1/organizations/" | python3 -m json.tool
```

---

## 3. Get Specific Organization

```bash
curl -X GET "http://localhost:8000/api/v1/organizations/1" | python3 -m json.tool
```

---

## 4. Register a User with Default REPORTER Role (Public)

```bash
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "reporter@acme.com",
    "password": "SecurePassword123",
    "full_name": "Jane Reporter",
    "organization_id": 1
  }' | python3 -m json.tool
```

**Note:** If `role_names` is not provided, defaults to `["REPORTER"]`.

**Expected Response:**
```json
{
  "email": "reporter@acme.com",
  "full_name": "Jane Reporter",
  "organization_id": 1,
  "id": 1,
  "created_at": "2026-01-31T..."
}
```

---

## 5. Register an Admin User with ADMIN Role

```bash
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@acme.com",
    "password": "AdminPassword123",
    "full_name": "John Admin",
    "organization_id": 1,
    "role_names": ["ADMIN"]
  }' | python3 -m json.tool
```

---

## 6. Register a User with Multiple Roles

```bash
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "multirole@acme.com",
    "password": "MultiRole123",
    "full_name": "Alice Multirole",
    "organization_id": 1,
    "role_names": ["ADMIN", "PARTICIPANT", "REPORTER"]
  }' | python3 -m json.tool
```

---

## 7. Login to Get JWT Token

```bash
curl -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "reporter@acme.com",
    "password": "SecurePassword123"
  }' | python3 -m json.tool
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**⚠️ Copy the `access_token` value (without quotes) for next steps**

---

## 8. Get Current User Info (Authenticated)

Replace `YOUR_TOKEN` with the token from step 7:

```bash
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_TOKEN" | python3 -m json.tool
```

---

## 9. Create Incident with ORGANIZATION Visibility

All authenticated users (ADMIN, REPORTER, PARTICIPANT) can create incidents.

```bash
curl -X POST "http://localhost:8000/api/v1/incidents/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Server Down in Production",
    "description": "Main application server is not responding",
    "severity": "critical",
    "visibility": "ORGANIZATION"
  }' | python3 -m json.tool
```

**Expected Response:**
```json
{
  "title": "Server Down in Production",
  "description": "Main application server is not responding",
  "severity": "critical",
  "id": 1,
  "status": "open",
  "visibility": "ORGANIZATION",
  "created_at": "2026-01-31T...",
  "updated_at": null,
  "reporter_id": 1,
  "organization_id": 1
}
```

---

## 10. Create Incident with ROLE-Based Visibility

First, you need to know the role IDs. Let's list users to see their organization:

```bash
curl -X GET "http://localhost:8000/api/v1/users/" | python3 -m json.tool
```

Then create an incident visible only to specific roles:

```bash
curl -X POST "http://localhost:8000/api/v1/incidents/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Security Breach Investigation",
    "description": "Suspicious activity detected in user database",
    "severity": "high",
    "visibility": "ROLE",
    "role_ids": [1, 2]
  }' | python3 -m json.tool
```

**Note:** Replace `[1, 2]` with actual role IDs from your organization.

---

## 11. List Incidents (Filtered by User's Organization)

```bash
curl -X GET "http://localhost:8000/api/v1/incidents/" \
  -H "Authorization: Bearer YOUR_TOKEN" | python3 -m json.tool
```

**Note:** You can only see incidents from your own organization.

---

## 12. Get Specific Incident

```bash
curl -X GET "http://localhost:8000/api/v1/incidents/1" \
  -H "Authorization: Bearer YOUR_TOKEN" | python3 -m json.tool
```

---

## 13. Update an Incident

Any authenticated user from the same organization can update incidents:

```bash
curl -X PUT "http://localhost:8000/api/v1/incidents/1" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "in-progress",
    "description": "Started investigation - found root cause"
  }' | python3 -m json.tool
```

Update incident visibility to role-based:

```bash
curl -X PUT "http://localhost:8000/api/v1/incidents/1" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "visibility": "ROLE",
    "role_ids": [1]
  }' | python3 -m json.tool
```

---

## 14. Test Cross-Organization Blocking (Security Feature)

### Step 1: Create a Second Organization

```bash
curl -X POST "http://localhost:8000/api/v1/organizations/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Globex Industries",
    "slug": "globex-ind"
  }' | python3 -m json.tool
```

**Note the `id` of this organization (should be 2).**

### Step 2: Register a User in Second Organization

```bash
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "globex@user.com",
    "password": "GlobexPassword123",
    "full_name": "Globex User",
    "organization_id": 2
  }' | python3 -m json.tool
```

### Step 3: Login as Globex User

```bash
curl -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "globex@user.com",
    "password": "GlobexPassword123"
  }' | python3 -m json.tool
```

**Copy the `access_token` as `GLOBEX_TOKEN`.**

### Step 4: Try to Access Acme's Incident (Should Return 404)

```bash
curl -X GET "http://localhost:8000/api/v1/incidents/1" \
  -H "Authorization: Bearer GLOBEX_TOKEN" | python3 -m json.tool
```

**Expected Response (404):**
```json
{
  "detail": "Incident not found"
}
```

**Security Note:** The application logs a "cross organization block" error message for security monitoring, even though the user sees a generic 404 error.

### Step 5: Try to Update Acme's Incident (Should Return 404)

```bash
curl -X PUT "http://localhost:8000/api/v1/incidents/1" \
  -H "Authorization: Bearer GLOBEX_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "resolved"
  }' | python3 -m json.tool
```

**Expected Response (404):**
```json
{
  "detail": "Incident not found"
}
```

---

## 15. Test Error Cases

### Try to Create Organization with Duplicate Slug

```bash
curl -X POST "http://localhost:8000/api/v1/organizations/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Another Name",
    "slug": "acme-corp"
  }' | python3 -m json.tool
```

**Expected Response (400):**
```json
{
  "detail": "Organization with this slug already exists"
}
```

### Try to Login with Wrong Password

```bash
curl -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "reporter@acme.com",
    "password": "WrongPassword123"
  }' | python3 -m json.tool
```

**Expected Response (401):**
```json
{
  "detail": "Incorrect email or password"
}
```

### Try to Create Incident Without Authentication

```bash
curl -X POST "http://localhost:8000/api/v1/incidents/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Incident",
    "description": "Test",
    "severity": "high"
  }' | python3 -m json.tool
```

**Expected Response (401):**
```json
{
  "detail": "Not authenticated"
}
```

### Try to Create Incident with ROLE Visibility Without role_ids

```bash
curl -X POST "http://localhost:8000/api/v1/incidents/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test",
    "description": "Test",
    "severity": "high",
    "visibility": "ROLE"
  }' | python3 -m json.tool
```

**Expected Response (422):**
```json
{
  "detail": [
    {
      "loc": ["body", "role_ids"],
      "msg": "role_ids must be provided when visibility is ROLE",
      "type": "value_error"
    }
  ]
}
```

---

## Quick Copy-Paste Workflow

```bash
# 1. Create organization
curl -X POST "http://localhost:8000/api/v1/organizations/" \
  -H "Content-Type: application/json" \
  -d '{"name":"Acme Corp","slug":"acme-corp"}'

# 2. Register a user (default REPORTER role)
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@acme.com","password":"SecurePassword123","full_name":"Test User","organization_id":1}'

# 3. Login and get token
TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@acme.com","password":"SecurePassword123"}' | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

echo "Token: $TOKEN"

# 4. Get user info
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

# 5. Create incident with ORGANIZATION visibility
curl -X POST "http://localhost:8000/api/v1/incidents/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Incident","description":"Testing incident","severity":"high","visibility":"ORGANIZATION"}' | python3 -m json.tool

# 6. List incidents (only from user's organization)
curl -X GET "http://localhost:8000/api/v1/incidents/" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

# 7. Update incident
curl -X PUT "http://localhost:8000/api/v1/incidents/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":"in-progress"}' | python3 -m json.tool
```

---

## Complete Multi-Organization Scenario

```bash
# Create Organization A
ORG_A=$(curl -s -X POST "http://localhost:8000/api/v1/organizations/" \
  -H "Content-Type: application/json" \
  -d '{"name":"Org A","slug":"org-a"}' | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")
echo "Organization A ID: $ORG_A"

# Create Organization B
ORG_B=$(curl -s -X POST "http://localhost:8000/api/v1/organizations/" \
  -H "Content-Type: application/json" \
  -d '{"name":"Org B","slug":"org-b"}' | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")
echo "Organization B ID: $ORG_B"

# Register user in Org A with ADMIN role
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@org-a.com\",\"password\":\"Admin123\",\"full_name\":\"Admin A\",\"organization_id\":$ORG_A,\"role_names\":[\"ADMIN\"]}"

# Login as Admin A
TOKEN_A=$(curl -s -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@org-a.com","password":"Admin123"}' | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# Create incident in Org A
INCIDENT_ID=$(curl -s -X POST "http://localhost:8000/api/v1/incidents/" \
  -H "Authorization: Bearer $TOKEN_A" \
  -H "Content-Type: application/json" \
  -d '{"title":"Secret Incident","description":"This should only be visible to Org A","severity":"critical","visibility":"ORGANIZATION"}' | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")
echo "Incident ID: $INCIDENT_ID"

# Register user in Org B
curl -X POST "http://localhost:8000/api/v1/users/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@org-b.com\",\"password\":\"User123\",\"full_name\":\"User B\",\"organization_id\":$ORG_B}"

# Login as User B
TOKEN_B=$(curl -s -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@org-b.com","password":"User123"}' | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# Try to access Org A's incident (should get 404 - cross-org block)
echo "Testing cross-organization access:"
curl -X GET "http://localhost:8000/api/v1/incidents/$INCIDENT_ID" \
  -H "Authorization: Bearer $TOKEN_B" | python3 -m json.tool
```

---

## API Endpoints Summary

### Organizations (Public - No Authentication)
- `POST /api/v1/organizations/` - Create organization
- `GET /api/v1/organizations/` - List all organizations
- `GET /api/v1/organizations/{id}` - Get specific organization

### Users (Public Registration, Authenticated Actions)
- `POST /api/v1/users/register` - Register new user (default: REPORTER role)
- `POST /api/v1/users/login` - Login and get JWT token
- `GET /api/v1/users/` - List all users
- `GET /api/v1/users/me` - Get current user info (requires auth)
- `GET /api/v1/users/{id}` - Get specific user

### Incidents (All Operations Require Authentication)
- `POST /api/v1/incidents/` - Create incident (any authenticated user)
- `GET /api/v1/incidents/` - List incidents from user's organization only
- `GET /api/v1/incidents/{id}` - Get incident (cross-org returns 404)
- `PUT /api/v1/incidents/{id}` - Update incident (cross-org returns 404)

---

## Using Swagger UI

Open your browser and navigate to:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

You can test all endpoints directly in the UI with the "Authorize" button using your JWT token.
