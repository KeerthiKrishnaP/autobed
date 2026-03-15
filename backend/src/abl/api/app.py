from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from abl.app_controller import AppController
from abl.api.routes import router, set_controller
from abl.config import Config


@asynccontextmanager
async def lifespan(app: FastAPI):
    ctrl = AppController(Config())
    set_controller(ctrl)
    yield
    ctrl.disconnect_all()


app = FastAPI(title="Auto Bed Leveler", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
