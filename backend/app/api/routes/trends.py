from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DBSession

from app.db.database import get_db
from app.services.trend_analysis import get_trend_series

router = APIRouter(prefix="/api/users", tags=["trends"])


@router.get("/{user_id}/trends")
def get_trends(user_id: int, db: DBSession = Depends(get_db)):
    return {"trends": get_trend_series(db, user_id)}
