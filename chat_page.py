import tkinter as tk
import customtkinter as ctk
import threading

# Local project imports (ensure these files exist)
import chatbot
from text_to_speech import speak_tts
from speech_to_text import listen_to_user

# Local refactored imports
from app_config import (BG_COLOR, GREY_LIGHT, DARK_BLUE, UNIVERSITY_JSON_STRING,
                        USER_CHAT_BG_COLOR, USER_CHAT_TEXT_COLOR, AI_CHAT_BG_COLOR,
                        AI_CHAT_TEXT_COLOR, SYSTEM_MESSAGE_TEXT_COLOR)
from ui_utils import load_image

# Conditional import for AI
try:
    from google import genai
except ImportError:
    genai = None

class ChatPage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=BG_COLOR)
        self.controller = controller
        self.is_processing = False
        self.stop_event = threading.Event()
        self.app_is_closing = False
        self.chat_initialized = False
        self.input_mode = "text"
        top_controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_controls_frame.pack(pady=(10,0), padx=20, fill="x")
        self.status_label_widget = ctk.CTkLabel(top_controls_frame, text="Initializing Chat...", font=("Montserrat", 12), text_color=DARK_BLUE, fg_color="transparent", anchor="w")
        self.status_label_widget.pack(side="left", padx=10, expand=True, fill="x")
        self.chat_display_frame = ctk.CTkScrollableFrame(self, fg_color=GREY_LIGHT, corner_radius=10)
        self.chat_display_frame.pack(pady=(5,10), padx=20, fill="both", expand=True)
        self.chat_display_frame._scrollbar.configure(command=self.chat_display_frame._parent_canvas.yview)
        input_area_frame = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        input_area_frame.pack(pady=(0,20), padx=20, fill="x")
        self.text_input_entry = ctk.CTkEntry(input_area_frame, placeholder_text="Type your message...", font=("Montserrat", 14), height=45, border_color=DARK_BLUE, border_width=1, fg_color="white", corner_radius=22)
        self.text_input_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.text_input_entry.bind("<Return>", self._on_return_pressed)

        self.send_button = ctk.CTkButton(
            input_area_frame,
            text="Send",
            font=("Montserrat", 14, "bold"),
            width=80,
            height=45,
            fg_color=DARK_BLUE,
            text_color="white",
            hover_color="#14146A",
            command=self._on_send_clicked,  # changed
            corner_radius=22
        )
        self.send_button.pack(side="left", padx=(0,10))
        text_mode_img_pil = load_image("TextButton.png", (160, 45))
        mic_mode_img_pil = load_image("MicButton.png", (160, 45))
        self.text_mode_ctk_img = ctk.CTkImage(light_image=text_mode_img_pil, dark_image=text_mode_img_pil, size=(160, 45))
        self.mic_mode_ctk_img = ctk.CTkImage(light_image=mic_mode_img_pil, dark_image=mic_mode_img_pil, size=(160, 45))
        self.mode_switch_button = ctk.CTkButton(input_area_frame, text="", image=self.text_mode_ctk_img, width=160, height=45, fg_color="transparent", hover=False, command=self._toggle_input_mode, corner_radius=22)
        self.mode_switch_button.pack(side="left")
        self._update_ui_for_input_mode()
        self._update_processing_state(True)

    def update_status_label(self, message, error=False):
        if not self.winfo_exists(): return
        self.status_label_widget.configure(text=message, text_color="red" if error else DARK_BLUE)

    def _initialize_chat_auto(self):
        if self.chat_initialized or self.app_is_closing: return
        self.chat_initialized = True
        if not chatbot.initialize_chatbot(UNIVERSITY_JSON_STRING):
            self.update_status_label("AI Chatbot failed to initialize.", error=True)
            self._update_processing_state(True); return
        if genai is None or not hasattr(chatbot, "_MODEL"):
            self.update_status_label("AI Chatbot is unavailable.", error=True)
            self._update_processing_state(True); return
        self._update_processing_state(False)
        self.update_status_label("Ready. How can I help you today?")
        welcome_msg = "Hello! I'm AI-Teneo. Ask me anything about Ateneo de Davao University."
        self._add_message_to_chat_display(welcome_msg, "ai")
        self._speak_threaded(welcome_msg)

    def _update_ui_for_input_mode(self):
        if not self.winfo_exists(): return
        is_text_mode = self.input_mode == "text"
        self.mode_switch_button.configure(image=self.text_mode_ctk_img if is_text_mode else self.mic_mode_ctk_img)
        current_text = self.text_input_entry.get()
        placeholder_text_default = "Type your message..."
        if is_text_mode:
            self.text_input_entry.configure(state=tk.NORMAL)
            if current_text == "Voice input active..." or not current_text:
                self.text_input_entry.delete(0, tk.END)
                self.text_input_entry.configure(placeholder_text=placeholder_text_default)
                self.text_input_entry.insert(0, "")
            if self.chat_initialized and not self.is_processing:
                self.after(10, lambda: self.text_input_entry.focus_set())
        else:
            if self.text_input_entry.cget('state') == tk.NORMAL:
                self.text_input_entry.delete(0, tk.END)
            self.text_input_entry.configure(state=tk.DISABLED, placeholder_text="Voice input active...")
        self.send_button.configure(state=tk.NORMAL if is_text_mode else tk.DISABLED)
        self.update_status_label("Ready for text input." if is_text_mode else "Switching to voice input...")

    def _update_processing_state(self, is_now_processing):
        if not self.winfo_exists(): return
        self.is_processing = is_now_processing
        self.mode_switch_button.configure(state=tk.DISABLED if self.is_processing else tk.NORMAL)
        if self.is_processing:
            self.text_input_entry.configure(state=tk.DISABLED)
            self.send_button.configure(state=tk.DISABLED)
        else:
            self._update_ui_for_input_mode()

    def _toggle_input_mode(self):
        if self.is_processing and self.input_mode == "mic":
            print("ChatPage: Attempting to switch mode while mic might be active. Forcing text mode.")
            self.input_mode = "text"
            self._update_processing_state(False)
            self.update_status_label("Switched to text input.")
            return
        if self.is_processing: return
        self.input_mode = "mic" if self.input_mode == "text" else "text"
        self._update_ui_for_input_mode()
        if self.input_mode == "mic":
            if self.is_processing: return
            self._update_processing_state(True)
            self.update_status_label("Listening...")
            self._add_message_to_chat_display("Microphone active. Please speak now.", "system")
            thread = threading.Thread(target=self._execute_voice_input_logic, daemon=True)
            thread.start()

    def _add_message_to_chat_display(self, message, sender, is_status=False):
        if not self.winfo_exists(): return
        font_style = ("Montserrat", 11, "italic") if is_status else ("Montserrat", 13)
        line_container_frame = ctk.CTkFrame(self.chat_display_frame, fg_color="transparent")
        self.chat_display_frame.update_idletasks()
        available_width = self.chat_display_frame.winfo_width() - 30
        if available_width <= 0: available_width = self.winfo_width() - 60
        if available_width <= 0: available_width = 500
        max_bubble_content_width = int(available_width * 0.75)
        if sender == "system":
            system_label = ctk.CTkLabel(line_container_frame, text=message, font=font_style,
                                        text_color=SYSTEM_MESSAGE_TEXT_COLOR, fg_color="transparent",
                                        justify=tk.LEFT, wraplength=available_width - 20)
            line_container_frame.pack(fill="x", pady=(2, 4), padx=10)
            system_label.pack(side=tk.LEFT, pady=2)
        else:
            bubble_bg = USER_CHAT_BG_COLOR if sender == "user" else AI_CHAT_BG_COLOR
            text_color = USER_CHAT_TEXT_COLOR if sender == "user" else AI_CHAT_TEXT_COLOR
            bubble_frame = ctk.CTkFrame(line_container_frame, fg_color=bubble_bg, corner_radius=15)
            text_label = ctk.CTkLabel(bubble_frame, text=message, font=font_style,
                                      text_color=text_color, fg_color="transparent",
                                      justify=tk.LEFT,
                                      wraplength=max_bubble_content_width - 24)
            text_label.pack(padx=12, pady=8)
            if sender == "user":
                line_container_frame.pack(fill="x", pady=(4,4), padx=(int(available_width*0.20), 10))
                bubble_frame.pack(side=tk.RIGHT, anchor='e')
            else:
                line_container_frame.pack(fill="x", pady=(4,4), padx=(10, int(available_width*0.20)))
                bubble_frame.pack(side=tk.LEFT, anchor='w')
        self.master.update_idletasks()
        self.after(30, lambda: self.chat_display_frame._parent_canvas.yview_moveto(1.0))

    def _on_return_pressed(self, event=None):
        # Send message + prevent Tk/CTk default Return behavior from re-triggering/echoing.
        self._on_send_clicked()
        return "break"

    def _on_send_clicked(self):
        if self.is_processing or self.input_mode != "text":
            return

        user_message = self.text_input_entry.get().strip()
        if not user_message:
            return

        self._update_processing_state(True)

        # Clear immediately
        self.text_input_entry.delete(0, tk.END)
        self.text_input_entry.configure(placeholder_text="Type your message...")

        self._add_message_to_chat_display(user_message, "user")

        if user_message.lower() == "exit":
            self._handle_exit_command()
            self._update_processing_state(False)
            return

        self.update_status_label("AI is thinking...")
        self._process_user_input_threaded(user_message)

    def _handle_exit_command(self):
        self.update_status_label("Chat session cleared.")
        self._add_message_to_chat_display("Chat cleared.", "system")
        self._speak_threaded("Chat cleared.")

    def _execute_voice_input_logic(self):
        try:
            if self.app_is_closing or self.stop_event.is_set() or self.input_mode == "text":
                self._update_processing_state(False); return
            user_speech = listen_to_user()
            if self.app_is_closing or self.stop_event.is_set() or self.input_mode == "text":
                self._update_processing_state(False); return
            if user_speech:
                self.after(0, lambda: self._add_message_to_chat_display(f"\"{user_speech}\"", "user"))
                if user_speech.lower() == 'exit':
                    self.after(0, self._handle_exit_command); self.after(0, lambda: self._update_processing_state(False))
                else:
                    self.after(0, lambda: self.update_status_label("AI is thinking..."))
                    self.after(0, lambda: self._process_user_input_threaded(user_speech))
            else:
                self.after(0, lambda: self.update_status_label("Could not understand. Try text."))
                self.after(0, lambda: self._add_message_to_chat_display("Speech not recognized.", "system"))
                self.input_mode = "text"; self.after(0, lambda: self._update_processing_state(False))
        except Exception as e:
            print(f"Error in voice input logic: {e}")
            self.after(0, lambda: self.update_status_label(f"Voice input error. Reverting to text.", error=True))
            self.input_mode = "text"; self.after(0, lambda: self._update_processing_state(False))

    def _process_user_input_threaded(self, user_input_text):
        thread = threading.Thread(target=self._execute_ai_processing, args=(user_input_text,), daemon=True); thread.start()

    def _execute_ai_processing(self, user_input_text):
        try:
            if self.app_is_closing or self.stop_event.is_set(): self._update_processing_state(False); return
            ai_response_text = chatbot.get_ai_response(user_input_text, UNIVERSITY_JSON_STRING)
            if self.app_is_closing or self.stop_event.is_set(): self._update_processing_state(False); return
            self.after(0, lambda: self._add_message_to_chat_display(ai_response_text, "ai"))
            self.after(0, lambda: self._speak_threaded(ai_response_text))
        except Exception as e:
            self.after(0, lambda: self.update_status_label(f"AI Error. Try again.", error=True))
            self.after(0, lambda: self._add_message_to_chat_display(f"Error: {e}", "system"))
        finally:
            if self.winfo_exists(): self.after(0, lambda: self._update_processing_state(False))

    def _speak_threaded(self, text_to_speak):
        if self.app_is_closing or self.stop_event.is_set(): return
        thread = threading.Thread(target=speak_tts, args=(text_to_speak,), daemon=True); thread.start()

    def _on_app_closing(self):
        print("ChatPage: App is closing signal received.")
        self.app_is_closing = True; self.stop_event.set()
        model_obj = getattr(chatbot, "_MODEL", None)

        print("DEBUG genai is None:", genai is None)
        print("DEBUG chatbot has _MODEL:", hasattr(chatbot, "_MODEL"))
        print("DEBUG model_obj:", type(model_obj), bool(model_obj))