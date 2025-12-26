from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers import api, ui
from app.db import create_db_and_tables
from app.settings import get_settings

settings = get_settings()

app = FastAPI(title=settings.APP_NAME)

# Mount Static
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Includes
app.include_router(ui.router)
app.include_router(api.router)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
