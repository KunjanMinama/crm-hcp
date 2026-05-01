from langchain_core.tools import tool
from sqlalchemy.orm import Session
from groq import Groq
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime
import os
import json

from pathlib import Path

env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(env_path)
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise RuntimeError("GROQ_API_KEY missing in .env")

client = Groq(api_key=api_key)

# ──────────────────────────────
# DB Session
# ──────────────────────────────
def get_db_raw():
    from backend.database import SessionLocal
    db = SessionLocal()
    return db

# ──────────────────────────────
# Clean LLM JSON output
# ──────────────────────────────
def clean_llm_json(raw):
    return raw.strip().replace("`json", "").replace("```", "").replace("`", "")


# ──────────────────────────────
# TOOL 1: LOG INTERACTION
# ──────────────────────────────
@tool
def log_interaction(
    user_id: int,
    hcp_name: str,
    interaction_type: str,
    interaction_date: str,
    interaction_time: str,
    topics_discussed: str,
    attendees: list,
    materials: list,
    raw_chat_input: str = ""
) -> dict:
    """
    Logs a new HCP interaction into the CRM database.
    Uses LLM to generate AI summary, detect sentiment, and flag follow-up.
    Args:
        user_id: ID of the field rep
        hcp_name: Full name of the HCP
        interaction_type: Type such as Meeting, Call, Email
        interaction_date: Date in YYYY-MM-DD format
        interaction_time: Time in HH:MM format
        topics_discussed: Key discussion points
        attendees: List of attendee names
        materials: List of material names shared
        raw_chat_input: Original chat input if logged via chat
    Returns:
        dict with success status, interaction_id, ai_summary, sentiment
    """
    from backend import models

    db = get_db_raw()
    try:
        # Find or create HCP
        hcp = db.query(models.HCP).filter(
            models.HCP.full_name.ilike(f"%{hcp_name}%")
        ).first()
        if not hcp:
            hcp = models.HCP(full_name=hcp_name)
            db.add(hcp)
            db.flush()

        # Find interaction type
        itype = db.query(models.InteractionType).filter(
            models.InteractionType.name.ilike(f"%{interaction_type}%")
        ).first()

        # LLM Summary
        prompt = f"""
        You are a pharmaceutical CRM assistant.
        Analyze these interaction notes and return ONLY a JSON object with:
        - "summary": 2-3 sentence professional summary
        - "sentiment": one of positive, neutral, negative
        - "follow_up_required": true or false

        Notes: {topics_discussed or raw_chat_input}

        Return ONLY the JSON. No extra text.
        """
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        raw_json = clean_llm_json(response.choices[0].message.content)
        try:
            ai_data = json.loads(raw_json)
        except Exception:
            ai_data = {
                "summary": raw_json,
                "sentiment": "neutral",
                "follow_up_required": False
            }

        # Parse date/time
        date_obj = datetime.strptime(interaction_date, "%Y-%m-%d").date()
        time_obj = None
        if interaction_time:
            try:
                time_obj = datetime.strptime(interaction_time, "%H:%M").time()
            except Exception:
                pass

        # Create interaction
        interaction = models.Interaction(
            user_id=user_id,
            hcp_id=hcp.id,
            interaction_type_id=itype.id if itype else None,
            interaction_date=date_obj,
            interaction_time=time_obj,
            topics_discussed=topics_discussed,
            ai_summary=ai_data.get("summary"),
            sentiment=ai_data.get("sentiment"),
            follow_up_required=ai_data.get("follow_up_required", False),
            logged_via="chat" if raw_chat_input else "form",
            raw_chat_input=raw_chat_input
        )
        db.add(interaction)
        db.flush()

        # Add attendees
        for name in attendees:
            db.add(models.InteractionAttendee(
                interaction_id=interaction.id,
                attendee_name=name
            ))

        db.commit()
        db.refresh(interaction)

        return {
            "success": True,
            "interaction_id": interaction.id,
            "ai_summary": ai_data.get("summary"),
            "sentiment": ai_data.get("sentiment"),
            "follow_up_required": ai_data.get("follow_up_required"),
            "message": f"Logged interaction with {hcp_name}"
        }

    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


