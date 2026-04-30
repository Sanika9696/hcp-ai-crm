import os
import json
import datetime
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from sqlalchemy.orm import Session
from models import Interaction
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

# LLM Models
extraction_llm = ChatGroq(model="llama-3.1-8b-instant", groq_api_key=GROQ_API_KEY, temperature=0)
summarization_llm = ChatGroq(model="llama-3.1-8b-instant", groq_api_key=GROQ_API_KEY, temperature=0)


# ─────────────────────────────────────────────
#  JSON CLEANER — robust against LLM verbosity
# ─────────────────────────────────────────────
def clean_json_response(content: str):
    """
    Extract and parse JSON from LLM response robustly.
    Handles: markdown fences, leading/trailing prose, single-quotes, trailing commas.
    """
    content = content.strip()

    # 1. Strip markdown fences
    if "```" in content:
        content = content.replace("```json", "").replace("```JSON", "").replace("```", "").strip()

    # 2. Try direct parse
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # 3. Extract JSON object {...}
    start_obj = content.find("{")
    end_obj = content.rfind("}")
    if start_obj != -1 and end_obj != -1:
        candidate = content[start_obj:end_obj + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

    # 4. Extract JSON array [...]
    start_arr = content.find("[")
    end_arr = content.rfind("]")
    if start_arr != -1 and end_arr != -1:
        candidate = content[start_arr:end_arr + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

    # 5. Replace single quotes with double quotes (common LLM mistake)
    try:
        fixed = content.replace("'", '"')
        return json.loads(fixed)
    except json.JSONDecodeError:
        pass

    raise ValueError(f"No valid JSON found in LLM response:\n{content[:500]}")


# ─────────────────────────────────────────────
#  TOOL 1 — LOG INTERACTION
# ─────────────────────────────────────────────
def log_interaction_func(text: str, db: Session):
    today = datetime.date.today()

    extraction_prompt = f"""You are a data extraction API for a pharma CRM system.
Extract entities from the text below and return ONLY a raw JSON object.
NO explanation. NO markdown. NO extra text. NO code fences.

Text: "{text}"

Return exactly this JSON structure (fill every field):
{{
  "hcp_name": "full name of the doctor or HCP",
  "date": "date in YYYY-MM-DD format, use {today} if not mentioned",
  "product_discussed": "name of the product or drug discussed",
  "sentiment": "must be exactly one of: Positive, Neutral, Negative",
  "interaction_type": "must be exactly one of: In-Person, Virtual, Phone",
  "materials_shared": ["array of items shared, each must be one of: Brochure, Clinical Data, Product Sample, Leave-Behind"]
}}

RAW JSON ONLY:"""

    print("\n=== [log_interaction] Calling extraction LLM ===")
    extraction_response = extraction_llm.invoke(extraction_prompt)
    raw = extraction_response.content
    print(f"RAW RESPONSE: {repr(raw)}\n")

    try:
        data = clean_json_response(raw)
    except ValueError as e:
        return {"error": f"Extraction failed: {str(e)}"}

    # Robust date parsing
    raw_date = data.get("date", "")
    try:
        interaction_date = datetime.date.fromisoformat(str(raw_date)[:10])
    except (ValueError, TypeError):
        interaction_date = today

    # Validate & sanitize fields
    sentiment = data.get("sentiment", "Neutral")
    if sentiment not in ["Positive", "Neutral", "Negative"]:
        sentiment = "Neutral"

    interaction_type = data.get("interaction_type", "In-Person")
    if interaction_type not in ["In-Person", "Virtual", "Phone"]:
        interaction_type = "In-Person"

    valid_materials = {"Brochure", "Clinical Data", "Product Sample", "Leave-Behind"}
    materials_shared = [m for m in data.get("materials_shared", []) if m in valid_materials]

    # Generate professional notes summary (temporarily disabled to fix hanging issue)
    notes = f"Interaction with {data.get('hcp_name', 'Unknown')} regarding {data.get('product_discussed', 'product')}. {data.get('sentiment', 'Neutral')} sentiment. Materials shared: {', '.join(data.get('materials_shared', []))}."
    # print("=== [log_interaction] Calling summarization LLM ===")
    # summary_response = summarization_llm.invoke(summary_prompt)
    # notes = summary_response.content.strip()

    # Save to DB
    new_interaction = Interaction(
        hcp_name=data.get("hcp_name", "Unknown"),
        date=interaction_date,
        product_discussed=data.get("product_discussed", ""),
        sentiment=sentiment,
        interaction_type=interaction_type,
        materials_shared=materials_shared,
        notes=notes,
        status="Logged"
    )

    db.add(new_interaction)
    db.commit()
    db.refresh(new_interaction)

    print(f"=== [log_interaction] Saved interaction ID: {new_interaction.id} ===\n")

    return {
        "interaction_id": new_interaction.id,
        "hcp_name": new_interaction.hcp_name,
        "date": str(new_interaction.date),
        "product_discussed": new_interaction.product_discussed,
        "sentiment": new_interaction.sentiment,
        "interaction_type": new_interaction.interaction_type,
        "materials_shared": new_interaction.materials_shared,
        "notes": new_interaction.notes,
        "status": new_interaction.status
    }


# ─────────────────────────────────────────────
#  TOOL 2 — EDIT INTERACTION
# ─────────────────────────────────────────────
def edit_interaction_func(edit_instruction: str, interaction_id: int, db: Session):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        return {"error": f"Interaction with ID {interaction_id} not found."}

    current_state = {
        "hcp_name": interaction.hcp_name,
        "date": str(interaction.date),
        "product_discussed": interaction.product_discussed,
        "sentiment": interaction.sentiment,
        "interaction_type": interaction.interaction_type,
        "materials_shared": interaction.materials_shared,
        "notes": interaction.notes
    }

    edit_prompt = f"""You are a data extraction API for a pharma CRM system.
Given an edit instruction and the current record state, identify ONLY the fields that need to change.
Return ONLY a raw JSON object with the changed fields.
NO explanation. NO markdown. NO extra text. NO code fences.

Edit instruction: "{edit_instruction}"
Current state: {json.dumps(current_state)}

Allowed field names: hcp_name, date, product_discussed, sentiment, interaction_type, materials_shared
- sentiment must be one of: Positive, Neutral, Negative
- interaction_type must be one of: In-Person, Virtual, Phone
- materials_shared must be a list containing only: Brochure, Clinical Data, Product Sample, Leave-Behind

Return ONLY the fields that change as a raw JSON object:"""

    print(f"\n=== [edit_interaction] Calling extraction LLM for ID: {interaction_id} ===")
    edit_response = extraction_llm.invoke(edit_prompt)
    raw = edit_response.content
    print(f"RAW RESPONSE: {repr(raw)}\n")

    try:
        updates = clean_json_response(raw)
    except ValueError as e:
        return {"error": f"Failed to parse edit response: {str(e)}"}

    if not isinstance(updates, dict):
        return {"error": "LLM returned unexpected format for edits."}

    # Apply only valid field updates
    allowed_fields = {"hcp_name", "date", "product_discussed", "sentiment", "interaction_type", "materials_shared"}
    for key, value in updates.items():
        if key in allowed_fields and hasattr(interaction, key):
            if key == "date" and isinstance(value, str):
                try:
                    value = datetime.date.fromisoformat(value[:10])
                except ValueError:
                    continue
            if key == "sentiment" and value not in ["Positive", "Neutral", "Negative"]:
                continue
            if key == "interaction_type" and value not in ["In-Person", "Virtual", "Phone"]:
                continue
            setattr(interaction, key, value)

    interaction.status = "Updated"
    db.commit()
    db.refresh(interaction)

    print(f"=== [edit_interaction] Updated interaction ID: {interaction.id} ===\n")

    return {
        "interaction_id": interaction.id,
        "hcp_name": interaction.hcp_name,
        "date": str(interaction.date),
        "product_discussed": interaction.product_discussed,
        "sentiment": interaction.sentiment,
        "interaction_type": interaction.interaction_type,
        "materials_shared": interaction.materials_shared,
        "notes": interaction.notes,
        "status": interaction.status
    }


# ─────────────────────────────────────────────
#  TOOL 3 — SUMMARIZE INTERACTION
# ─────────────────────────────────────────────
def summarize_interaction_func(interaction_id: int, db: Session):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        return {"error": f"Interaction with ID {interaction_id} not found."}

    context = (
        f"HCP Name: {interaction.hcp_name}, "
        f"Product Discussed: {interaction.product_discussed}, "
        f"Sentiment: {interaction.sentiment}, "
        f"Interaction Type: {interaction.interaction_type}, "
        f"Materials Shared: {', '.join(interaction.materials_shared or [])}, "
        f"Original Notes: {interaction.notes}"
    )

    summary_prompt = f"""Write a 3-sentence professional pharma CRM summary for this field sales rep interaction.
Use formal medical/pharma language. No bullet points. No headers. Plain sentences only.

Interaction details: {context}"""

    print(f"\n=== [summarize_interaction] Calling summarization LLM for ID: {interaction_id} ===")
    summary_response = summarization_llm.invoke(summary_prompt)
    new_notes = summary_response.content.strip()
    print(f"SUMMARY: {new_notes}\n")

    interaction.notes = new_notes
    db.commit()
    db.refresh(interaction)

    return {
        "interaction_id": interaction.id,
        "notes": interaction.notes
    }


# ─────────────────────────────────────────────
#  TOOL 4 — GET HCP HISTORY
# ─────────────────────────────────────────────
def get_hcp_history_func(hcp_name: str, db: Session):
    interactions = db.query(Interaction).filter(
        Interaction.hcp_name.ilike(f"%{hcp_name}%")
    ).order_by(Interaction.date.desc()).all()

    if not interactions:
        return {
            "hcp_name": hcp_name,
            "total_interactions": 0,
            "interactions": [],
            "summary": f"No interactions found for HCP matching '{hcp_name}'."
        }

    history_data = [
        {
            "id": i.id,
            "date": str(i.date),
            "product_discussed": i.product_discussed,
            "sentiment": i.sentiment,
            "interaction_type": i.interaction_type,
            "materials_shared": i.materials_shared,
            "notes": i.notes,
            "status": i.status
        }
        for i in interactions
    ]

    history_prompt = f"""Summarize the following interaction history for HCP '{hcp_name}' in 2-3 concise sentences.
Highlight trends in sentiment, products discussed, and frequency of visits.
Plain text only, no bullet points.

History data: {json.dumps(history_data)}"""

    print(f"\n=== [get_hcp_history] Fetched {len(interactions)} interactions for: {hcp_name} ===")
    summary_response = extraction_llm.invoke(history_prompt)
    summary = summary_response.content.strip()
    print(f"SUMMARY: {summary}\n")

    return {
        "hcp_name": hcp_name,
        "total_interactions": len(interactions),
        "interactions": history_data,
        "summary": summary
    }


# ─────────────────────────────────────────────
#  TOOL 5 — SUGGEST NEXT ACTION
# ─────────────────────────────────────────────
def suggest_next_action_func(interaction_id: int, db: Session):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        return {"error": f"Interaction with ID {interaction_id} not found."}

    context = (
        f"HCP Name: {interaction.hcp_name}, "
        f"Product Discussed: {interaction.product_discussed}, "
        f"Sentiment: {interaction.sentiment}, "
        f"Interaction Type: {interaction.interaction_type}, "
        f"Materials Shared: {', '.join(interaction.materials_shared or [])}"
    )

    suggestions_prompt = f"""You are a pharma CRM AI assistant.
Based on the HCP interaction below, suggest exactly 3 prioritized next actions for the sales rep.
Return ONLY a raw JSON array. NO explanation. NO markdown. NO code fences.

Interaction context: {context}

Return exactly this JSON array format:
[
  {{"action": "specific action to take", "priority": "High", "reasoning": "why this is important"}},
  {{"action": "specific action to take", "priority": "Medium", "reasoning": "why this is important"}},
  {{"action": "specific action to take", "priority": "Low", "reasoning": "why this is important"}}
]

RAW JSON ARRAY ONLY:"""

    print(f"\n=== [suggest_next_action] Calling extraction LLM for ID: {interaction_id} ===")
    suggestions_response = extraction_llm.invoke(suggestions_prompt)
    raw = suggestions_response.content
    print(f"RAW RESPONSE: {repr(raw)}\n")

    try:
        suggestions = clean_json_response(raw)
        if not isinstance(suggestions, list):
            suggestions = []
    except ValueError as e:
        print(f"Parse error in suggest_next_action: {e}")
        suggestions = []

    return {
        "interaction_id": interaction_id,
        "hcp_name": interaction.hcp_name,
        "suggestions": suggestions
    }


# ─────────────────────────────────────────────
#  TOOL FACTORY — inject DB session into tools
# ─────────────────────────────────────────────
def create_tools(db: Session):
    @tool
    def log_interaction(text: str):
        """Parse natural language description of an HCP interaction and automatically fill the interaction form. Use this when the user describes a new meeting or visit with a doctor."""
        return log_interaction_func(text, db)

    @tool
    def edit_interaction(edit_instruction: str, interaction_id: int):
        """Update only the specific fields mentioned in the edit instruction for an existing interaction. Use this when the user wants to correct or change part of a logged interaction."""
        return edit_interaction_func(edit_instruction, interaction_id, db)

    @tool
    def summarize_interaction(interaction_id: int):
        """Regenerate a professional 3-sentence pharma CRM notes summary for an existing interaction using the summarization LLM. Use when the user asks to improve or rewrite the notes."""
        return summarize_interaction_func(interaction_id, db)

    @tool
    def get_hcp_history(hcp_name: str):
        """Retrieve and summarize all past logged interactions with a specific HCP (doctor). Use when the user asks about history or previous visits with a doctor."""
        return get_hcp_history_func(hcp_name, db)

    @tool
    def suggest_next_action(interaction_id: int):
        """Analyze the current interaction and suggest 3 prioritized next actions for the sales rep, based on sentiment, product, and materials shared."""
        return suggest_next_action_func(interaction_id, db)

    return [log_interaction, edit_interaction, summarize_interaction, get_hcp_history, suggest_next_action]