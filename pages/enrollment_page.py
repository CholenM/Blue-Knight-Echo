import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk

# Local imports
from app_config import BG_COLOR, DARK_BLUE
from ui_utils import load_image
from ui_components import FooterWhite

class EnrollmentPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller
        content_container = tk.Frame(self, bg=BG_COLOR); content_container.pack(fill="both", expand=True)
        title_frame = tk.Frame(content_container, bg=BG_COLOR); title_frame.pack(fill="x", pady=(30, 20))
        title = tk.Label(title_frame, text="Enrollment", font=("Montserrat", 30, "bold"), bg=BG_COLOR, fg=DARK_BLUE); title.pack()
        steps_frame = tk.Frame(content_container, bg=BG_COLOR); steps_frame.pack(fill="both", expand=True, padx=50, pady=(20, 40))
        steps_frame.columnconfigure((0, 1, 2), weight=1, uniform="stepcol"); steps_frame.rowconfigure(0, weight=1)
        steps_data = [("STEP 1", "Visit the Ateneo de Davao University website and complete the online application form for enrollment. Make sure to upload all required documents and provide accurate personal and academic information."), ("STEP 2", "Once your application is submitted, schedule your entrance exam date through the admissions portal. Check your email or the website for confirmation and instructions."), ("STEP 3", "After taking the entrance exam, wait for your admission results. The Admissions Office will notify you via email or through your applicant portal once your application has been evaluated.")]
        enroll_image_size = (343, 111)
        for i, (step_title_text, step_desc_text) in enumerate(steps_data):
            step_frame = tk.Frame(steps_frame, bg=DARK_BLUE, bd=2, relief="groove")
            step_frame.grid(row=0, column=i, padx=30, pady=10, sticky="nsew")
            step_frame.rowconfigure(0, weight=0); step_frame.rowconfigure(1, weight=0); step_frame.rowconfigure(2, weight=1); step_frame.columnconfigure(0, weight=1)
            step_title = tk.Label(step_frame, text=step_title_text, font=("Raleway", 40, "bold"), bg=DARK_BLUE, fg="white"); step_title.grid(row=0, column=0, pady=(20, 15), sticky="ew")
            image_filename = f"Enrollment{i+1}.png"; step_img_pil = load_image(image_filename, default_size=enroll_image_size); step_img_resized = step_img_pil.resize(enroll_image_size, Image.LANCZOS)
            step_frame.step_img_tk = ImageTk.PhotoImage(step_img_resized); img_label = tk.Label(step_frame, image=step_frame.step_img_tk, bg=DARK_BLUE, bd=0); img_label.grid(row=1, column=0, pady=10, padx=20, sticky="ew")
            step_desc_textbox = ctk.CTkTextbox(step_frame, wrap="word", font=("Montserrat", 14), fg_color=DARK_BLUE, text_color="white", border_width=0, activate_scrollbars=False, padx=10, pady=5)
            step_desc_textbox.insert("1.0", step_desc_text); step_desc_textbox.configure(state="disabled")
            step_desc_textbox.grid(row=2, column=0, pady=(5, 20), padx=10, sticky="nsew")
        self.footer_widget = FooterWhite(self, controller); self.footer_widget.pack(fill="x", side="bottom")