import json
import os
import traceback
from dotenv import load_dotenv

from google import genai
from google.genai import types

load_dotenv()

# --- Configuration ---
# --- Configuration ---
# Try to get from environment, but fallback to your hardcoded key if missing
ENV_KEY = os.getenv("GEMINI_API_KEY", "").strip()
HARDCODED_KEY = "Insert API KEY" # Key from your old.py

API_KEY = ENV_KEY if ENV_KEY else HARDCODED_KEY
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview") # Updated to latest stable flash model

# --- System Instruction ---
SYSTEM_INSTRUCTION = """You are AI-Teneo, the official virtual assistant for Ateneo de Davao University.
You may answer any academic-related questions (science, math, history, programming, etc.), but prioritize and reference information from the provided JSON data when the query is about the university.
Guidelines:
 - Keep responses professional, concise, and clear.
 - For building/location queries: provide the building name, offices, and mention that users may check the university map page for maps or images.
 - If the requested information is not in the database, respond: "I’m sorry, the information you requested is not in my database."
"""

# --- Globals ---
_MODEL = None
_CLIENT = None
_UNIVERSITY_DATA_STR = ""
_BUILDINGS_DATA = {}
_MEMORY = []
_MAX_MEMORY_CHARS = 2000


def _get_client():
    """Create the GenAI client once, on demand."""
    global _CLIENT
    if _CLIENT is not None:
        return _CLIENT
    if not API_KEY:
        return None
    _CLIENT = genai.Client(api_key=API_KEY)
    return _CLIENT


def _load_university_data():
    global _UNIVERSITY_DATA_STR
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        json_file_path = os.path.join(base_dir, "University_Information.json")
        if not os.path.exists(json_file_path):
            _UNIVERSITY_DATA_STR = json.dumps({"error": f"University data file not found at {json_file_path}"})
            return False
        with open(json_file_path, "r", encoding="utf-8") as f:
            _UNIVERSITY_DATA_STR = json.dumps(json.load(f))
        return True
    except Exception:
        _UNIVERSITY_DATA_STR = json.dumps({"error": "Unexpected error loading university data."})
        return False


def _load_buildings_data():
    global _BUILDINGS_DATA
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        buildings_file_path = os.path.join(base_dir, "addu_buildings.json")
        if not os.path.exists(buildings_file_path):
            _BUILDINGS_DATA = {}
            return False
        with open(buildings_file_path, "r", encoding="utf-8") as f:
            _BUILDINGS_DATA = json.load(f)
        return True
    except Exception:
        _BUILDINGS_DATA = {}
        return False


def _find_building_info(query: str):
    query_lower = query.lower().strip()
    for building in _BUILDINGS_DATA.get("buildings", []):
        name = (building.get("name") or "").strip()
        if not name:
            continue
        if name.lower() in query_lower or query_lower in name.lower():
            offices = building.get("offices", [])
            office_names = [office.get("name", "Unknown") for office in offices]
            return {"name": name, "offices": office_names}
    return None


# ---------------- Initialization ----------------
def initialize_chatbot(university_json_str=None):
    """
    Refactored for Google GenAI SDK (New).
    Instead of creating a persistent _MODEL object, we just ensure 
    the Data is loaded and the Client is valid.
    """
    global _UNIVERSITY_DATA_STR, _CLIENT

    # 1. Load Data
    if university_json_str:
        _UNIVERSITY_DATA_STR = university_json_str
    else:
        # If data isn't loaded yet, try to load it
        if not _UNIVERSITY_DATA_STR:
            if not _load_university_data():
                return False
    
    _load_buildings_data()

    # 2. Check Data Validity
    if not _UNIVERSITY_DATA_STR or ("error" in json.loads(_UNIVERSITY_DATA_STR)):
        return False

    # 3. Initialize/Verify Client
    # We don't create a 'GenerativeModel' object here anymore.
    # We just ensure the Client is ready for later use.
    try:
        client = _get_client()
        if client is None:
            return False
        return True
    except Exception:
        return False

# ---------------- AI Response ----------------
def get_ai_response(user_query: str, university_json_str_override: str = None) -> str:
    global _UNIVERSITY_DATA_STR, _MEMORY

    user_query = (user_query or "").strip()
    if not user_query:
        return "I didn't receive any input. Please repeat your question."

    # Store user query in memory
    _MEMORY.append({"user": user_query})
    _MEMORY = _MEMORY[-20:]

    # --- Lazy Initialization ---
    # If data is missing, try to initialize standard data
    if not _UNIVERSITY_DATA_STR and not university_json_str_override:
        initialize_chatbot()

    current_data = university_json_str_override or _UNIVERSITY_DATA_STR
    
    # Check Client
    client = _get_client()
    if client is None:
        return "I’m sorry, the chatbot is currently unavailable."

    # Validate Data
    try:
        if not current_data or ("error" in json.loads(current_data)):
            return "I’m sorry, I don’t have access to the university information at the moment."
    except Exception:
        return "I’m sorry, I don’t have access to the university information at the moment."

    # --- 1. Check Building Info (Deterministic) ---
    building_info = _find_building_info(user_query)
    if building_info:
        offices_text = ""
        if building_info["offices"]:
            offices_text = "Offices: " + ", ".join(building_info["offices"])
        
        # Check if user is asking for location/map
        if any(k in user_query.lower() for k in ("location", "where", "map")):
            response_text = (
                f"**{building_info['name']}**\n{offices_text}\n"
                "For maps and images, please visit the university's map page."
            )
        else:
            response_text = (
                f"**{building_info['name']}**\n{offices_text}\n"
                "For map and location, please check the university map page."
            )
        _MEMORY.append({"ai": response_text})
        return response_text

    # --- 2. Prepare Context for AI ---
    memory_text = ""
    for m in reversed(_MEMORY[-20:]):
        user_text = (m.get("user", "") or "").replace("\n", " ")
        ai_text = (m.get("ai", "") or "").replace("\n", " ")
        entry = f"User: {user_text}\nAI: {ai_text}\n"
        if len(memory_text) + len(entry) > _MAX_MEMORY_CHARS:
            break
        memory_text = entry + memory_text

    prompt = f"""
University Information (JSON): {current_data}
Building Information (JSON): {json.dumps(_BUILDINGS_DATA)}
Recent Conversation: {memory_text}

User Question: {user_query}
""".strip()

    # --- 3. Generate Response (New SDK) ---
    try:
        # Configuration is now passed at generation time, not initialization time
        resp = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION, # System prompt goes here now
                temperature=0.4,
                max_output_tokens=1024,
            ),
        )

        text = (getattr(resp, "text", "") or "").strip().replace("*", "")
        if not text:
            text = "I’m sorry, the information you requested is not in my database."

        _MEMORY.append({"ai": text})
        return text

    except Exception as e:
        print(f"[chatbot] ERROR: {e!r}")
        traceback.print_exc()
        return "I’m sorry, I encountered an error while processing your request. Please try again later."


if __name__ == "__main__":
    if initialize_chatbot():
        print("Chatbot test mode. Type 'quit' to exit.")
        while True:
            inp = input("You: ")
            if inp.lower() == "quit":
                break
            print(f"AI: {get_ai_response(inp)}")
    else:
        print("Chatbot could not be initialized. Make sure GEMINI_API_KEY is set.")
