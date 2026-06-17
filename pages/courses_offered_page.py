import tkinter as tk
from tkinter import ttk, Canvas, Frame, messagebox
import customtkinter as ctk
import os
import sqlite3

# Local imports
from app_config import (BG_COLOR, DARK_BLUE, db_dir, GREY_LIGHT, 
                        GREY_DARK, ODD_ROW_COLOR, EVEN_ROW_COLOR)
from ui_components import FooterWhite

class CoursesOfferedPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG_COLOR)
        self.controller = controller
        self.schools = [
            ["School of \nEngineering and Architecture", ["1. BS Aerospace Engineering", "2. BS Architecture", "3. BS Chemical Engineering", "4. BS Civil Engineering", "5. BS Computer Engineering", "6. BS Electrical Engineering", "7. BS Electronics Engineering", "8. BS Industrial Engineering", "9. BS Mechanical Engineering", "10. BS Robotics Engineering"]],
            ["School of Arts and Sciences", ["1. BA Anthropology - ACADRES", "2. BA Anthropology - COMDEV", "3. BA Anthropology - IPED", "4. BA Anthropology - MEDANTH", "5. BA Anthropology - PRELAW", "6. BA Communication", "7. BA Development Studies", "8. BA Economics", "9. BA English Language", "10. BA Interdisciplinary Studies - Lang & Lit", "11. BA Interdisciplinary Studies - Media & Biz", "12. BA Interdisciplinary Studies - Media & Philo", "13. BA Interdisciplinary Studies - Media & Tech", "14. BA Interdisciplinary Studies - Philo & Theo", "15. BA Interdisciplinary Studies - American Studies", "16. BA Interdisciplinary Studies - Asian Studies", "17. BA Interdisciplinary Studies - Islamic Studies", "18. BA Philosophy", "19. BA Political Studies", "20. BA Psychology", "21. BA Sociology", "22. BS Biology - Genbio ", "23. BS Biology - MEDBIO", "24. BS Chemistry", "25. BS Computer Science", "26. BS Data Science", "27. BS Environmental Science", "28. BS Information System", "29. BS Information Technology", "30. BS Mathematics", "31. BS Social Work"]],
            ["School of \nBusiness and Governance", ["1. B Public Management", "2. BS Accountancy", "3. BS Management", "4. BS Business Management", "5. BS Entrepreneurship", "6. BS Entrepreneurship - Agri-Business", "7. BS Finance", "8. BS HR Dev & Management", "9. BS Marketing"]],
            ["School of Education", ["1. B Early Childhood Education", "2. B Elementary Education", "3. B Secondary Education - English", "4. B Secondary Education - Mathematics", "5. B Secondary Education - Science", "6. B Secondary Education - Social Studies"]],
            ["School of Nursing", ["1. BS Nursing"]]
        ]
        self.engineering_db_map = { "BS Aerospace Engineering": "aerospace_curriculum.db", "BS Architecture": "addu_architecture_curriculum.sqlite", "BS Chemical Engineering": "chemical_engineering_curriculum.db", "BS Civil Engineering": "civil_engineering_curriculum.db", "BS Computer Engineering": "computer_engineering_curriculum.db", "BS Electrical Engineering": "electrical_engineering_curriculum.db", "BS Electronics Engineering": "electronics_engineering_curriculum.db", "BS Industrial Engineering": "industrial_engineering_curriculum.db", "BS Mechanical Engineering": "mechanical_engineering_curriculum.db", "BS Robotics Engineering": "robotics_engineering_curriculum.db"}
        self.current_view_content = None; self.active_scrollable_canvas = None; self.scroll_mouse_bindings = {}; self.current_school_context = None
        created_footer = FooterWhite(self, controller); created_footer.pack(side="bottom", fill="x"); self.page_footer_frame = created_footer

    def clear_page_content(self):
        if self.active_scrollable_canvas:
            for event_seq in ["<MouseWheel>", "<Button-4>", "<Button-5>"]:
                binding_id = self.scroll_mouse_bindings.get(event_seq)
                if binding_id and self.active_scrollable_canvas.winfo_exists():
                    try: self.active_scrollable_canvas.unbind(event_seq, binding_id)
                    except tk.TclError: pass
            self.active_scrollable_canvas = None; self.scroll_mouse_bindings = {}
        if self.current_view_content and self.current_view_content.winfo_exists(): self.current_view_content.destroy()
        self.current_view_content = None
        if self.page_footer_frame and self.page_footer_frame.winfo_exists():
            self.page_footer_frame.pack_forget(); self.page_footer_frame.pack(side="bottom", fill="x")

    def _apply_mousewheel_bindings_to_canvas_and_children(self, widgets_to_bind, target_canvas):
        self.scroll_mouse_bindings = {}
        def _on_mousewheel_event(event):
            if not target_canvas.winfo_exists(): return
            scroll_delta = 0
            if event.num == 4: scroll_delta = -1
            elif event.num == 5: scroll_delta = 1
            elif hasattr(event, 'delta') and event.delta != 0: scroll_delta = -1 * int(event.delta / 120)
            if scroll_delta: target_canvas.yview_scroll(scroll_delta, "units")
        for widget in widgets_to_bind:
            if widget.winfo_exists():
                try:
                    mw_id = widget.bind("<MouseWheel>", _on_mousewheel_event, add='+'); b4_id = widget.bind("<Button-4>", _on_mousewheel_event, add='+'); b5_id = widget.bind("<Button-5>", _on_mousewheel_event, add='+')
                    if widget is target_canvas: self.scroll_mouse_bindings = {"<MouseWheel>": mw_id, "<Button-4>": b4_id, "<Button-5>": b5_id}
                except tk.TclError as e: print(f"Warning: Could not bind mousewheel to {widget}: {e}")

    def show_main_menu(self):
        self.clear_page_content(); self.current_school_context = None
        main_menu_container = tk.Frame(self, bg=BG_COLOR); main_menu_container.pack(side="top", fill="both", expand=True, padx=50, pady=20); self.current_view_content = main_menu_container
        title = tk.Label(main_menu_container, text="Courses Offered", bg=BG_COLOR, fg=DARK_BLUE, font=("Montserrat", 40, 'bold')); title.grid(row=0, column=0, columnspan=6, pady=(10, 30))
        for i in range(6): main_menu_container.columnconfigure(i, weight=1)
        main_menu_container.rowconfigure(1, weight=1); main_menu_container.rowconfigure(2, weight=1)
        button_style = {"font": ("Montserrat", 15, "bold"), "bg": DARK_BLUE, "fg": BG_COLOR, "activebackground":"#C4DAE5", "activeforeground":DARK_BLUE, "width": 30, "height": 5, "anchor":"center", "relief":"flat", "borderwidth":0}
        school_buttons_data = [(self.schools[0], 1, 0, 2), (self.schools[1], 1, 2, 2), (self.schools[2], 1, 4, 2), (self.schools[3], 2, 1, 2), (self.schools[4], 2, 3, 2)]
        for school_item_data, r, c, cs in school_buttons_data:
            btn = tk.Button(main_menu_container, text=school_item_data[0], command=lambda s_data=school_item_data: self.show_school_courses(s_data), **button_style)
            btn.grid(row=r, column=c, columnspan=cs, padx=20, pady=30, sticky="nsew")

    def show_school_courses(self, school_item_data):
        self.clear_page_content(); self.current_school_context = school_item_data; is_engineering = (school_item_data[0] == self.schools[0][0])
        school_courses_container = Frame(self, bg=BG_COLOR); school_courses_container.pack(side="top", fill=tk.BOTH, expand=True); self.current_view_content = school_courses_container
        list_wrapper = Frame(school_courses_container, bg=BG_COLOR); list_wrapper.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0,10))
        courses_canvas = Canvas(list_wrapper, bg=BG_COLOR, highlightthickness=0); self.active_scrollable_canvas = courses_canvas
        courses_scrollbar = ttk.Scrollbar(list_wrapper, orient=tk.VERTICAL, command=courses_canvas.yview)
        courses_canvas.configure(yscrollcommand=courses_scrollbar.set); courses_scrollbar.pack(side=tk.RIGHT, fill=tk.Y); courses_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=1)
        courses_inner_frame = Frame(courses_canvas, bg=BG_COLOR); courses_inner_frame_id = courses_canvas.create_window((0,0), window=courses_inner_frame, anchor="nw")
        def _on_inner_frame_configure(event): courses_canvas.configure(scrollregion=courses_canvas.bbox("all"))
        courses_inner_frame.bind("<Configure>", _on_inner_frame_configure)
        def _on_canvas_configure(event): courses_canvas.itemconfig(courses_inner_frame_id, width=event.width)
        courses_canvas.bind("<Configure>", _on_canvas_configure)
        widgets_to_scroll = [courses_canvas, courses_inner_frame]
        school_title_text = school_item_data[0].replace('\n', ' '); title_label = tk.Label(courses_inner_frame, text=school_title_text, bg=BG_COLOR, fg=DARK_BLUE, font=("Montserrat", 30, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(20, 30), padx=20, sticky="ew"); widgets_to_scroll.append(title_label)
        courses_inner_frame.columnconfigure(0, weight=1, uniform="course_col_uniform"); courses_inner_frame.columnconfigure(1, weight=1, uniform="course_col_uniform")
        course_button_style = {"font": ("Montserrat", 14), "fg_color": GREY_LIGHT, "text_color": DARK_BLUE, "hover": False, "corner_radius": 5, "height": 60, "anchor": "w", "border_width": 1, "border_color": GREY_DARK}
        start_row_idx = 1
        for idx, course_name_display in enumerate(school_item_data[1]):
            grid_r, grid_c = start_row_idx + (idx // 2), idx % 2
            button_txt = f"   {course_name_display}"
            actual_course_name = course_name_display.split(". ", 1)[-1]

            assigned_command = None
            has_db_file = False

            if is_engineering and actual_course_name in self.engineering_db_map:
                db_file = self.engineering_db_map[actual_course_name]
                if db_file and db_dir and os.path.exists(os.path.join(db_dir, db_file)):
                    has_db_file = True
                    assigned_command = lambda name=actual_course_name: self.show_course_curriculum(name)

            course_btn = ctk.CTkButton(courses_inner_frame, text=button_txt, command=assigned_command, **course_button_style)

            if is_engineering:
                if has_db_file:
                    def on_hover_enter(e, b=course_btn): b.configure(fg_color=DARK_BLUE, text_color="white")
                    def on_hover_leave(e, b=course_btn): b.configure(fg_color=GREY_LIGHT, text_color=DARK_BLUE)
                    course_btn.bind("<Enter>", on_hover_enter)
                    course_btn.bind("<Leave>", on_hover_leave)
                else:
                    course_btn.configure(state=tk.DISABLED, fg_color=GREY_DARK, text_color=GREY_LIGHT)
            else:
                def on_hover_enter(e, b=course_btn): b.configure(fg_color=DARK_BLUE, text_color="white")
                def on_hover_leave(e, b=course_btn): b.configure(fg_color=GREY_LIGHT, text_color=DARK_BLUE)
                course_btn.bind("<Enter>", on_hover_enter)
                course_btn.bind("<Leave>", on_hover_leave)

            course_btn.grid(row=grid_r, column=grid_c, sticky="ew", padx=(15 if grid_c == 0 else 7, 7 if grid_c == 0 else 15), pady=5)
            widgets_to_scroll.append(course_btn)

        back_btn_row = start_row_idx + (len(school_item_data[1]) + 1) // 2
        back_to_schools_btn = ctk.CTkButton(courses_inner_frame, text="← Back to Schools", font=("Montserrat", 14), fg_color=DARK_BLUE, text_color="white", hover_color="#1a1a7a", width=150, command=self.show_main_menu)
        back_to_schools_btn.grid(row=back_btn_row, column=0, columnspan=2, pady=(30,20)); widgets_to_scroll.append(back_to_schools_btn)
        self._apply_mousewheel_bindings_to_canvas_and_children(widgets_to_scroll, courses_canvas)
        self.after(50, lambda: courses_canvas.configure(scrollregion=courses_canvas.bbox("all")) if courses_canvas.winfo_exists() else None)

    def show_course_curriculum(self, course_core_name):
        self.clear_page_content(); db_file_name = self.engineering_db_map.get(course_core_name)
        if not db_file_name: messagebox.showwarning("Not Found", f"Database mapping missing for {course_core_name}.", parent=self.winfo_toplevel()); (self.show_school_courses(self.current_school_context) if self.current_school_context else self.show_main_menu()); return
        if not db_dir: messagebox.showerror("Error", "Database directory path not set.", parent=self.winfo_toplevel()); (self.show_school_courses(self.current_school_context) if self.current_school_context else self.show_main_menu()); return
        full_db_path = os.path.join(db_dir, db_file_name)
        if not os.path.exists(full_db_path): messagebox.showerror("Error", f"Database file not found: {db_file_name}", parent=self.winfo_toplevel()); (self.show_school_courses(self.current_school_context) if self.current_school_context else self.show_main_menu()); return
        curriculum_page_container = tk.Frame(self, bg=BG_COLOR); curriculum_page_container.pack(side="top", fill="both", expand=True); self.current_view_content = curriculum_page_container
        title_bar = tk.Frame(curriculum_page_container, bg=BG_COLOR); title_bar.pack(fill="x", pady=(10,5), padx=20)
        back_cmd = (lambda: self.show_school_courses(self.current_school_context)) if self.current_school_context else self.show_main_menu
        back_btn = ctk.CTkButton(title_bar, text="← Back", font=("Montserrat", 14), fg_color=DARK_BLUE, text_color="white", hover_color="#1a1a7a", width=100, command=back_cmd); back_btn.pack(side="left", padx=(0,20))
        page_title_label = tk.Label(title_bar, text=f"{course_core_name} Curriculum", font=("Montserrat", 24, "bold"), bg=BG_COLOR, fg=DARK_BLUE); page_title_label.pack(side="left", expand=True, fill="x")
        curriculum_display_area = tk.Frame(curriculum_page_container, bg=BG_COLOR); curriculum_display_area.pack(fill="both", expand=True, padx=20, pady=(5,20))
        self._render_curriculum_in_scrollable_frame(curriculum_display_area, full_db_path)

    def _render_curriculum_in_scrollable_frame(self, parent_frame_for_canvas, db_path):
        curriculum_canvas = tk.Canvas(parent_frame_for_canvas, bg=BG_COLOR, highlightthickness=0); self.active_scrollable_canvas = curriculum_canvas
        curriculum_scrollbar = ttk.Scrollbar(parent_frame_for_canvas, orient=tk.VERTICAL, command=curriculum_canvas.yview)
        curriculum_canvas.configure(yscrollcommand=curriculum_scrollbar.set); curriculum_scrollbar.pack(side=tk.RIGHT, fill=tk.Y); curriculum_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        curriculum_inner_content_frame = tk.Frame(curriculum_canvas, bg=BG_COLOR); curriculum_inner_frame_id = curriculum_canvas.create_window((0, 0), window=curriculum_inner_content_frame, anchor="nw")
        def _on_inner_content_configure(event): curriculum_canvas.configure(scrollregion=curriculum_canvas.bbox("all"))
        curriculum_inner_content_frame.bind("<Configure>", _on_inner_content_configure)
        def _on_curriculum_canvas_configure(event): curriculum_canvas.itemconfig(curriculum_inner_frame_id, width=event.width)
        curriculum_canvas.bind("<Configure>", _on_curriculum_canvas_configure)
        all_widgets_in_scroll_area = [curriculum_canvas, curriculum_inner_content_frame]; conn = None
        try:
            conn = sqlite3.connect(db_path); cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT YearLevel, Semester FROM Courses ORDER BY YearLevel, CASE Semester WHEN '1st' THEN 1 WHEN '2nd' THEN 2 WHEN 'Summer' THEN 3 ELSE 4 END;")
            year_semester_groups = cursor.fetchall()
            if not year_semester_groups: no_data_msg = tk.Label(curriculum_inner_content_frame, text="No curriculum data available.", font=("Montserrat", 16), bg=BG_COLOR, fg=GREY_DARK); no_data_msg.pack(pady=20); all_widgets_in_scroll_area.append(no_data_msg)
            for year_lvl_raw, sem_raw in year_semester_groups:
                year_number_str = "".join(filter(str.isdigit, str(year_lvl_raw))); year_display = f"Year {year_number_str}" if year_number_str else str(year_lvl_raw); sem_display = "Summer Semester" if sem_raw.lower() == "summer" else f"{sem_raw} Semester"; group_title_text = f"{year_display} - {sem_display}"
                header_lbl = tk.Label(curriculum_inner_content_frame, text=group_title_text, font=("Montserrat", 16, "bold"), bg=BG_COLOR, fg=DARK_BLUE, anchor="w"); header_lbl.pack(fill="x", pady=(15, 5), padx=10); all_widgets_in_scroll_area.append(header_lbl)
                cursor.execute("SELECT CourseCode, Description, PayUnits, CreditUnits FROM Courses WHERE YearLevel = ? AND Semester = ? ORDER BY CourseCode;", (year_lvl_raw, sem_raw)); courses = cursor.fetchall()
                if not courses: no_courses_msg = tk.Label(curriculum_inner_content_frame, text="No courses listed for this period.", font=("Montserrat", 10), bg=BG_COLOR, fg="grey", anchor="w"); no_courses_msg.pack(fill="x", padx=20, pady=(0,10)); all_widgets_in_scroll_area.append(no_courses_msg); continue
                tree_view_container = tk.Frame(curriculum_inner_content_frame, bg=BG_COLOR); tree_view_container.pack(fill="x", padx=10, pady=(0,10))
                courses_tree = ttk.Treeview(tree_view_container, style="Curriculum.Treeview", height=min(10, len(courses) +1)); courses_tree['columns'] = ("CourseCode", "Description", "PayUnits", "CreditUnits")
                courses_tree.column("#0", width=0, stretch=tk.NO); courses_tree.column("CourseCode", anchor=tk.W, width=120, minwidth=100); courses_tree.column("Description", anchor=tk.W, width=350, minwidth=250); courses_tree.column("PayUnits", anchor=tk.CENTER, width=80, minwidth=70); courses_tree.column("CreditUnits", anchor=tk.CENTER, width=80, minwidth=70)
                courses_tree.heading("CourseCode", text="Course Code", anchor=tk.W); courses_tree.heading("Description", text="Description", anchor=tk.W); courses_tree.heading("PayUnits", text="Pay Units", anchor=tk.CENTER); courses_tree.heading("CreditUnits", text="Credit Units", anchor=tk.CENTER)
                courses_tree.tag_configure('oddrow', background=ODD_ROW_COLOR, foreground='black'); courses_tree.tag_configure('evenrow', background=EVEN_ROW_COLOR, foreground='black')
                for i, course_data in enumerate(courses): courses_tree.insert(parent='', index='end', values=course_data, tags=('evenrow' if i % 2 == 0 else 'oddrow',))
                courses_tree.pack(fill="x", expand=True); all_widgets_in_scroll_area.extend([tree_view_container, courses_tree])
        except sqlite3.Error as e: messagebox.showerror("Database Error", f"Database operation failed:\n{e}", parent=self.winfo_toplevel())
        except Exception as e: messagebox.showerror("Unexpected Error", f"Could not display curriculum:\n{e}", parent=self.winfo_toplevel())
        finally:
            if conn: conn.close()
        self._apply_mousewheel_bindings_to_canvas_and_children(all_widgets_in_scroll_area, curriculum_canvas)
        s = ttk.Style(self)
        try: s.layout("Curriculum.Treeview")
        except tk.TclError: s.configure("Curriculum.Treeview.Heading", font=("Montserrat", 10, "bold")); s.configure("Curriculum.Treeview", font=("Montserrat", 9), rowheight=25); s.map("Curriculum.Treeview", background=[('selected', DARK_BLUE)], foreground=[('selected', 'white')])
        curriculum_inner_content_frame.update_idletasks(); curriculum_canvas.config(scrollregion=curriculum_canvas.bbox("all"))