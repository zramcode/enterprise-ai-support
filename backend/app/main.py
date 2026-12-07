from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database.dependencies import get_db
from app.api.v1.router import api_router


app = FastAPI(
    title="Enterprise AI Support Copilot",
    description ="Local AI-powered Enterprise Support System",
    version ="0.1.0"
    )

app.include_router(api_router , prefix = "/api/v1")



@app.get('/health')
async def healthcheck():
    return{
        "status" : "Healthy",
        "service" : "Enterprise AI Support Copilot"
       }

@app.get("/db-health")
def database_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "status": "connected",
        "database": "PostgreSQL",
    }
