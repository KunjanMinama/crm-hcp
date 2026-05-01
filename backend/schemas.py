from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date, time, datetime


# ─────────────────────────────────────────
# User Schemas
# ─────────────────────────────────────────
class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: Optional[str] = "field_rep"
    territory: Optional[str] = None

class UserCreate(UserBase):
    pass

class UserOut(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# HCP Schemas
# ─────────────────────────────────────────
class HCPBase(BaseModel):
    full_name: str
    specialty: Optional[str] = None
    institution: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    npi_number: Optional[str] = None
    tier: Optional[str] = "standard"

class HCPCreate(HCPBase):
    pass

class HCPOut(HCPBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# Attendee Schemas
# ─────────────────────────────────────────
class AttendeeBase(BaseModel):
    attendee_name: str

class AttendeeOut(AttendeeBase):
    id: int

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# Material Schemas
# ─────────────────────────────────────────
class MaterialBase(BaseModel):
    name: str
    type: Optional[str] = None

class MaterialCreate(MaterialBase):
    pass

class MaterialOut(MaterialBase):
    id: int

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# Interaction Material Schemas
# ─────────────────────────────────────────
class InteractionMaterialIn(BaseModel):
    material_id: int
    quantity: Optional[int] = 1

class InteractionMaterialOut(BaseModel):
    id: int
    material: MaterialOut
    quantity: int

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# Interaction Schemas
# ─────────────────────────────────────────
class InteractionCreate(BaseModel):
    user_id: int
    hcp_id: int
    interaction_type_id: Optional[int] = None
    interaction_date: date
    interaction_time: Optional[time] = None
    topics_discussed: Optional[str] = None
    follow_up_required: Optional[bool] = False
    follow_up_notes: Optional[str] = None
    logged_via: Optional[str] = "form"
    raw_chat_input: Optional[str] = None
    attendees: Optional[List[str]] = []
    materials: Optional[List[InteractionMaterialIn]] = []

class InteractionUpdate(BaseModel):
    interaction_type_id: Optional[int] = None
    interaction_date: Optional[date] = None
    interaction_time: Optional[time] = None
    topics_discussed: Optional[str] = None
    follow_up_required: Optional[bool] = None
    follow_up_notes: Optional[str] = None
    attendees: Optional[List[str]] = []
    materials: Optional[List[InteractionMaterialIn]] = []

class InteractionOut(BaseModel):
    id: int
    user_id: int
    hcp_id: int
    interaction_type_id: Optional[int]
    interaction_date: date
    interaction_time: Optional[time]
    topics_discussed: Optional[str]
    ai_summary: Optional[str]
    sentiment: Optional[str]
    follow_up_required: bool
    follow_up_notes: Optional[str]
    logged_via: str
    raw_chat_input: Optional[str]
    created_at: datetime
    updated_at: datetime
    attendees: List[AttendeeOut] = []
    materials: List[InteractionMaterialOut] = []

    class Config:
        from_attributes = True


# ─────────────────────────────────────────
# Chat Schemas
# ─────────────────────────────────────────
class ChatMessageIn(BaseModel):
    user_id: int
    message: str
    interaction_id: Optional[int] = None

class ChatMessageOut(BaseModel):
    role: str
    message: str
    created_at: datetime

    class Config:
        from_attributes = True
 
class ChatResponse(BaseModel):
    reply: str
    interaction_id: Optional[int] = None
    extracted_data: Optional[dict] = None