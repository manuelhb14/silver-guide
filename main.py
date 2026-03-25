from dotenv import load_dotenv
from fastapi import FastAPI

from database.database import Base, engine
import database.models  # noqa: F401 — register ORM tables on Base.metadata
from routers import creators, outreach

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Reacher AI Outreach Agent")

app.include_router(creators.router, prefix="/creators", tags=["creators"])
app.include_router(outreach.router, prefix="/outreach", tags=["outreach"])


@app.get("/")
async def root():
    return {"status": "alive", "message": "Ready to build the Reacher Agent"}
