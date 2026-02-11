from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from authlib.integrations.starlette_client import OAuth
from authlib.common.security import generate_token
from app.config import settings
from app.database import get_async_db, User
from app.utils.jwt_handler import create_access_token, verify_token
from datetime import timedelta

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Security scheme for Swagger UI
security = HTTPBearer()

# Initialize OAuth
oauth = OAuth()
oauth.register(
    name='google',
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)


# Dependency to get current user from JWT token
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_async_db)
) -> User:
    """
    Dependency to extract and verify JWT token, returning the current user
    """
    token = credentials.credentials
    
    # Verify token
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from database
    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

# Initialize OAuth
oauth = OAuth()
oauth.register(
    name='google',
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)


@router.get("/login/google")
async def login_google(request: Request):
    """
    Step 1: Initiates the Google OAuth flow
    
    Returns the authorization URL for Google sign-in.
    
    Instructions:
    1. Call this endpoint to get the authorization_url
    2. Copy the authorization_url and open it in your browser
    3. Complete the Google sign-in and grant permissions
    4. You'll be redirected to /auth/google/callback which returns your JWT token
    5. Copy the access_token from the response
    6. Use the token in Swagger UI by clicking "Authorize" button
    """
    redirect_uri = settings.GOOGLE_REDIRECT_URI
    
    # Let authlib handle state generation and session management
    auth_url = await oauth.google.authorize_redirect(request, redirect_uri)
    
    # Extract the location header which contains the Google authorization URL
    return {
        "authorization_url": auth_url.headers.get('location'),
        "instructions": "Open the authorization_url in your browser to sign in with Google"
    }


@router.get("/google/callback")
async def auth_google_callback(request: Request, db: AsyncSession = Depends(get_async_db)):
    """
    Step 2: Handles the callback from Google after user authorization
    
    This endpoint is called by Google after successful authentication.
    It creates/updates the user in the database and returns a JWT token.
    
    Use the access_token in Swagger UI:
    1. Click the "Authorize" button (lock icon) at the top right
    2. Enter the access_token (just the token, not "Bearer")
    3. Click "Authorize"
    4. Now you can call protected endpoints like /auth/me
    """
    # Get authorization code from query params
    code = request.query_params.get('code')
    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code")
    
    # Exchange code for token manually (bypass authlib state check)
    import httpx
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            'https://oauth2.googleapis.com/token',
            data={
                'code': code,
                'client_id': settings.GOOGLE_CLIENT_ID,
                'client_secret': settings.GOOGLE_CLIENT_SECRET,
                'redirect_uri': settings.GOOGLE_REDIRECT_URI,
                'grant_type': 'authorization_code'
            },
            headers={'Content-Type': 'application/x-www-form-urlencoded'}
        )
        
        if token_response.status_code != 200:
            error_detail = token_response.json() if token_response.content else {}
            raise HTTPException(
                status_code=400, 
                detail=f"Failed to exchange code for token: {error_detail}"
            )
        
        token_data = token_response.json()
        access_token_google = token_data.get('access_token')
        
        # Get user info from Google
        userinfo_response = await client.get(
            'https://www.googleapis.com/oauth2/v2/userinfo',
            headers={'Authorization': f'Bearer {access_token_google}'}
        )
        
        if userinfo_response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to get user info")
        
        user_info = userinfo_response.json()
        
        # Extract user data
        google_id = user_info.get('id')
        email = user_info.get('email')
        name = user_info.get('name')
        picture = user_info.get('picture')
        
        if not google_id or not email:
            raise HTTPException(status_code=400, detail="Missing required user information")
        
        # Check if user exists
        result = await db.execute(select(User).where(User.google_id == google_id))
        user = result.scalar_one_or_none()
        
        if user:
            # Update existing user
            user.email = email
            user.name = name
            user.picture = picture
        else:
            # Create new user
            user = User(
                google_id=google_id,
                email=email,
                name=name,
                picture=picture
            )
            db.add(user)
        
        await db.commit()
        await db.refresh(user)
        
        # Create JWT token
        jwt_token = create_access_token(
            data={
                "sub": str(user.id),
                "email": user.email,
                "name": user.name
            },
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        # Return token with instructions
        return {
            "access_token": jwt_token,
            "token_type": "bearer",
            }


@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user information
    Requires Bearer token in Authorization header
    
    To use in Swagger UI:
    1. Call /auth/login/google to get the authorization URL
    2. Open the URL in your browser and complete Google  
    3. Copy the access_token from the callback response
    4. Click the "Authorize" button in Swagger UI (top right)
    5. Paste the token in the format: Bearer <your_token>
    6. Now you can call this endpoint
    """
    return {
        "id": current_user.id,
        "email": current_user.email,
        "name": current_user.name,
        "picture": current_user.picture,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at
    }


@router.get("/protected/example")
async def protected_endpoint_example(current_user: User = Depends(get_current_user)):
    """
    Example of a protected endpoint
    
    This demonstrates how easy it is to protect any endpoint.
    Just add: current_user: User = Depends(get_current_user)
    
    The lock icon 🔒 in Swagger UI indicates authentication is required.
    """
    return {
        "message": f"Hello {current_user.name}! You are authenticated.",
        "your_email": current_user.email,
        "user_id": current_user.id
    }
