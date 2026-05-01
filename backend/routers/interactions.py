from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.database import get_db
from backend import models, schemas

router = APIRouter()


# ─────────────────────────────────────────
# GET all interactions
# ─────────────────────────────────────────
@router.get("/", response_model=List[schemas.InteractionOut])
def get_interactions(db: Session = Depends(get_db)):
    return db.query(models.Interaction).all()


# ─────────────────────────────────────────
# GET single interaction
# ─────────────────────────────────────────
@router.get("/{interaction_id}", response_model=schemas.InteractionOut)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(models.Interaction).filter(
        models.Interaction.id == interaction_id
    ).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


# ─────────────────────────────────────────
# GET interactions by HCP
# ─────────────────────────────────────────
@router.get("/hcp/{hcp_id}", response_model=List[schemas.InteractionOut])
def get_interactions_by_hcp(hcp_id: int, db: Session = Depends(get_db)):
    return db.query(models.Interaction).filter(
        models.Interaction.hcp_id == hcp_id
    ).all()


# ─────────────────────────────────────────
# POST create interaction
# ─────────────────────────────────────────
@router.post("/", response_model=schemas.InteractionOut)
def create_interaction(payload: schemas.InteractionCreate, db: Session = Depends(get_db)):
    # Create core interaction
    interaction = models.Interaction(
        user_id=payload.user_id,
        hcp_id=payload.hcp_id,
        interaction_type_id=payload.interaction_type_id,
        interaction_date=payload.interaction_date,
        interaction_time=payload.interaction_time,
        topics_discussed=payload.topics_discussed,
        follow_up_required=payload.follow_up_required,
        follow_up_notes=payload.follow_up_notes,
        logged_via=payload.logged_via,
        raw_chat_input=payload.raw_chat_input,
    )
    db.add(interaction)
    db.flush()  # get interaction.id before commit

    # Add attendees
    for name in payload.attendees:
        attendee = models.InteractionAttendee(
            interaction_id=interaction.id,
            attendee_name=name
        )
        db.add(attendee)

    # Add materials
    for mat in payload.materials:
        im = models.InteractionMaterial(
            interaction_id=interaction.id,
            material_id=mat.material_id,
            quantity=mat.quantity
        )
        db.add(im)

    db.commit()
    db.refresh(interaction)
    return interaction


# ─────────────────────────────────────────
# PUT update interaction
# ─────────────────────────────────────────
@router.put("/{interaction_id}", response_model=schemas.InteractionOut)
def update_interaction(
    interaction_id: int,
    payload: schemas.InteractionUpdate,
    db: Session = Depends(get_db)
):
    interaction = db.query(models.Interaction).filter(
        models.Interaction.id == interaction_id
    ).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    # Update core fields
    if payload.interaction_type_id is not None:
        interaction.interaction_type_id = payload.interaction_type_id
    if payload.interaction_date is not None:
        interaction.interaction_date = payload.interaction_date
    if payload.interaction_time is not None:
        interaction.interaction_time = payload.interaction_time
    if payload.topics_discussed is not None:
        interaction.topics_discussed = payload.topics_discussed
    if payload.follow_up_required is not None:
        interaction.follow_up_required = payload.follow_up_required
    if payload.follow_up_notes is not None:
        interaction.follow_up_notes = payload.follow_up_notes

    # Replace attendees
    if payload.attendees is not None:
        db.query(models.InteractionAttendee).filter(
            models.InteractionAttendee.interaction_id == interaction_id
        ).delete()
        for name in payload.attendees:
            db.add(models.InteractionAttendee(
                interaction_id=interaction_id,
                attendee_name=name
            ))

    # Replace materials
    if payload.materials is not None:
        db.query(models.InteractionMaterial).filter(
            models.InteractionMaterial.interaction_id == interaction_id
        ).delete()
        for mat in payload.materials:
            db.add(models.InteractionMaterial(
                interaction_id=interaction_id,
                material_id=mat.material_id,
                quantity=mat.quantity
            ))

    db.commit()
    db.refresh(interaction)
    return interaction


# ─────────────────────────────────────────
# PATCH update AI summary & sentiment
# ─────────────────────────────────────────
@router.patch("/{interaction_id}/ai-summary")
def update_ai_summary(
    interaction_id: int,
    ai_summary: str,
    sentiment: str,
    db: Session = Depends(get_db)
):
    interaction = db.query(models.Interaction).filter(
        models.Interaction.id == interaction_id
    ).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    interaction.ai_summary = ai_summary
    interaction.sentiment = sentiment
    db.commit()
    db.refresh(interaction)
    return {"message": "AI summary updated", "id": interaction_id}


# ─────────────────────────────────────────
# DELETE interaction
# ─────────────────────────────────────────
@router.delete("/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(models.Interaction).filter(
        models.Interaction.id == interaction_id
    ).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()
    return {"message": "Interaction deleted successfully"}

@router.get("/materials/")
def get_materials(db: Session = Depends(get_db)):
    return db.query(models.Material).all()