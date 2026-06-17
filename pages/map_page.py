import tkinter as tk
from tkinter import ttk
import os
from pathlib import Path
import json
from PIL import Image, ImageTk

# Local imports
from ui_utils import wrap_to_lines
from app_config import image_dir  # <-- add this


def load_json(path):
    # Allow passing a filename like "addu_buildings.json" and resolve it
    # relative to the project root (OptimizedVersion/)
    p = Path(path)
    if not p.is_absolute():
        project_root = Path(__file__).resolve().parents[1]  # .../OptimizedVersion
        p = project_root / p

    with p.open("r", encoding="utf-8") as f:
        return json.load(f)

class MapPage(tk.Frame):
    def __init__(self, parent, controller=None, json_path=r"/home/pi/Desktop/January 31 - Refactored/OptimizedVersion/addu_buildings.json"):
        super().__init__(parent, bg="white")
        self.controller = controller

        data = load_json(json_path)

        # tolerant key lookup: try several variants of the top-level key
        possible_keys = [
            "Main Buildings of Ateneo de Davao University",
            "main_buildings_of_ateneo_de_davao_university",
            "main_buildings",
            "buildings",
            "MainBuildings"
        ]
        buildings_list = None
        for k in possible_keys:
            if k in data:
                buildings_list = data[k]
                break
        if buildings_list is None:
            # attempt to find first list value
            for v in data.values():
                if isinstance(v, list):
                    buildings_list = v
                    break
        self.buildings = buildings_list or []

        # Ensure uniform building dict keys and compute display name & filename
        def normalize_display(name):
            if not name: return ""
            words = name.split()
            return " ".join(w[:1].upper() + w[1:] if len(w)>0 else w for w in words)

        # Map "building name" -> actual image filename in Images/
        IMAGE_OVERRIDES = {
            "Community Center of The First Companions (CCFC)": "CCFC.jpg",
            "Community Center Of The First Companions (CCFC)": "CCFC.jpg",  # in case of capitalization differences
            "CCFC": "CCFC.jpg",
        }

        def filename_from_building(name):
            n = normalize_display(name).strip()
            return IMAGE_OVERRIDES.get(n, f"{n}.jpg")

        for b in self.buildings:
            raw_name = b.get("building") or b.get("building_name") or b.get("name") or ""
            b["_display_name"] = normalize_display(raw_name)
            b["_filename"] = filename_from_building(raw_name)

        self._img_cache = {}
        self._requested_bg = "main_bg.jpg"
        self.current_building_btn = None
        self.current_office_btn = None

        # ---------- DRAG CONTEXT ----------
        self._drag_ctx = {
            "start_y": None,
            "start_fraction": 0.0,
            "press_widget": None,
            "moved": False
        }
        self._DRAG_THRESHOLD = 6

        # Sidebar (left panel)
        sidebar_frame = tk.Frame(self, bg="#E6EEF5", width=350)
        sidebar_frame.pack(side="left", fill="y")
        self.sidebar_canvas = tk.Canvas(sidebar_frame, bg="#E6EEF5", highlightthickness=0, bd=0)
        self.sidebar_canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar = ttk.Scrollbar(sidebar_frame, orient="vertical", command=self.sidebar_canvas.yview)
        self.scrollbar.pack(side="right", fill="y")
        self.sidebar_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.side_container = tk.Frame(self.sidebar_canvas, bg="#E6EEF5")
        self.sidebar_window = self.sidebar_canvas.create_window((0,0), window=self.side_container, anchor="nw")
        self.side_container.bind("<Configure>", lambda e: self.sidebar_canvas.configure(scrollregion=self.sidebar_canvas.bbox("all")))
        self.sidebar_canvas.bind("<Configure>", lambda e: self.sidebar_canvas.itemconfig(self.sidebar_window, width=e.width))

        # Bind press/motion/release on canvas and container
        self.sidebar_canvas.bind("<ButtonPress-1>", self._on_press_canvas, add="+")
        self.sidebar_canvas.bind("<B1-Motion>", self._on_motion_canvas, add="+")
        self.sidebar_canvas.bind("<ButtonRelease-1>", self._on_release_canvas, add="+")
        self.side_container.bind("<ButtonPress-1>", self._on_press_canvas, add="+")
        self.side_container.bind("<B1-Motion>", self._on_motion_canvas, add="+")
        self.side_container.bind("<ButtonRelease-1>", self._on_release_canvas, add="+")

        # mouse wheel support
        self.sidebar_canvas.bind_all("<MouseWheel>", self._on_mousewheel, add="+")
        self.sidebar_canvas.bind_all("<Button-4>", self._on_mousewheel, add="+")
        self.sidebar_canvas.bind_all("<Button-5>", self._on_mousewheel, add="+")

        # Content (right panel)
        self.content = tk.Frame(self, bg="white")
        self.content.pack(side="right", fill="both", expand=True)

        self.bg_canvas = tk.Canvas(self.content, highlightthickness=0, bd=0, bg="white")
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)

        # Title
        self.title_strip = tk.Label(self.content, text="Ateneo de Davao University Map",
                                    bg="#002F6C", fg="white",
                                    font=("Montserrat", 22, "bold"), height=2)
        self.title_strip.pack(fill="x", pady=(0,10))

        # Home button
        self.home_btn = tk.Button(self.content, text="Home",
                                  command=self.show_main_page,
                                  bg="white", fg="black",
                                  font=("Montserrat", 14, "bold"),
                                  relief="flat", highlightthickness=0,
                                  width=12, height=2)
        self.home_btn.place(relx=0.95, rely=0.95, anchor="se")

        self.bg_canvas.bind("<Configure>", lambda e: self._redraw_background())
        self.show_main_page()

    def _resolve_image_path(self, filename: str) -> str:
        """Resolve image filenames to the Images/ folder (fallback to cwd)."""
        name = (filename or "").strip()
        if not name:
            return ""
        if os.path.isabs(name) and os.path.isfile(name):
            return name
        if image_dir:
            candidate = os.path.join(image_dir, name)
            if os.path.isfile(candidate):
                return candidate
            # tolerate missing extension in calls like "Bellarmine"
            candidate2 = candidate + ".jpg"
            if os.path.isfile(candidate2):
                return candidate2
        # fallback: old behavior
        if os.path.isfile(name):
            return name
        if os.path.isfile(name + ".jpg"):
            return name + ".jpg"
        return name  # will be caught by try/except in _redraw_background

    def _get_canvas_size(self):
        return (max(100, self.bg_canvas.winfo_width()), max(100, self.bg_canvas.winfo_height()))

    def set_background(self, filename):
        self._requested_bg = filename
        self._redraw_background()

    def _redraw_background(self):
        filename = self._requested_bg
        size = self._get_canvas_size()

        resolved = self._resolve_image_path(filename)
        key = (resolved, size[0], size[1])

        if key not in self._img_cache:
            try:
                img = Image.open(resolved).convert("RGBA")
                img = img.resize(size, Image.LANCZOS)
                self._img_cache[key] = ImageTk.PhotoImage(img)
            except Exception:
                self._img_cache[key] = ImageTk.PhotoImage(Image.new("RGBA", size, (200, 200, 200, 255)))

        img = self._img_cache[key]
        self.bg_canvas.delete("all")
        self.bg_canvas.create_image(0, 0, anchor="nw", image=img)
        self.bg_canvas._img = img


    def clear_sidebar(self):
        for w in self.side_container.winfo_children(): w.destroy()

    def show_main_page(self):
        self.set_background("main_bg.jpg")
        self.clear_sidebar()
        self.current_building_btn = None
        self.current_office_btn = None
        self.title_strip.configure(text="Ateneo de Davao University Map")
        for b in self.buildings:
            self.add_building_button(b, b.get("_display_name",""))

    def add_building_button(self, building, display_name):
        text = wrap_to_lines(display_name, max_chars=20, max_lines=3)
        btn = tk.Button(self.side_container, text=text,
                        bg="#002F6C", fg="white",
                        font=("Montserrat", 13, "bold"),
                        relief="flat", anchor="w", height=2)
        btn.building_data = building
        btn.is_building = True
        btn._display_name = building.get("_display_name","")
        btn._filename = building.get("_filename","")
        btn.configure(command=lambda b=building, bt=btn: self.toggle_building(b, bt))
        btn.bind("<ButtonPress-1>", self._on_press_widget, add="+")
        btn.bind("<B1-Motion>", self._on_motion_widget, add="+")
        btn.bind("<ButtonRelease-1>", self._on_release_widget, add="+")
        btn.pack(fill="x", pady=5, padx=10)

    def toggle_building(self, building, btn):
        if self.current_building_btn == btn:
            self.reset_button(btn)
            for child in list(self.side_container.winfo_children()):
                if getattr(child,"parent_building",None) == btn:
                    child.destroy()
            self.current_building_btn = None
            self.set_background("main_bg.jpg")
            self.title_strip.configure(text="Ateneo de Davao University Map")
            return

        if self.current_building_btn and self.current_building_btn != btn:
            self.reset_button(self.current_building_btn)
            for child in list(self.side_container.winfo_children()):
                if getattr(child,"parent_building",None) == self.current_building_btn:
                    child.destroy()

        self.current_building_btn = btn
        self.highlight_button(btn)

        filename_candidate = btn._filename or (btn._display_name + ".jpg")
        self.set_background(filename_candidate)
        self.title_strip.configure(text=building.get("building") or building.get("building_name") or btn._display_name)

        for office in building.get("offices", []):
            self.add_office_button(office, parent_building=btn)

    def add_office_button(self, office, parent_building=None):
        text = wrap_to_lines(office.get("name",""), max_chars=24, max_lines=3)
        btn = tk.Button(self.side_container, text=text,
                        bg="#00509E", fg="white",
                        font=("Montserrat", 11), relief="flat", anchor="w")
        btn.is_office = True
        btn.detail_widget = None
        btn.parent_building = parent_building
        btn.configure(command=lambda o=office, bt=btn: self.toggle_office(o, bt, parent_building))
        btn.bind("<ButtonPress-1>", self._on_press_widget, add="+")
        btn.bind("<B1-Motion>", self._on_motion_widget, add="+")
        btn.bind("<ButtonRelease-1>", self._on_release_widget, add="+")
        if parent_building and parent_building in self.side_container.winfo_children():
            btn.pack(fill="x", padx=20, pady=3, after=parent_building)
        else:
            btn.pack(fill="x", padx=20, pady=3)

    def toggle_office(self, office, btn, parent_building):
        if getattr(btn,"detail_widget",None):
            btn.detail_widget.destroy(); btn.detail_widget=None
            self.reset_button(btn); self.current_office_btn=None; return

        if self.current_office_btn and self.current_office_btn != btn:
            if getattr(self.current_office_btn, "parent_building", None) == parent_building:
                self.reset_button(self.current_office_btn)
                if getattr(self.current_office_btn,"detail_widget",None):
                    self.current_office_btn.detail_widget.destroy()
                self.current_office_btn.detail_widget=None

        self.highlight_button(btn); self.current_office_btn=btn
        funcs = office.get("function", office.get("functions", []))
        funcs = [funcs] if isinstance(funcs,str) else funcs
        details = "📍 " + str(office.get("location","Unknown")) + "\n\n" + "\n".join(f"- {f}" for f in funcs)
        lbl = tk.Label(self.side_container, text=details,
                       bg="white", fg="black",
                       font=("Montserrat", 10), anchor="w", justify="left")
        if btn in self.side_container.winfo_children():
            lbl.pack(fill="x", padx=30, pady=4, after=btn)
        else:
            lbl.pack(fill="x", padx=30, pady=4)
        lbl.is_detail=True; lbl.parent_building=parent_building
        btn.detail_widget=lbl

    def highlight_button(self, btn):
        btn.configure(bg="#FFD700", fg="black")

    def reset_button(self, btn):
        if getattr(btn,"is_office",False):
            btn.configure(bg="#00509E", fg="white")
        else:
            btn.configure(bg="#002F6C", fg="white")

    def _on_press_canvas(self, event):
        self._drag_ctx["start_y"] = event.y_root
        self._drag_ctx["start_fraction"] = self.sidebar_canvas.yview()[0]
        self._drag_ctx["press_widget"] = None
        self._drag_ctx["moved"] = False

    def _on_motion_canvas(self, event):
        if self._drag_ctx["start_y"] is None:
            return
        dy = event.y_root - self._drag_ctx["start_y"]
        if abs(dy) > self._DRAG_THRESHOLD:
            self._drag_ctx["moved"] = True
        ch = max(1, self.sidebar_canvas.winfo_height())
        new_fraction = self._drag_ctx["start_fraction"] - (dy / float(ch))
        new_fraction = max(0.0, min(1.0, new_fraction))
        self.sidebar_canvas.yview_moveto(new_fraction)

    def _on_release_canvas(self, event):
        self._drag_ctx["start_y"] = None
        self._drag_ctx["press_widget"] = None
        self._drag_ctx["moved"] = False

    def _on_press_widget(self, event):
        self._drag_ctx["start_y"] = event.y_root
        self._drag_ctx["start_fraction"] = self.sidebar_canvas.yview()[0]
        self._drag_ctx["press_widget"] = event.widget
        self._drag_ctx["moved"] = False

    def _on_motion_widget(self, event):
        if self._drag_ctx["start_y"] is None:
            return
        dy = event.y_root - self._drag_ctx["start_y"]
        if abs(dy) > self._DRAG_THRESHOLD:
            self._drag_ctx["moved"] = True
        ch = max(1, self.sidebar_canvas.winfo_height())
        new_fraction = self._drag_ctx["start_fraction"] - (dy / float(ch))
        new_fraction = max(0.0, min(1.0, new_fraction))
        self.sidebar_canvas.yview_moveto(new_fraction)

    def _on_release_widget(self, event):
        was_drag = self._drag_ctx.get("moved", False)
        self._drag_ctx["start_y"] = None
        self._drag_ctx["press_widget"] = None
        self._drag_ctx["moved"] = False
        if was_drag:
            return "break"

    def _on_mousewheel(self, event):
        if event.num == 4 or getattr(event, "delta", 0) > 0:
            self.sidebar_canvas.yview_scroll(-1, "units")
        elif event.num == 5 or getattr(event, "delta", 0) < 0:
            self.sidebar_canvas.yview_scroll(1, "units")