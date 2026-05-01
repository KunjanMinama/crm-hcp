from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.database import get_db
from backend import models, schemas

router = APIRouter()


# ─────────────────────────────────────────
# GET all HCPs
# ─────────────────────────────────────────
@router.get("/", response_model=List[schemas.HCPOut])
def get_hcps(db: Session = Depends(get_db)):
    return db.query(models.HCP).all()


# ─────────────────────────────────────────
# GET single HCP
# ─────────────────────────────────────────
@router.get("/{hcp_id}", response_model=schemas.HCPOut)
def get_hcp(hcp_id: int, db: Session = Depends(get_db)):
    hcp = db.query(models.HCP).filter(models.HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


# ─────────────────────────────────────────
# GET search HCPs by name
# ─────────────────────────────────────────
@router.get("/search/{name}", response_model=List[schemas.HCPOut])
def search_hcps(name: str, db: Session = Depends(get_db)):
    return db.query(models.HCP).filter(
        models.HCP.full_name.ilike(f"%{name}%")
    ).all()


# ─────────────────────────────────────────
# POST create HCP
# ─────────────────────────────────────────
@router.post("/", response_model=schemas.HCPOut)
def create_hcp(payload: schemas.HCPCreate, db: Session = Depends(get_db)):
    hcp = models.HCP(**payload.model_dump())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


# ─────────────────────────────────────────
# PUT update HCP
# ─────────────────────────────────────────
@router.put("/{hcp_id}", response_model=schemas.HCPOut)
def update_hcp(hcp_id: int, payload: schemas.HCPCreate, db: Session = Depends(get_db)):
    hcp = db.query(models.HCP).filter(models.HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    for key, value in payload.model_dump().items():
        setattr(hcp, key, value)
    db.commit()
    db.refresh(hcp)
    return hcp


# ─────────────────────────────────────────
# DELETE HCP
# ─────────────────────────────────────────
@router.delete("/{hcp_id}")
def delete_hcp(hcp_id: int, db: Session = Depends(get_db)):
    hcp = db.query(models.HCP).filter(models.HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    db.delete(hcp)
    db.commit()
    return {"message": "HCP deleted successfully"}