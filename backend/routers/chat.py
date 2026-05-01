from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.agent.graph import run_agent
from langchain_core.messages import HumanMessage, AIMessage
from backend import models
from backend import schemas
import json
import re

router = APIRouter()


# ─────────────────────────────────────────
# Helper: Load chat history from DB
# ─────────────────────────────────────────
def load_chat_history(db: Session, user_id: int, interaction_id: int = None):
    query = db.query(models.ChatLog).filter(
        models.ChatLog.user_id == user_id
    )
    if interaction_id:
        query = query.filter(models.ChatLog.interaction_id == interaction_id)

    # Only load last 6 messages to avoid context overflow
    logs = query.order_by(models.ChatLog.created_at.desc()).limit(6).all()
    logs = list(reversed(logs))

    history = []
    for log in logs:
        if log.role == "user":
            history.append(HumanMessage(content=log.message))
        else:
            history.append(AIMessage(content=log.message))
    return history


# ─────────────────────────────────────────
# Helper: Extract structured data from reply
# ─────────────────────────────────────────
def extract_data_from_reply(reply: str) -> dict:
    try:
        json_match = re.search(r'\{.*\}', reply, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
    except Exception:
        pass
    return {}


# ─────────────────────────────────────────
# POST /api/chat
# ─────────────────────────────────────────
@router.post("/", response_model=schemas.ChatResponse)
def chat_with_agent(
    payload: schemas.ChatMessageIn,
    db: Session = Depends(get_db)
):
    print(f"Incoming payload: {payload.dict()}")
    try:
        # Load limited chat history
        history = load_chat_history(
            db,
            user_id=payload.user_id,
            interaction_id=payload.interaction_id
        )
        print(f"Loaded history: {history}")

        # Run LangGraph agent
        reply = run_agent(
            user_message=payload.message,
            history=history
        )
        # Extract structured data using summarize tool
        from backend.agent.tools import summarize_interaction
        try:
            from groq import Groq
            import json, os
            groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
            extract_prompt = f"""Extract from this text and return ONLY JSON:
            {{"hcp_name":"...","topics_discussed":"...","interaction_date":"YYYY-MM-DD","interaction_time":"HH:MM","sentiment":"positive|neutral|negative"}}
            Text: {payload.message}"""
            r = groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role":"user","content":extract_prompt}],
                temperature=0
    )
            raw = r.choices[0].message.content.strip().replace("`json","").replace("```","")
            extracted_data = json.loads(raw)
            print(f"Extracted: {extracted_data}")
        except Exception as ex:
            print(f"Extract error: {ex}")
            extracted_data = {}
        # Extract any structured data from reply
        
        # Save user message to chat log
        db.add(models.ChatLog(
            interaction_id=payload.interaction_id,
            user_id=payload.user_id,
            role="user",
            message=payload.message
        ))

        # Save assistant reply to chat log
        db.add(models.ChatLog(
            interaction_id=payload.interaction_id,
            user_id=payload.user_id,
            role="assistant",
            message=reply 
        ))

        db.commit()

        return schemas.ChatResponse(
            reply=reply,
            interaction_id=payload.interaction_id,
            extracted_data=extracted_data 
        )

    except Exception as e:
        print(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────
# GET /api/chat/history/{user_id}
# ─────────────────────────────────────────
@router.get("/history/{user_id}")
def get_chat_history(
    user_id: int,
    interaction_id: int = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.ChatLog).filter(
        models.ChatLog.user_id == user_id
    )
    if interaction_id:
        query = query.filter(models.ChatLog.interaction_id == interaction_id)

    logs = query.order_by(models.ChatLog.created_at.asc()).all()

    return [
        {
            "id": log.id,
            "role": log.role,
            "message": log.message,
            "created_at": str(log.created_at)
        }
        for log in logs
    ]

# ─────────────────────────────────────────
# DELETE /api/chat/history/{user_id}
# ─────────────────────────────────────────
@router.delete("/history/{user_id}")
def clear_chat_history(user_id: int, db: Session = Depends(get_db)):
    db.query(models.ChatLog).filter(
        models.ChatLog.user_id == user_id
    ).delete()
    db.commit()
    return {"message": "Chat history cleared successfully"}