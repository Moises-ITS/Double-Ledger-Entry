import random
from fastapi import FastAPI
from app.routers.accounts import account_router
from app.routers.transfers import transfer_router

app = FastAPI()
app.include_router(account_router, prefix="/api")
app.include_router(transfer_router, prefix="/api")

#model_config = {"extra": "forbid"}
#NOTE: JSON Only accepts strings as keys in a dictionary

@app.get("/")
def root():
    return {"message": "Hello World"}

@app.get("/health")
def health():
    return {"status": "ok"}