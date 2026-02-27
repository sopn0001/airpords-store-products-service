from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db import get_db
from models import CategoryOut
from sqlalchemy import text

router = APIRouter(prefix="/categories", tags=["categories"])

@router.get("", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT category_id, name FROM Categories ORDER BY name")).mappings().all()
    return list(rows)