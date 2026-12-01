from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from routes import base, data
from helpers.config import Settings, get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Startup
    settings: Settings = get_settings()

    app.state.mongo_conn = AsyncMongoClient(
        settings.MONGO_URL
    )

    app.state.db_client = app.state.mongo_conn[
        settings.MONGO_DATABASE
    ]

    # Verify MongoDB connection
    await app.state.mongo_conn.admin.command("ping")

    print("MongoDB Connected Successfully")

    yield

    # Shutdown
    await app.state.mongo_conn.close()

    print("MongoDB Connection Closed")


app = FastAPI(
    lifespan=lifespan
)


app.include_router(base.router)
app.include_router(data.data_router)