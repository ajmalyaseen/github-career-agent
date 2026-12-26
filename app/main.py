from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(title="GitHub Career Agent")
app.include_router(router)
