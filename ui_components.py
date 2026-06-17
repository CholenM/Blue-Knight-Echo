import tkinter as tk
import customtkinter as ctk
from PIL import ImageTk
from app_config import DARK_BLUE, BG_COLOR, PRESSED_COLOR_GREY
from ui_utils import load_image

def Header(root, controller=None):
    header = tk.Frame(root, bg=DARK_BLUE, height=100)
    header.columnconfigure((0, 1, 2, 3, 4), weight=1)
    header.rowconfigure(0, weight=1)
    addu_logo_pil = load_image("Addu Logo Transparent.png", (80, 80)).resize((80, 80))
    header.logo_tk = ImageTk.PhotoImage(addu_logo_pil)
    main_btn = tk.Button(header, image=header.logo_tk, bg=DARK_BLUE, activebackground="white", borderwidth=0, command=lambda: controller.show_frame("HomePage") if controller else None)
    main_btn.grid(column=0, row=0, sticky='news')
    buttons = [("Courses Offered", "CoursesOfferedPage"), ("Enrollment", "EnrollmentPage"), ("About Us", "AboutUsPage"), ("University Map", "MapPage"),("Evaluation","MapEvaluationPage")]
    for i, (text, page_name) in enumerate(buttons, start=1):
        btn = tk.Button(header, text=text, font=("Montserrat", 20), bg=DARK_BLUE, fg="white", activebackground="white", activeforeground=DARK_BLUE, command=lambda p=page_name: controller.show_frame(p) if controller else None)
        btn.grid(column=i, row=0, sticky="news")
    header.pack(fill="x", side='top')

def FooterBlue(parent_frame, controller=None):
    footer = tk.Frame(parent_frame, bg=DARK_BLUE, height=10)
    footer.columnconfigure((0, 1, 2, 3), weight=1)
    img_phone_pil = load_image('PhoneWhite.png', (20, 20)); img_email_pil = load_image('MailWhite.png', (20, 20))
    img_bot_pil = load_image('Icon_bot_blue.png', (25, 25)); img_line_pil = load_image('LineWhite.png', (10, 10))
    footer.img_phone_tk = ImageTk.PhotoImage(img_phone_pil); footer.img_email_tk = ImageTk.PhotoImage(img_email_pil)
    footer.img_line_tk = ImageTk.PhotoImage(img_line_pil); footer.img_bot_ctk = ctk.CTkImage(light_image=img_bot_pil, dark_image=img_bot_pil, size=(25, 25))
    tk.Label(footer, image=footer.img_line_tk, bg=DARK_BLUE).grid(row=0, column=0, columnspan=4, sticky='ew', pady=(5, 5))
    contact_frame = tk.Frame(footer, bg=DARK_BLUE); contact_frame.grid(row=1, column=0, columnspan=4, sticky='ew', padx=20, pady=5)
    contact_frame.columnconfigure((0, 1, 2, 3), weight=1)
    tk.Label(contact_frame, text="Contact Information:", font=("Montserrat", 15, "bold"), bg=DARK_BLUE, fg="white").grid(row=0, column=0, sticky='w')
    tk.Label(contact_frame, image=footer.img_phone_tk, compound=tk.LEFT, text=" Tel +63 (82) 221.2411", font=("Montserrat", 15), bg=DARK_BLUE, fg="white").grid(row=0, column=1, sticky='w')
    tk.Label(contact_frame, image=footer.img_email_tk, compound=tk.LEFT, text=" contactus@addu.edu.ph", font=("Montserrat", 15), bg=DARK_BLUE, fg="white").grid(row=0, column=2, sticky='w')
    ai_teneo_button = ctk.CTkButton(master=contact_frame, image=footer.img_bot_ctk, compound=tk.LEFT, text=" AI-Teneo ", font=("Montserrat", 15, 'bold'), text_color=DARK_BLUE, fg_color='white', hover_color='#C4DAE5', bg_color=DARK_BLUE, corner_radius=15, command=lambda: controller.show_frame("ChatPage") if controller else None)
    ai_teneo_button.grid(row=0, column=3, sticky='e', padx=(0, 20))
    def on_press_aiteneo(event): ai_teneo_button.configure(fg_color=PRESSED_COLOR_GREY)
    def on_release_aiteneo(event): ai_teneo_button.configure(fg_color='white')
    ai_teneo_button.bind("<ButtonPress-1>", on_press_aiteneo); ai_teneo_button.bind("<ButtonRelease-1>", on_release_aiteneo)
    return footer

def FooterWhite(parent_frame, controller=None):
    footer = tk.Frame(parent_frame, bg=BG_COLOR, height=10)
    footer.columnconfigure((0, 1, 2, 3), weight=1)
    img_phone_pil = load_image('PhoneBlue.png', (20, 20)); img_email_pil = load_image('MailBlue.png', (20, 20))
    img_bot_white_pil = load_image('Icon_bot_white.png', (25, 25)); img_line_blue_pil = load_image('LineBlue.png', (10, 10))
    footer.img_phone_tk = ImageTk.PhotoImage(img_phone_pil); footer.img_email_tk = ImageTk.PhotoImage(img_email_pil)
    footer.img_line_tk = ImageTk.PhotoImage(img_line_blue_pil); footer.img_bot_ctk = ctk.CTkImage(light_image=img_bot_white_pil, dark_image=img_bot_white_pil, size=(20, 20))
    tk.Label(footer, image=footer.img_line_tk, bg=BG_COLOR).grid(row=0, column=0, columnspan=4, sticky='ew', pady=(5, 5))
    contact_frame = tk.Frame(footer, bg=BG_COLOR); contact_frame.grid(row=1, column=0, columnspan=4, sticky='ew', padx=20, pady=5)
    contact_frame.columnconfigure((0, 1, 2, 3), weight=1)
    tk.Label(contact_frame, text="Contact Information:", font=("Montserrat", 15, "bold"), bg=BG_COLOR, fg=DARK_BLUE).grid(row=0, column=0, sticky='w')
    tk.Label(contact_frame, image=footer.img_phone_tk, compound=tk.LEFT, text=" Tel +63 (82) 221.2411", font=("Montserrat", 15), bg=BG_COLOR, fg=DARK_BLUE).grid(row=0, column=1, sticky='w')
    tk.Label(contact_frame, image=footer.img_email_tk, compound=tk.LEFT, text=" contactus@addu.edu.ph", font=("Montserrat", 15), bg=BG_COLOR, fg=DARK_BLUE).grid(row=0, column=2, sticky='w')
    ai_teneo_button = ctk.CTkButton(master=contact_frame, image=footer.img_bot_ctk, compound=tk.LEFT, text=" AI-Teneo ", font=("Montserrat", 15, 'bold'), text_color="white", fg_color=DARK_BLUE, hover_color="#1a1a7a", bg_color=BG_COLOR, corner_radius=15, command=lambda: controller.show_frame("ChatPage") if controller else None)
    ai_teneo_button.grid(row=0, column=3, sticky='e', padx=(0, 20))
    return footer