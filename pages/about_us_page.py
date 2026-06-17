import tkinter as tk
from PIL import Image, ImageTk

# Local imports
from app_config import DARK_BLUE
from ui_utils import load_image
from ui_components import FooterBlue

class AboutUsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=DARK_BLUE)
        self.controller = controller
        self.ccfc_img_pil = load_image("ccfc image.jpg", (parent.winfo_width(), 200))
        self.canvas = tk.Canvas(self, bg=DARK_BLUE, highlightthickness=0, height=250)
        self.canvas.pack(fill="x", side="top", pady=0, padx=0); self.canvas.image_tk = None
        text_frame = tk.Frame(self, bg=DARK_BLUE); text_frame.pack(fill="both", expand=True, padx=50, side="top")
        self.title_label = tk.Label(text_frame, text="About Us", font=("Montserrat", 30, "bold"), fg="white", bg=DARK_BLUE)
        self.title_label.pack(pady=(20, 10))
        about_text = "Ateneo de Davao University, founded in 1948 by the Society of Jesus, is a prominent Filipino, Catholic, and Jesuit institution in Davao City. It strives for excellence in both academic and spiritual formation across diverse fields. The university is dedicated to developing individuals into \"persons-for-others\" through rigorous academics, ethical standards, and community involvement, particularly in Mindanao. It offers a wide array of undergraduate and graduate programs across five schools: Arts and Sciences, Business and Governance, Engineering and Architecture, Education, and Nursing. With a strong tradition of quality education, Ateneo de Davao University aims to produce competent, compassionate, and culturally sensitive leaders."
        self.body_label = tk.Label(text_frame, text=about_text, font=("Montserrat", 15), fg="white", bg=DARK_BLUE, justify="left", wraplength=800)
        self.body_label.pack(pady=(10, 30), fill="x")
        self.bind("<Configure>", self.resize_elements)
        self.footer_widget = FooterBlue(self, controller); self.footer_widget.pack(fill="x", side="bottom")

    def resize_elements(self, event=None):
        width = self.winfo_width()
        if self.ccfc_img_pil:
            img_orig_w, img_orig_h = self.ccfc_img_pil.size
            if width <= 1 : return
            if img_orig_w > 0: canvas_height = int(width * (img_orig_h / img_orig_w))
            else: canvas_height = 250
            if canvas_height > 0:
                 try:
                     resized_img = self.ccfc_img_pil.resize((width, canvas_height), Image.LANCZOS)
                     self.canvas.image_tk = ImageTk.PhotoImage(resized_img)
                     self.canvas.config(height=canvas_height); self.canvas.delete("all")
                     self.canvas.create_image(0, 0, anchor="nw", image=self.canvas.image_tk)
                 except Exception as e: print(f"Error resizing/placing about us image: {e}")
        text_frame_width = width - 100; self.body_label.config(wraplength=max(200, text_frame_width))