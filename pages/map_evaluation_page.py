import tkinter as tk
from PIL import Image, ImageTk
import os
import csv
from datetime import datetime

# Local imports
from app_config import BG_COLOR, DARK_BLUE
from ui_utils import load_image
from ui_components import FooterWhite

# Get script directory (safe for CSV saving)
script_dir = os.path.dirname(os.path.abspath(__file__))


class MapEvaluationPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller

        # ===== Header =====
        header = tk.Frame(self, bg=DARK_BLUE, height=90)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Campus Visit Feedback",
            font=("Montserrat", 28, "bold"),
            bg=DARK_BLUE,
            fg="white"
        ).pack(pady=25)

        # ===== Main Content =====
        content = tk.Frame(self, bg=BG_COLOR)
        content.pack(expand=True)

        tk.Label(
            content,
            text="Greetings!",
            font=("Montserrat", 26, "bold"),
            fg=DARK_BLUE,
            bg=BG_COLOR
        ).pack(pady=(30, 10))

        tk.Label(
            content,
            text="Generally, how was your visit to our campus?",
            font=("Montserrat", 20),
            bg=BG_COLOR
        ).pack()

        tk.Label(
            content,
            text=(
                "Your feedback helps us improve our services.\n"
                "Thank you for being part of the Ateneo community!"
            ),
            font=("Montserrat", 14),
            fg="gray",
            bg=BG_COLOR,
            justify="center"
        ).pack(pady=(15, 30))

        # ===== Ratings =====
        ratings = [
            ("Excellent", "excellent.png", "#4CAF50"),
            ("Very Good", "very_good.png", "#8BC34A"),
            ("Good", "good.png", "#FFC107"),
            ("Poor", "poor.png", "#FF9800"),
            ("Very Poor", "very_poor.png", "#F44336"),
        ]

        btn_frame = tk.Frame(content, bg=BG_COLOR)
        btn_frame.pack()

        self.img_refs = []  

        for label, img_file, color in ratings:
            img = load_image(img_file, (120, 120)).resize((200, 200))
            img_tk = ImageTk.PhotoImage(img)
            self.img_refs.append(img_tk)

            wrapper = tk.Frame(btn_frame, bg=BG_COLOR)
            wrapper.pack(side="left", padx=18)

            btn = tk.Button(
                wrapper,
                image=img_tk,
                bg="white",
                activebackground=color,
                bd=2,
                relief="solid",
                command=lambda r=label: self.submit_rating(r)
            )
            btn.pack()

            tk.Label(
                wrapper,
                text=label,
                font=("Montserrat", 12, "bold"),
                bg=BG_COLOR
            ).pack(pady=6)

        # ===== Footer =====
        self.footer_widget = FooterWhite(self, controller)
        self.footer_widget.pack(side="bottom", fill="x")

   
    def submit_rating(self, rating):
        self.save_rating(rating)
        self.show_thank_you_popup(rating)

    def show_thank_you_popup(self, rating):
        overlay = tk.Frame(self, bg=DARK_BLUE)
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        popup = tk.Frame(
            overlay,
            bg=DARK_BLUE,
            highlightbackground="white",
            highlightthickness=2
        )
        popup.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            popup,
            text="THANK YOU!",
            font=("Montserrat", 48, "bold"),
            fg="white",
            bg=DARK_BLUE
        ).pack(pady=(50, 20), padx=80)

        tk.Label(
            popup,
            text="You rated your visit as",
            font=("Montserrat", 24),
            fg="white",
            bg=DARK_BLUE
        ).pack(pady=10)

        tk.Label(
            popup,
            text=rating.upper(),
            font=("Montserrat", 36, "bold"),
            fg="#FFD700",
            bg=DARK_BLUE
        ).pack(pady=(10, 30))

        tk.Button(
            popup,
            text="OK",
            font=("Montserrat", 22, "bold"),
            bg="white",
            fg=DARK_BLUE,
            width=10,
            height=2,
            relief="flat",
            command=overlay.destroy
        ).pack(pady=(20, 50))

    def save_rating(self, rating):
        try:
            file_path = os.path.join(script_dir, "campus_feedback.csv")
            file_exists = os.path.isfile(file_path)

            with open(file_path, mode="a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(["timestamp", "rating"])

                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                writer.writerow([timestamp, rating])

        except Exception as e:
            print(f"[FEEDBACK CSV ERROR] {e}")