# ──────────────────────────────
# TOOL 2: EDIT INTERACTION
# ──────────────────────────────
@tool
def edit_interaction(
    interaction_id: int,
    topics_discussed: str = None,
    interaction_type: str = None,
    interaction_date: str = None,
    interaction_time: str = None,
    follow_up_required: bool = None,
    follow_up_notes: str = None,
    attendees: list = None
) -> dict:
    """
    Edits an existing logged HCP interaction in the database.
    Re-generates AI summary if topics_discussed is updated.
    Args:
        interaction_id: ID of the interaction to edit
        topics_discussed: Updated discussion notes
        interaction_type: Updated interaction type
        interaction_date: Updated date in YYYY-MM-DD
        interaction_time: Updated time in HH:MM
        follow_up_required: Whether follow-up is needed
        follow_up_notes: Notes for follow-up
        attendees: Updated list of attendees
    Returns:
        dict with success status and updated interaction_id
    """
    from backend import models

    db = get_db_raw()
    try:
        interaction = db.query(models.Interaction).filter(
            models.Interaction.id == interaction_id
        ).first()
        if not interaction:
            return {"success": False, "error": f"Interaction {interaction_id} not found"}

        if topics_discussed:
            interaction.topics_discussed = topics_discussed
            # Re-generate AI summary
            prompt = f"""
            Update the CRM summary for this pharmaceutical interaction.
            Return ONLY a JSON with "summary", "sentiment", "follow_up_required".
            Notes: {topics_discussed}
            """
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
            )
            raw_json = clean_llm_json(response.choices[0].message.content)
            try:
                ai_data = json.loads(raw_json)
            except Exception:
                ai_data = {"summary": raw_json, "sentiment": "neutral", "follow_up_required": False}
            interaction.ai_summary = ai_data.get("summary")
            interaction.sentiment = ai_data.get("sentiment")

        if interaction_date:
            interaction.interaction_date = datetime.strptime(interaction_date, "%Y-%m-%d").date()

        if interaction_time:
            try:
                interaction.interaction_time = datetime.strptime(interaction_time, "%H:%M").time()
            except Exception:
                pass

        if follow_up_required is not None:
            interaction.follow_up_required = follow_up_required

        if follow_up_notes:
            interaction.follow_up_notes = follow_up_notes

        if attendees is not None:
            db.query(models.InteractionAttendee).filter(
                models.InteractionAttendee.interaction_id == interaction_id
            ).delete()
            for name in attendees:
                db.add(models.InteractionAttendee(
                    interaction_id=interaction_id,
                    attendee_name=name
                ))

        db.commit()
        db.refresh(interaction)
        return {
            "success": True,
            "interaction_id": interaction_id,
            "message": f"Interaction {interaction_id} updated successfully"
        }

    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


# ──────────────────────────────
# TOOL 3: GET HCP HISTORY
# ──────────────────────────────
@tool
def get_hcp_interaction_history(hcp_name: str) -> dict:
    """
    Retrieves full interaction history for a given HCP from the database.
    Returns list of past interactions with dates, types, summaries and sentiments.
    Args:
        hcp_name: Full or partial name of the HCP
    Returns:
        dict with hcp details and list of past interactions
    """
    from backend import models

    db = get_db_raw()
    try:
        hcp = db.query(models.HCP).filter(
            models.HCP.full_name.ilike(f"%{hcp_name}%")
        ).first()
        if not hcp:
            return {"success": False, "error": f"HCP '{hcp_name}' not found"}

        interactions = db.query(models.Interaction).filter(
            models.Interaction.hcp_id == hcp.id
        ).order_by(models.Interaction.interaction_date.desc()).all()

        history = []
        for i in interactions:
            history.append({
                "interaction_id": i.id,
                "date": str(i.interaction_date),
                "topics": i.topics_discussed,
                "ai_summary": i.ai_summary,
                "sentiment": i.sentiment,
                "follow_up_required": i.follow_up_required,
                "logged_via": i.logged_via,
            })

        return {
            "success": True,
            "hcp_name": hcp.full_name,
            "specialty": hcp.specialty,
            "total_interactions": len(history),
            "history": history
        }

    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


# ──────────────────────────────
# TOOL 4: SUMMARIZE INTERACTION
# ──────────────────────────────
@tool
def summarize_interaction(raw_text: str) -> dict:
    """
    Takes raw text or voice note transcript from a field rep and uses
    LLM to extract structured interaction data automatically.
    Args:
        raw_text: Natural language description of the interaction
    Returns:
        dict with extracted structured data including hcp_name, topics, sentiment
    """
    try:
        prompt = f"""
        You are a pharmaceutical CRM AI assistant.
        Extract structured data from this field rep interaction note.
        Return ONLY a JSON object with these fields:
        - hcp_name: string
        - interaction_type: Meeting | Call | Email | Conference | Drop-In
        - interaction_date: YYYY-MM-DD (use today if not mentioned)
        - topics_discussed: string
        - attendees: list of strings
        - sentiment: positive | neutral | negative
        - follow_up_required: true | false
        - follow_up_notes: string or null
        - summary: 2-3 sentence professional summary

        Field rep notes: {raw_text}

        Return ONLY the JSON. No extra text.
        """
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        raw_json = clean_llm_json(response.choices[0].message.content)
        extracted = json.loads(raw_json)
        return {"success": True, "extracted_data": extracted}

    except Exception as e:
        return {"success": False, "error": str(e)}
    
# ──────────────────────────────
# TOOL 5: SCHEDULE FOLLOW UP
# ──────────────────────────────
@tool
def schedule_follow_up(
    interaction_id: int,
    follow_up_notes: str,
    follow_up_date: str = None
) -> dict:
    """
    Marks an existing interaction as requiring follow-up and saves follow-up notes.
    Useful for field reps to flag next steps after an HCP visit.
    Args:
        interaction_id: ID of the interaction to flag
        follow_up_notes: Notes describing what follow-up is needed
        follow_up_date: Optional date for follow-up in YYYY-MM-DD format
    Returns:
        dict with success status and confirmation message
    """
    from backend import models

    db = get_db_raw()
    try:
        interaction = db.query(models.Interaction).filter(
            models.Interaction.id == interaction_id
        ).first()
        if not interaction:
            return {"success": False, "error": f"Interaction {interaction_id} not found"}

        interaction.follow_up_required = True
        interaction.follow_up_notes = follow_up_notes
        db.commit()
        db.refresh(interaction)

        return {
            "success": True,
            "interaction_id": interaction_id,
            "follow_up_notes": follow_up_notes,
            "message": f"Follow-up scheduled for interaction {interaction_id}"
        }

    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


# ──────────────────────────────
# EXPORT ALL TOOLS
# ──────────────────────────────
ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    get_hcp_interaction_history,
    summarize_interaction,
    schedule_follow_up,
]