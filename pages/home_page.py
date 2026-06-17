import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk
from app_config import DARK_BLUE, Ratio, PRESSED_COLOR_GREY
from ui_utils import load_image
from ui_components import FooterBlue

class HomePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=DARK_BLUE)
        self.controller = controller
        self.bg_image_pil = load_image("HomePage_img.png", (parent.winfo_width(), parent.winfo_height()))
        self.bg_photo_tk = None
        self.canvas = tk.Canvas(self, highlightthickness=0, bg=DARK_BLUE)
        self.canvas.pack(fill="both", expand=True)
        self.get_started_btn = ctk.CTkButton(self, text="Get Started", font=("Montserrat", int(50*Ratio), "bold"), text_color=DARK_BLUE, fg_color="white", hover_color="#C4DAE5", corner_radius=24, width=int(350*Ratio), height=int(120*Ratio), command=lambda: controller.show_frame("ChatPage"))
        def on_press_get_started(event): self.get_started_btn.configure(fg_color=PRESSED_COLOR_GREY)
        def on_release_get_started(event): self.get_started_btn.configure(fg_color='white')
        self.get_started_btn.bind("<ButtonPress-1>", on_press_get_started)
        self.get_started_btn.bind("<ButtonRelease-1>", on_release_get_started)
        self.bind("<Configure>", self.resize_background)
        self.footer_widget = FooterBlue(self, controller)
        self.footer_widget.pack(fill="x", side="bottom")

    def resize_background(self, event=None):
        width = event.width if event else self.winfo_width()
        height = event.height if event else self.winfo_height()
        footer_height_estimate = 0
        if hasattr(self, 'footer_widget') and self.footer_widget.winfo_ismapped():
            footer_height_estimate = self.footer_widget.winfo_height()
            if footer_height_estimate < 10: footer_height_estimate = 60
        canvas_height = max(1, height - footer_height_estimate)
        if width > 1 and height > 1 and self.bg_image_pil:
            try:
                resized_img = self.bg_image_pil.resize((width, canvas_height), Image.LANCZOS)
                self.bg_photo_tk = ImageTk.PhotoImage(resized_img)
                self.canvas.delete("all")
                self.canvas.create_image(0, 0, image=self.bg_photo_tk, anchor="nw")
                center_x = width // 2; title_y = canvas_height * 0.35; desc_y = canvas_height * 0.5; button_y_rel = 0.75
                self.canvas.create_text(center_x, title_y, text="AI - TENEO", font=("Montserrat", int(100*Ratio), "bold"), fill="white", anchor="center")
                self.canvas.create_text(center_x, desc_y, text="The All-In-One AI assistant to get you started in your Ateneo Journey", font=("Montserrat", int(30*Ratio)), fill="white", width=int(min(800, width * 0.8)*Ratio), justify="center", anchor="center")
                self.get_started_btn.place(relx=0.5, rely=button_y_rel, anchor="center")
                self.get_started_btn.lift(self.canvas)
            except Exception as e: print(f"Error resizing/placing background image: {e}")