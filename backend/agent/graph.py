from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage
import operator
import os
from dotenv import load_dotenv
from pathlib import Path
import json

def safe_parse_llm_output(text: str):
    try:
        return json.loads(text)
    except Exception:
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1:
            try:
                return json.loads(text[start:end+1])
            except Exception:
                pass

        return {
            "hcp_name": None,
            "topics_discussed": None,
            "interaction_date": None,
            "interaction_time": None,
            "sentiment": "neutral"
        }
# Load .env
env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(env_path)

from backend.agent.tools import ALL_TOOLS

# ─────────────────────────────────────────
# Agent State
# ─────────────────────────────────────────
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]


# ─────────────────────────────────────────
# LLM Setup
# ─────────────────────────────────────────
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.1-8b-instant",
    temperature=0,
)

llm_with_tools = llm.bind_tools(ALL_TOOLS)

# ─────────────────────────────────────────
# System Prompt
# ─────────────────────────────────────────
SYSTEM_PROMPT = """You are an AI-powered CRM assistant for pharmaceutical field representatives.

You MUST use the available tools to complete tasks. Never just repeat the user's message.

When a user describes an HCP interaction, you MUST call the log_interaction tool immediately.
When a user asks to edit an interaction, call edit_interaction tool.
When a user asks for history, call get_hcp_interaction_history tool.
When a user asks to summarize notes, call summarize_interaction tool.
When a user asks to schedule follow-up, call schedule_follow_up tool.

Always extract these from the user message before calling log_interaction:
- hcp_name: name of doctor/HCP
- interaction_type: Meeting, Call, Email, Conference, or Drop-In (default: Meeting)
- interaction_date: today's date in YYYY-MM-DD if not mentioned
- interaction_time: current time in HH:MM if not mentioned
- topics_discussed: what was discussed
- attendees: list of people present (default: empty list)
- materials: list of materials shared (default: empty list)
- user_id: always use 1

Always follow this rule:

- If the message is about logging interaction → MUST call log_interaction tool
- Do NOT answer in plain text if a tool can be used
- Tool call is mandatory for CRM actions"""


# ─────────────────────────────────────────
# Node: Call LLM
# ─────────────────────────────────────────
def call_model(state: AgentState) -> AgentState:
    messages = list(state["messages"])

    # Always inject system prompt at start
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


# ─────────────────────────────────────────
# Node: Tool Execution
# ─────────────────────────────────────────
tool_node = ToolNode(ALL_TOOLS)

EXTRACTION_PROMPT = """
You are a strict CRM data extraction engine.

Extract structured data from user input.

RULES:
- Output ONLY valid JSON
- No explanation
- No markdown
- No extra text

Schema:
{
  "hcp_name": null,
  "topics_discussed": null,
  "interaction_date": null,
  "interaction_time": null,
  "sentiment": "positive" | "negative" | "neutral"
}
"""



# ─────────────────────────────────────────
# Edge: Continue or End
# ─────────────────────────────────────────
def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    return END

# ─────────────────────────────────────────
# Build Graph
# ─────────────────────────────────────────
def build_agent():
    graph = StateGraph(AgentState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges(
        "agent",
        should_continue,
        {"tools": "tools", END: END}
    )
    graph.add_edge("tools", "agent")
    return graph.compile()


agent = build_agent()


# ─────────────────────────────────────────
# Run Agent
# ─────────────────────────────────────────
def run_agent(user_message: str, history: list = []):
    messages = history + [HumanMessage(content=user_message)]

    result = agent.invoke({
        "messages": messages
    })

    final_messages = result["messages"]

    extracted_data = None
    response_text = None

    for msg in reversed(final_messages):
        if isinstance(msg, AIMessage):
            if not getattr(msg, "tool_calls", None):
                response_text = msg.content
                break

    # OPTIONAL: get structured output from tool result
    for msg in final_messages:
        if hasattr(msg, "content") and isinstance(msg.content, str):
            if "hcp_name" in msg.content:
                try:
                    extracted_data = json.loads(msg.content)
                except:
                    pass

    return {
        "message": response_text,
        "extracted": extracted_data
    }