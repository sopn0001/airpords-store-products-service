from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from db import get_db
from models import ProductOut, ProductCreate
from storage import upload_product_image
import os
from datetime import datetime, timedelta
from azure.storage.blob import generate_blob_sas, BlobSasPermissions

router = APIRouter(prefix="/products", tags=["products"])

@router.get("", response_model=list[ProductOut])
def list_products(category_id: int | None = None, db: Session = Depends(get_db)):
    if category_id is None:
        q = text("""SELECT product_id, category_id, name, description, price, image_url
                    FROM Products ORDER BY product_id DESC""")
        rows = db.execute(q).mappings().all()
    else:
        q = text("""SELECT product_id, category_id, name, description, price, image_url
                    FROM Products WHERE category_id = :cid ORDER BY product_id DESC""")
        rows = db.execute(q, {"cid": category_id}).mappings().all()
    return list(rows)

@router.post("", response_model=ProductOut)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    # Basic existence check for category
    cat = db.execute(text("SELECT 1 FROM Categories WHERE category_id = :cid"), {"cid": payload.category_id}).first()
    if not cat:
        raise HTTPException(status_code=400, detail="Invalid category_id")

    insert_q = text("""
        INSERT INTO Products(category_id, name, description, price, image_url)
        OUTPUT INSERTED.product_id, INSERTED.category_id, INSERTED.name, INSERTED.description, INSERTED.price, INSERTED.image_url
        VALUES (:category_id, :name, :description, :price, NULL)
    """)

    row = db.execute(insert_q, payload.model_dump()).mappings().first()
    db.commit()
    return dict(row)

@router.post("/{product_id}/image", response_model=ProductOut)
async def upload_image(product_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    # Validate product exists
    prod = db.execute(text("SELECT 1 FROM Products WHERE product_id = :pid"), {"pid": product_id}).first()
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found")

    # Accept only basic image types for POC
    if file.content_type not in ("image/jpeg", "image/png", "image/webp"):
        raise HTTPException(status_code=400, detail="Unsupported image type")

    data = await file.read()
    image_url = upload_product_image(product_id, file.filename or "image", data, file.content_type)

    update_q = text("""
        UPDATE Products SET image_url = :url WHERE product_id = :pid;

        SELECT product_id, category_id, name, description, price, image_url
        FROM Products WHERE product_id = :pid;
    """)
    row = db.execute(update_q, {"url": image_url, "pid": product_id}).mappings().first()
    db.commit()
    return dict(row)