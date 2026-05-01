from sqlalchemy import Column, Integer, String, Text, Boolean, Date, Time, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    role = Column(String(50), default="field_rep")
    territory = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.now())

    interactions = relationship("Interaction", back_populates="user")


class HCP(Base):
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    specialty = Column(String(100))
    institution = Column(String(150))
    city = Column(String(100))
    state = Column(String(50))
    email = Column(String(150))
    phone = Column(String(20))
    npi_number = Column(String(20), unique=True)
    tier = Column(String(20), default="standard")
    created_at = Column(TIMESTAMP, server_default=func.now())

    interactions = relationship("Interaction", back_populates="hcp")


class InteractionType(Base):
    __tablename__ = "interaction_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)


class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    type = Column(String(50))


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    interaction_type_id = Column(Integer, ForeignKey("interaction_types.id"))
    interaction_date = Column(Date, nullable=False)
    interaction_time = Column(Time)
    topics_discussed = Column(Text)
    ai_summary = Column(Text)
    sentiment = Column(String(20))
    follow_up_required = Column(Boolean, default=False)
    follow_up_notes = Column(Text)
    logged_via = Column(String(20), default="form")
    raw_chat_input = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="interactions")
    hcp = relationship("HCP", back_populates="interactions")
    interaction_type = relationship("InteractionType")
    attendees = relationship("InteractionAttendee", back_populates="interaction", cascade="all, delete")
    materials = relationship("InteractionMaterial", back_populates="interaction", cascade="all, delete")


class InteractionAttendee(Base):
    __tablename__ = "interaction_attendees"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id", ondelete="CASCADE"))
    attendee_name = Column(String(150), nullable=False)

    interaction = relationship("Interaction", back_populates="attendees")


class InteractionMaterial(Base):
    __tablename__ = "interaction_materials"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id", ondelete="CASCADE"))
    material_id = Column(Integer, ForeignKey("materials.id"))
    quantity = Column(Integer, default=1)

    interaction = relationship("Interaction", back_populates="materials")
    material = relationship("Material")


class ChatLog(Base):
    __tablename__ = "chat_logs"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    role = Column(String(20), nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())