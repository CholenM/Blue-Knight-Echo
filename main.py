import os
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

# Local imports
import app_config
from ui_components import Header
import chatbot

# Import all page classes from the pages directory
from pages.home_page import HomePage
from pages.about_us_page import AboutUsPage
from pages.courses_offered_page import CoursesOfferedPage
from pages.map_page import MapPage
from pages.enrollment_page import EnrollmentPage
from chat_page import ChatPage
from pages.map_evaluation_page import MapEvaluationPage

# Google Gen AI SDK (per https://googleapis.github.io/python-genai/)
try:
    from google import genai
except ImportError:
    genai = None
    print(
        "Warning: Google Gen AI SDK not found (pip install google-genai). "
        "AI Chat features might be limited or unavailable."
    )


class AITeneoApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("AI-Teneo")
        self.attributes("-fullscreen", True)

        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")

        Header(self, self)

        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames: dict[str, tk.Frame] = {}
        for F in (HomePage, AboutUsPage, CoursesOfferedPage, MapPage, EnrollmentPage, ChatPage, MapEvaluationPage):
            page_name = F.__name__
            frame = F(container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self._initialize_genai_sdk()
        self._initialize_chatbot()

        self.show_frame("HomePage")
        self.protocol("WM_DELETE_WINDOW", self._on_app_closing_main_handler)
        self.bind_all("<Escape>", self._on_escape_key)

    def _initialize_genai_sdk(self) -> None:
        """
        Initialize Google Gen AI SDK using the documented client pattern.

        This sets a shared client on the `chatbot` module if supported, so other
        modules can use it without re-creating clients.
        """
        if genai is None:
            if self.winfo_exists():
                messagebox.showerror(
                    "Critical Dependency Error",
                    "Google Gen AI SDK failed to load (google-genai).\n"
                    "ChatPage AI features will be unavailable.",
                    parent=self,
                )
            return

        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            if self.winfo_exists():
                messagebox.showwarning(
                    "Missing API Key",
                    "No API key found.\n\n"
                    "Set GEMINI_API_KEY (recommended) or GOOGLE_API_KEY in your environment.\n"
                    "ChatPage AI features may be limited or unavailable.",
                    parent=self,
                )
            return

        try:
            client = genai.Client(api_key=api_key)

            # If the chatbot module supports receiving a shared GenAI client, provide it.
            if hasattr(chatbot, "set_genai_client") and callable(getattr(chatbot, "set_genai_client")):
                chatbot.set_genai_client(client)
            else:
                # Backward-compatible attribute injection (safe no-op if unused).
                setattr(chatbot, "genai_client", client)
        except Exception as exc:
            print(f"Error initializing Google Gen AI client: {exc}")
            if self.winfo_exists():
                messagebox.showerror(
                    "AI Initialization Error",
                    "Failed to initialize Google Gen AI client.\n"
                    "ChatPage AI features will be unavailable.",
                    parent=self,
                )

    def _initialize_chatbot(self) -> None:
        chatbot_ready = chatbot.initialize_chatbot(app_config.UNIVERSITY_JSON_STRING)
        if genai is None:
            if self.winfo_exists():
                messagebox.showerror(
                    "Critical Dependency Error",
                    "Google Gen AI SDK failed to load (google-genai).\n"
                    "ChatPage AI features will be unavailable.",
                    parent=self,
                )
        elif not chatbot_ready:
            if self.winfo_exists():
                messagebox.showwarning(
                    "Chatbot Initialization Error",
                    "AI Chatbot model failed to initialize.\n"
                    "This could be due to API key issues or missing/corrupt data files.\n"
                    "Chat features may be limited or unavailable.",
                    parent=self,
                )

    def _on_escape_key(self, event: tk.Event | None = None) -> None:
        print("Escape key pressed. Shutting down.")
        self._on_app_closing_main_handler()

    def _on_app_closing_main_handler(self) -> None:
        print("AITeneoApp: WM_DELETE_WINDOW detected. Initiating shutdown.")
        chat_page_instance = self.frames.get("ChatPage")
        if chat_page_instance and hasattr(chat_page_instance, "_on_app_closing"):
            try:
                chat_page_instance._on_app_closing()
            except Exception as exc:
                print(f"Error during ChatPage custom cleanup: {exc}")

        for frame_instance in self.frames.values():
            if hasattr(frame_instance, "app_is_closing"):
                frame_instance.app_is_closing = True
            if hasattr(frame_instance, "stop_event") and hasattr(frame_instance.stop_event, "set"):
                frame_instance.stop_event.set()

        print("Stopping mainloop then destroying main application window.")
        try:
            self.quit()   # stop the event loop first
        except Exception:
            pass
        self.destroy()

    def show_frame(self, page_name: str) -> None:
        if page_name in self.frames:
            frame = self.frames[page_name]
            # Special handling for pages that need re-initialization
            if page_name == "CoursesOfferedPage" and hasattr(frame, "show_main_menu"):
                frame.show_main_menu()
            elif page_name == "ChatPage":
                if hasattr(frame, "_initialize_chat_auto") and not getattr(frame, "chat_initialized", False):
                    self.after(50, frame._initialize_chat_auto)
                elif getattr(frame, "chat_initialized", False) and not getattr(frame, "is_processing", False):
                    frame._update_processing_state(False)

            frame.tkraise()
        else:
            print(f"Error: Frame '{page_name}' not found.")


if __name__ == "__main__":
    if not app_config.db_dir:
        print("CRITICAL ERROR: Database directory not determined. Course features will be affected.")
    if not app_config.image_dir or not os.path.isdir(app_config.image_dir):
        print(
            f"CRITICAL ERROR: Image directory '{app_config.image_dir}' not found or invalid. "
            "Application may not display images correctly."
        )

    app = AITeneoApp()
    app.mainloop()