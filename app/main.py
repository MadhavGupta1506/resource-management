from fastapi import Depends, FastAPI, HTTPException
from fastapi.concurrency import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from starlette.middleware.sessions import SessionMiddleware
from app.config import settings
from app.database import get_async_db, async_engine, Base
from app.routes.oauth import router as oauth_router



@asynccontextmanager
async def lifespan(app: FastAPI):
    # Tables are now managed by Alembic migrations
    # Run: alembic upgrade head
    yield

    
app = FastAPI(lifespan=lifespan)

# CORS middleware - allows frontend to make requests from different origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins like ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY  
)


app.include_router(oauth_router)
@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/db-test")
async def test_db(db: AsyncSession = Depends(get_async_db)):
    result = await db.execute(text("SELECT 1"))
    return {"db_response": result.scalar()}