from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import engine
from .models import Base
from .routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(title="TeamUp", lifespan=lifespan)
app.include_router(router)

