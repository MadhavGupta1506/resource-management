# Google Login Flow - Step by Step Guide

## How to use Google Login with Swagger UI

### Step 1: Start the server
```bash
uvicorn app.main:app --reload --host 0.0.0.0
```

### Step 2: Open Swagger UI
Navigate to: `http://localhost:8000/docs`

### Step 3: Get the Google Authorization URL

1. In Swagger UI, find the **GET /auth/login/google** endpoint
2. Click "Try it out"
3. Click "Execute"
4. Copy the `authorization_url` from the response

### Step 4: Sign in with Google

1. Paste the `authorization_url` into your browser
2. Complete the Google sign-in process
3. Grant the requested permissions
4. You'll be redirected to `/auth/google/callback`
5. **Copy the `access_token` from the JSON response**

### Step 5: Authorize in Swagger UI

1. Click the **"Authorize"** button (🔓 lock icon) at the top right of Swagger UI
2. In the popup, paste your `access_token` (just the token, NO "Bearer" prefix)
3. Click "Authorize"
4. Click "Close"

### Step 6: Test Protected Endpoints

1. Find the **GET /auth/me** endpoint
2. Click "Try it out"
3. Click "Execute"
4. You should see your user information!

The lock icon next to endpoints (🔒) indicates they require authentication.

## Example Flow

```json
// 1. Call /auth/login/google
{
  "authorization_url": "https://accounts.google.com/o/oauth2/v2/auth?...",
  "instructions": "Open the authorization_url in your browser to sign in with Google"
}

// 2. After Google sign-in, /auth/google/callback returns:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe",
    "picture": "https://..."
  },
  "instructions": "Copy the access_token above and use it in Swagger UI..."
}

// 3. Use the access_token in Swagger UI's Authorize button

// 4. Call /auth/me to verify:
{
  "id": 1,
  "email": "user@example.com",
  "name": "John Doe",
  "picture": "https://...",
  "is_active": true,
  "created_at": "2026-02-11T..."
}
```

## Protecting Your Own Endpoints

To protect any endpoint with JWT authentication:

```python
from app.routes.oauth import get_current_user
from app.database import User

@router.get("/my-protected-endpoint")
async def my_endpoint(current_user: User = Depends(get_current_user)):
    # current_user is automatically extracted from the JWT token
    return {"message": f"Hello {current_user.name}!"}
```

The `get_current_user` dependency:
- Validates the JWT token
- Extracts the user ID
- Fetches the user from the database
- Returns the User object
- Automatically shows 🔒 in Swagger UI
