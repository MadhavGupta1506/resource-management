# Employee Management System - Google OAuth

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google+ API
4. Go to **Credentials** → **Create Credentials** → **OAuth 2.0 Client ID**
5. Configure the OAuth consent screen
6. For Application type, select **Web application**
7. Add authorized redirect URIs:
   - `http://localhost:8000/auth/callback/google` (for development)
   - Add your production URL when deploying
8. Copy the **Client ID** and **Client Secret**

### 3. Environment Variables

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Update the `.env` file with your actual values:
   - `POSTGRES_URL`: Your PostgreSQL connection string
   - `GOOGLE_CLIENT_ID`: From Google Cloud Console
   - `GOOGLE_CLIENT_SECRET`: From Google Cloud Console
   - `GOOGLE_REDIRECT_URI`: Must match the one in Google Console
   - `SECRET_KEY`: Generate a secure random string

To generate a secure SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 4. Run the Application

```bash
uvicorn app.main:app --reload
```

The application will be available at `http://localhost:8000`

## API Endpoints

### Authentication

- **GET** `/auth/login/google` - Initiates Google OAuth flow
- **GET** `/auth/callback/google` - Handles Google OAuth callback
- **GET** `/auth/me` - Get current authenticated user (requires Bearer token)

### Testing the Flow

1. Open your browser and navigate to:
   ```
   http://localhost:8000/auth/login/google
   ```

2. You'll be redirected to Google's login page

3. After successful authentication, you'll receive a JSON response with:
   - `access_token`: JWT token for authenticated requests
   - `token_type`: "bearer"
   - `user`: User information (id, email, name, picture)

4. Use the access token in subsequent requests:
   ```bash
   curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" http://localhost:8000/auth/me
   ```

## Database

The application uses PostgreSQL with async SQLAlchemy. The User model includes:
- `id`: Primary key
- `email`: User's email from Google
- `name`: User's display name
- `picture`: Profile picture URL
- `google_id`: Unique Google identifier
- `is_active`: Account status
- `created_at`: Account creation timestamp
- `updated_at`: Last update timestamp

## Development

API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
