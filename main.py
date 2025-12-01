from fastapi import FastAPI
from app.db.connect import init_db
from contextlib import asynccontextmanager
from app.routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()

    yield

app = FastAPI(lifespan=lifespan)

app.include_router(router)
