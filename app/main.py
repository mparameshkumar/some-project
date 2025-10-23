from fastapi import FastAPI
from .database import Base, engine
from .routers import auth, products

app = FastAPI(title="Products API", version="1.0.0")

# Create tables on startup (simple approach)
Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(products.router)

@app.get("/health")
def health():
    return {"status": "ok"}
