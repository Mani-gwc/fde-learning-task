
import os

from fastapi import FastAPI


app = FastAPI()


@app.get("/")
def home():
    return {
        "message": "FDE Linux Server Setup",
        "environment": os.getenv("APP_ENV", "development")
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": os.getenv("APP_NAME", "fde-demo"),
        "environment": os.getenv("APP_ENV", "development")
    }
