from fastapi import FastAPI

from src.api.routes.shortener import router

app = FastAPI(title="URL Shortener", version="0.1.0")
app.include_router(router)
