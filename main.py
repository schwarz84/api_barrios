from fastapi import FastAPI
from api.routes import router

app = FastAPI(title="API Barrios - Salta", version="0.1.0")
app.include_router(router)
