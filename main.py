from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Path, status

from .cache import close_redis, get_cached, init_redis, set_cached
from .schemas import UserProfile, UserResponse


# Mock database store for demonstration
MOCK_USERS_DB = {
    1: {
        "id": 1,
        "username": "alex_doe",
        "email": "alex.doe@example.com",
        "is_active": True,
        "profile": {
            "bio": "Full-stack engineer & distributed systems enthusiast.",
            "avatar_url": "https://avatars.example.com/alex.png",
        },
        "created_at": "2024-01-15T09:30:00Z",
    },
    2: {
        "id": 2,
        "username": "sarah_connor",
        "email": "sarah.connor@example.com",
        "is_active": True,
        "profile": {
            "bio": "Security and AI infrastructure engineer.",
            "avatar_url": None,
        },
        "created_at": "2024-03-22T14:15:00Z",
    },
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Redis connection on startup
    await init_redis()
    yield
    # Close Redis connection on shutdown
    await close_redis()


app = FastAPI(
    title="FastAPI Microservice",
    description="Demonstration service with Redis caching and strict Pydantic schemas",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get(
    "/user/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get user by ID",
    description="Fetches user details with Redis cache-aside pattern and strict Pydantic validation.",
)
async def get_user(
    user_id: int = Path(..., ge=1, description="ID of the user to fetch"),
) -> UserResponse:
    cache_key = f"user:{user_id}"

    # 1. Attempt Cache Hit from Redis
    cached_user = await get_cached(cache_key)
    if cached_user:
        # Validate through strict Pydantic schema before returning
        return UserResponse.model_validate(cached_user)

    # 2. Cache Miss: Query Database / Source of Truth
    user_data = MOCK_USERS_DB.get(user_id)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} was not found",
        )

    # 3. Validate data strictly with Pydantic
    user_response = UserResponse.model_validate(user_data)

    # 4. Populate Redis Cache asynchronously (Cache-Aside)
    await set_cached(cache_key, user_response.model_dump(mode="json"), ttl=300)

    return user_response
