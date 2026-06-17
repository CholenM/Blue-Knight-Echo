import os
import json

# --- UI Constants ---
DARK_BLUE = "#0E0E52"
WHITE1 = '#f0f0f0'
BG_COLOR = "white"
GREY_LIGHT = "#F5F5F5"
GREY_MEDIUM = "#E0E0E0"
GREY_DARK = "#B0B0B0"
PRESSED_COLOR_GREY = "#A8BCC5"
Ratio = 0.7
EVEN_ROW_COLOR = '#E8F0FE'
ODD_ROW_COLOR = '#FFFFFF'

# --- Chat Bubble Colors ---
USER_CHAT_BG_COLOR = DARK_BLUE
USER_CHAT_TEXT_COLOR = "white"
AI_CHAT_BG_COLOR = GREY_MEDIUM
AI_CHAT_TEXT_COLOR = "black"
SYSTEM_MESSAGE_TEXT_COLOR = DARK_BLUE

# --- Directory and File Paths ---
UNIVERSITY_JSON_STRING = "University_Information.json"
script_dir = ""
image_dir = None
db_dir = None

try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    image_dir = os.path.join(script_dir, "Images")
    db_dir = os.path.join(script_dir, "Courses")

    if not os.path.isdir(image_dir):
        print(f"CRITICAL ERROR: Image directory not found at {image_dir}. Please create it and add images.")
    if not os.path.isdir(db_dir):
        print(f"CRITICAL ERROR: Database directory not found at {db_dir}")
        db_dir = None

    json_path = os.path.join(script_dir, "University_Information.json")
    if os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            UNIVERSITY_JSON_STRING = f.read()
    else:
        print(f"CRITICAL ERROR: University_Information.json not found at {json_path}")
        UNIVERSITY_JSON_STRING = json.dumps({"error": "University data file not found."})

except Exception as e:
    print(f"Error setting up directories or loading JSON: {e}")
    image_dir = None
    db_dir = None
    UNIVERSITY_JSON_STRING = json.dumps({"error": "Setup error in app_config.py."})