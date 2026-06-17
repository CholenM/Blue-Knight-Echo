# Blue Knight Echo

Blue Knight Echo is a student-support desktop application for Ateneo de Davao University. Its in-app assistant, **AI-Teneo**, helps students and visitors explore university information, ask academic or campus-related questions, navigate buildings and offices, review offered courses, and understand basic enrollment steps.

This repository is an early community draft of the project. The goal is to make university information easier to access, especially for new students, visitors, and contributors who want to help improve campus-facing tools.

## What It Does

- **AI-Teneo chatbot** - answers Ateneo-related and academic questions using university data from `University_Information.json` and building data from `addu_buildings.json`.
- **Text and voice interaction** - supports typed chat, speech-to-text input through Google Speech Recognition, and text-to-speech output through Azure Speech.
- **Campus map** - lets users browse buildings, offices, locations, functions, and related campus images.
- **Courses offered** - lists programs by school and displays engineering curriculum data from local SQLite databases.
- **Enrollment guide** - presents a simple three-step enrollment overview for prospective students.
- **About page** - introduces Ateneo de Davao University and its academic mission.
- **Campus visit feedback** - collects a simple visit rating and stores it locally as CSV data.

## Why This Matters

Blue Knight Echo can help the Ateneo community by reducing the friction of finding common information. A student should not need to know which office to ask before they can even start asking. A visitor should be able to identify a building, find an office, or understand a first enrollment step without waiting for someone to guide them.

For contributors, the project is also a practical space to improve campus knowledge systems: structured data, accessible interfaces, voice interaction, curriculum browsing, and kiosk-friendly desktop deployment.

## Project Structure

```text
.
├── main.py                         # Desktop app entrypoint
├── app_config.py                   # Shared colors, paths, and university data loading
├── chatbot.py                      # AI-Teneo chatbot logic and Google GenAI integration
├── chat_page.py                    # Chat UI with text and voice modes
├── speech_to_text.py               # Microphone input using SpeechRecognition
├── text_to_speech.py               # Azure Speech text-to-speech output
├── ui_components.py                # Header, footer, and shared navigation UI
├── ui_utils.py                     # Image loading and UI helpers
├── University_Information.json     # University information used by the chatbot
├── addu_buildings.json             # Building, office, and map data
├── Courses/                        # Curriculum SQLite databases
├── Images/                         # App images, icons, and campus visuals
└── pages/                          # Home, map, courses, enrollment, about, and feedback pages
```

## Getting Started

### 1. Clone the repository

```bash
git clone <repository-url>
cd Blue-Knight-Echo
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

This project currently does not include a `requirements.txt` file. Based on the imports used in the codebase, install the main dependencies with:

```bash
pip install customtkinter Pillow python-dotenv google-genai SpeechRecognition azure-cognitiveservices-speech
```

Voice input may also require microphone/audio support such as PyAudio:

```bash
pip install PyAudio
```

If PyAudio installation fails, use the installation method recommended for your operating system and Python version.

### 4. Configure environment variables

Create a local `.env` file or set environment variables in your shell:

```env
GEMINI_API_KEY=your_google_genai_key_here
# or
GOOGLE_API_KEY=your_google_genai_key_here
```

The chatbot uses `GEMINI_API_KEY` first and falls back to `GOOGLE_API_KEY`.

Azure Speech credentials should also be moved to environment variables before any public or production release. The current code should be treated as a development draft until hardcoded credentials are removed.

### 5. Run the app

```bash
python main.py
```

The app opens as a fullscreen desktop window. Press `Escape` to exit.

## Configuration Notes

- `University_Information.json` provides the university information context for AI-Teneo.
- `addu_buildings.json` powers deterministic building and office lookups for both the chatbot and map.
- `Courses/` contains SQLite curriculum databases used by the Courses Offered page.
- `Images/` contains the visual assets required by the home page, map, enrollment page, footer icons, and feedback page.
- The app expects the data and asset folders to remain in the project root.

## Security And Community Readiness

Before sharing or deploying this project publicly:

- Remove all hardcoded API keys from source files.
- Rotate any credentials that were previously committed or shared.
- Keep `.env` ignored by Git.
- Add a safe `.env.example` file with placeholder values only.
- Consider adding a `requirements.txt` or `pyproject.toml` for repeatable setup.
- Review generated CSV output such as campus feedback data before committing.

## How The Community Can Help

- Improve installation docs and add automated dependency setup.
- Expand and verify campus building, office, and location data.
- Add curriculum databases for non-engineering programs.
- Improve offline fallbacks when AI, speech recognition, or text-to-speech services are unavailable.
- Add tests for data loading, building lookup behavior, curriculum database rendering, and page initialization.
- Package the app for Windows devices or campus kiosk deployment.
- Improve accessibility, keyboard navigation, and screen-size responsiveness.

## Roadmap Ideas

- Add a `requirements.txt` file.
- Replace hardcoded credentials with environment-based configuration.
- Add `.env.example`.
- Add automated tests for chatbot data lookup and curriculum database loading.
- Add contributor guidelines and issue templates.
- Add deployment instructions for lab computers, information desks, or event kiosks.

## License

License status is **TBD**. Until a license is selected and a `LICENSE` file is added, please contact the maintainers before copying, modifying, redistributing, or reusing this project outside this repository.

## Acknowledgment

Blue Knight Echo is built around the needs of the Ateneo de Davao University community. Contributions that make university information clearer, safer, more accessible, and easier to maintain are welcome.