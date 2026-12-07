"""
RigLab - PC hardware learning and assembly studio.
Run: python rig_lab.py

Learn what each computer part does, then assemble a PC graphically: pick a part, drop it on
the highlighted slot, and the app checks compatibility, power and boot-readiness for you.
"""
import json
import os
import random
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from PIL import Image, ImageTk

import drawing as D
import engine as E
from logo import make_logo
from parts_data import (CATEGORIES, CAT_LABEL, PARTS, PARTS_BY_ID, SLOT_NAMES, GUIDE_STEPS, LEARN,
                        GLOSSARY, QUIZ, QUICK_BUILDS, INSTALL_TIPS, spec_lines)

APP = "RigLab"
BG = "#11131b"
PANEL = "#1b1e29"
CARD = "#252a38"
LINE = "#343a4b"
TEXT = "#edf0fa"
MUTED = "#9299ad"
ACCENT = "#7c5cff"
ACCENT_H = "#9a83ff"
OK, WARN, ERR, INFO = "#3ddc97", "#ffc857", "#ff5d73", "#7fb4ff"
CANVAS_BG = "#151822"
FONT = "Segoe UI"

GUIDE_CAT = {"mobo": "mobo", "cpu": "cpu", "ram": "ram", "m2": "storage", "cooler": "cooler",
             "case": "case", "psu": "psu", "gpu": "gpu", "sata": "storage"}


class RigLab(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("RigLab - PC Hardware Learning & Assembly Studio")
        self.geometry("1500x920")
        self.minsize(1180, 700)
        self.configure(bg=BG)
        try:
            self._icon_img = ImageTk.PhotoImage(make_logo(64))
            self.iconphoto(True, self._icon_img)
        except Exception:
            pass

        # ---- state
        self.build = E.Build()
        self.armed = None
        self.hover = None
        self.sel_slot = None
        self.undo_stack, self.redo_stack = [], []
        self.running = False
        self.t0 = time.time()
        self.t = 0.0
        self.flashes = {}
        self.toast = None
        self.zoom = 1.0
        self.view_t = (1.0, 0.0, 0.0)
        self.drag = None
        self.ghost = None
        self.post_win = None
        self.view_name = "build"
        self.labels_on = tk.BooleanVar(value=True)
        self.cables_on = tk.BooleanVar(value=True)
        self.guide_on = tk.BooleanVar(value=True)
        self.guide_idx = 0
        self.prep_done = False
        self.cables_done = False
        self.name_var = tk.StringVar(value="My first PC")
        self._after_adv = None

        self._style()
        self._build_topbar()
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True)
        self.status = tk.Label(self, text="Ready  -  choose a motherboard to begin", bg=PANEL, fg=MUTED,
                               anchor="w", padx=12, pady=6, font=(FONT, 9))
        self.status.pack(side="bottom", fill="x")
        self.v_build = self._build_view()
        self.v_learn = self._learn_view()
        self.v_quiz = self._quiz_view()
        self._bind_keys()
        self.show_view("build")
        self.refresh_all()
        self.after(50, self._tick)

    # ================================================================ styling / chrome
    def _style(self):
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except Exception:
            pass
        st.configure("Treeview", background=BG, fieldbackground=BG, foreground=TEXT, rowheight=25,
                     borderwidth=0, font=(FONT, 9))
        st.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "white")])
        st.configure("Vertical.TScrollbar", background=CARD, troughcolor=PANEL, bordercolor=PANEL,
                     arrowcolor=MUTED, lightcolor=CARD, darkcolor=CARD)

    def _btn(self, parent, text, cmd, bg=CARD, fg=TEXT, **kw):
        return tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, relief="flat", bd=0,
                         activebackground=ACCENT, activeforeground="white", padx=kw.pop("padx", 9),
                         pady=kw.pop("pady", 6), font=kw.pop("font", (FONT, 8)), cursor="hand2", highlightthickness=0, **kw)

    def _section(self, parent, text, pady=(12, 6)):
        tk.Label(parent, text=text, bg=PANEL, fg=MUTED, font=(FONT, 8, "bold")).pack(anchor="w", padx=14, pady=pady)

    def _build_topbar(self):
        top = tk.Frame(self, bg=PANEL)
        top.pack(side="top", fill="x")
        brand = tk.Frame(top, bg=PANEL)
        brand.pack(side="left", padx=15, pady=9)
        try:
            self._logo_img = ImageTk.PhotoImage(make_logo(44))
            tk.Label(brand, image=self._logo_img, bg=PANEL, bd=0).pack(side="left")
        except Exception:
            pass
        title = tk.Frame(brand, bg=PANEL)
        title.pack(side="left", padx=9)
        tk.Label(title, text="RigLab", bg=PANEL, fg=TEXT, font=(FONT, 14, "bold")).pack(anchor="w")
        tk.Label(title, text="PC HARDWARE LEARNING & ASSEMBLY STUDIO", bg=PANEL, fg=MUTED,
                 font=(FONT, 7, "bold")).pack(anchor="w")
        self._tb_group(top, "PROJECT", [("New", self.new_project), ("Open", self.open_project),
                                        ("Save", self.save_project), ("Export PNG", self.export_png),
                                        ("Parts list", self.export_list)])
        self._tb_group(top, "EDIT", [("Undo", self.undo), ("Redo", self.redo),
                                     ("Remove", self.remove_selected), ("Clear", self.clear_build)])
        f = tk.Frame(top, bg=PANEL)
        f.pack(side="left", padx=5, pady=5)
        tk.Label(f, text="VIEW", bg=PANEL, fg=MUTED, font=(FONT, 7, "bold")).pack()
        r = tk.Frame(f, bg=PANEL)
        r.pack()
        for txt, var in (("Labels", self.labels_on), ("Cables", self.cables_on)):
            tk.Checkbutton(r, text=txt, variable=var, command=self._draw, indicatoron=False, bg=CARD,
                           fg=TEXT, selectcolor=ACCENT, activebackground=ACCENT, relief="flat", padx=9,
                           pady=6, font=(FONT, 8), cursor="hand2").pack(side="left", padx=2)
        self._btn(r, "Zoom +", lambda: self.set_zoom(1.15)).pack(side="left", padx=2)
        self._btn(r, "Zoom -", lambda: self.set_zoom(1 / 1.15)).pack(side="left", padx=2)
        self._btn(r, "Fit", lambda: self.set_zoom(None)).pack(side="left", padx=2)
        # view tabs on the right
        tabs = tk.Frame(top, bg=PANEL)
        tabs.pack(side="right", padx=14)
        self.tab_btns = {}
        for key, label in (("build", "BUILD"), ("learn", "LEARN"), ("quiz", "QUIZ")):
            b = tk.Button(tabs, text=label, command=lambda k=key: self.show_view(k), relief="flat", bd=0,
                          padx=18, pady=10, bg=PANEL, fg=TEXT, activebackground=ACCENT,
                          activeforeground="white", font=(FONT, 10, "bold"), cursor="hand2")
            b.pack(side="left", padx=2)
            self.tab_btns[key] = b

    def _tb_group(self, parent, label, actions):
        f = tk.Frame(parent, bg=PANEL)
        f.pack(side="left", padx=5, pady=5)
        tk.Label(f, text=label, bg=PANEL, fg=MUTED, font=(FONT, 7, "bold")).pack()
        r = tk.Frame(f, bg=PANEL)
        r.pack()
        for name, fn in actions:
            self._btn(r, name, fn).pack(side="left", padx=2)

    def show_view(self, name):
        self.view_name = name
        for v in (self.v_build, self.v_learn, self.v_quiz):
            v.pack_forget()
        {"build": self.v_build, "learn": self.v_learn, "quiz": self.v_quiz}[name].pack(fill="both", expand=True)
        for k, b in self.tab_btns.items():
            b.configure(bg=ACCENT if k == name else PANEL)
        if name == "build":
            self._draw()
        elif name == "learn":
            self.after(30, self._learn_redraw)

    def _bind_keys(self):
        self.bind("<Control-z>", lambda e: self.undo())
        self.bind("<Control-y>", lambda e: self.redo())
        self.bind("<Control-s>", lambda e: self.save_project())
        self.bind("<Delete>", lambda e: self.remove_selected())
        self.bind("<Escape>", lambda e: self.disarm())

    def say(self, text, color=MUTED):
        self.status.configure(text=text, fg=color)

    def notify(self, text, color=OK, secs=4.0):
        self.toast = (text, color, time.time() + secs)
        self.say(text, color)
        self._draw()

    # ================================================================ BUILD view
    def _build_view(self):
        v = tk.Frame(self.body, bg=BG)
        # ---------------- left: library
        left = tk.Frame(v, bg=PANEL, width=310)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        self._section(left, "PARTS LIBRARY  -  click or drag a part", (14, 6))
        tf = tk.Frame(left, bg=PANEL)
        tf.pack(fill="both", expand=True, padx=8)
        self.tree = ttk.Treeview(tf, show="tree", selectmode="browse")
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        for key, label in CATEGORIES:
            self.tree.insert("", "end", iid=f"cat:{key}", text=f"  {label}", open=False)
            for p in PARTS:
                if p["cat"] == key:
                    self.tree.insert(f"cat:{key}", "end", iid=p["id"], text=f"{p['name']}")
        self.tree.bind("<ButtonPress-1>", self._tree_press)
        self.tree.bind("<B1-Motion>", self._tree_motion)
        self.tree.bind("<ButtonRelease-1>", self._tree_release)

        self._section(left, "QUICK START BUILDS")
        for name, slots in QUICK_BUILDS:
            tk.Button(left, text=name, command=lambda s=slots, n=name: self.load_quick(n, s), anchor="w",
                      relief="flat", bg=PANEL, fg=TEXT, activebackground=CARD, activeforeground=TEXT,
                      padx=14, pady=4, font=(FONT, 9), cursor="hand2", highlightthickness=0).pack(fill="x", padx=8)
        self._section(left, "PART INSPECTOR")
        itf = tk.Frame(left, bg=PANEL)
        itf.pack(fill="both", expand=True, padx=8, pady=(0, 10))
        self.info = tk.Text(itf, bg=BG, fg=TEXT, relief="flat", bd=0, wrap="word", height=11,
                            font=(FONT, 9), padx=10, pady=8, highlightthickness=0, cursor="arrow")
        self.info.pack(fill="both", expand=True)
        self._text_tags(self.info)

        # ---------------- right: guide, checks, stats
        right = tk.Frame(v, bg=PANEL, width=330)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        self._build_guide_card(right)
        self._section(right, "BUILD CHECKS", (8, 4))
        cf = tk.Frame(right, bg=PANEL)
        cf.pack(fill="both", expand=True, padx=8)
        self.checks = tk.Text(cf, bg=BG, fg=TEXT, relief="flat", bd=0, wrap="word", height=7,
                              font=(FONT, 9), padx=8, pady=6, highlightthickness=0, cursor="arrow")
        self.checks.pack(fill="both", expand=True)
        self._text_tags(self.checks)
        self.stats = tk.Label(right, text="", bg=PANEL, fg=TEXT, justify="left", anchor="w", font=(FONT, 9),
                              wraplength=300)
        self.stats.pack(fill="x", padx=14, pady=(8, 2))
        row = tk.Frame(right, bg=PANEL)
        row.pack(fill="x", padx=12, pady=(2, 4))
        tk.Label(row, text="Build name", bg=PANEL, fg=MUTED, font=(FONT, 8)).pack(side="left")
        tk.Entry(row, textvariable=self.name_var, bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat",
                 font=(FONT, 9)).pack(side="left", fill="x", expand=True, padx=(8, 0), ipady=4)
        self.power_btn = tk.Button(right, text="POWER ON", command=self.toggle_power, bg=ACCENT, fg="white",
                                   activebackground=ACCENT_H, activeforeground="white", relief="flat", bd=0,
                                   font=(FONT, 11, "bold"), pady=10, cursor="hand2")
        self.power_btn.pack(fill="x", padx=12, pady=(4, 12))

        # ---------------- centre: canvas
        self.canvas = tk.Canvas(v, bg=CANVAS_BG, highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self._draw())
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Double-Button-1>", self._on_double)
        self.canvas.bind("<Button-3>", self._on_right)
        self.canvas.bind("<MouseWheel>", lambda e: self.set_zoom(1.1 if e.delta > 0 else 1 / 1.1))
        self.canvas.bind("<Button-4>", lambda e: self.set_zoom(1.1))
        self.canvas.bind("<Button-5>", lambda e: self.set_zoom(1 / 1.1))
        return v

    def _text_tags(self, t):
        t.tag_configure("h1", font=(FONT, 11, "bold"), foreground=TEXT, spacing3=2)
        t.tag_configure("h2", font=(FONT, 9, "bold"), foreground=ACCENT_H, spacing1=8, spacing3=2)
        t.tag_configure("muted", foreground=MUTED)
        t.tag_configure("ok", foreground=OK)
        t.tag_configure("warn", foreground=WARN)
        t.tag_configure("err", foreground=ERR)
        t.tag_configure("info", foreground=INFO)
        t.tag_configure("key", foreground=MUTED)
        t.tag_configure("val", foreground=TEXT)
        t.tag_configure("bul", lmargin1=8, lmargin2=20)

    def _set_text(self, widget, parts):
        """parts: list of (text, tag)."""
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        for txt, tag in parts:
            widget.insert("end", txt, tag)
        widget.configure(state="disabled")

    # ---------------------------------------------------------------- guide card
    def _build_guide_card(self, parent):
        card = tk.Frame(parent, bg=CARD)
        card.pack(fill="x", padx=10, pady=(12, 4))
        top = tk.Frame(card, bg=CARD)
        top.pack(fill="x", padx=12, pady=(8, 0))
        tk.Label(top, text="ASSEMBLY GUIDE", bg=CARD, fg=ACCENT_H, font=(FONT, 8, "bold")).pack(side="left")
        tk.Checkbutton(top, text="On", variable=self.guide_on, command=self.refresh_guide, bg=CARD, fg=TEXT,
                       selectcolor=BG, activebackground=CARD, activeforeground=TEXT,
                       font=(FONT, 8)).pack(side="right")
        self.g_step = tk.Label(card, text="", bg=CARD, fg=MUTED, font=(FONT, 8), anchor="w")
        self.g_step.pack(fill="x", padx=12)
        self.g_title = tk.Label(card, text="", bg=CARD, fg=TEXT, font=(FONT, 11, "bold"), anchor="w",
                                justify="left", wraplength=290)
        self.g_title.pack(fill="x", padx=12, pady=(2, 2))
        self.g_text = tk.Label(card, text="", bg=CARD, fg=TEXT, font=(FONT, 9), anchor="nw", justify="left",
                               wraplength=290)
        self.g_text.pack(fill="x", padx=12)
        self.g_tip = tk.Label(card, text="", bg=CARD, fg=WARN, font=(FONT, 8, "italic"), anchor="w",
                              justify="left", wraplength=290)
        self.g_tip.pack(fill="x", padx=12, pady=(4, 2))
        self.g_dots = tk.Canvas(card, bg=CARD, height=16, highlightthickness=0)
        self.g_dots.pack(fill="x", padx=12, pady=(2, 2))
        nav = tk.Frame(card, bg=CARD)
        nav.pack(fill="x", padx=10, pady=(2, 10))
        self._btn(nav, "< Back", lambda: self.guide_go(-1), bg=BG).pack(side="left", expand=True, fill="x", padx=2)
        self.g_next = self._btn(nav, "Next >", lambda: self.guide_go(1), bg=ACCENT)
        self.g_next.pack(side="left", expand=True, fill="x", padx=2)

    def step_done(self, i):
        k, b = GUIDE_STEPS[i]["key"], self.build
        if k == "prep":
            return self.prep_done
        if k == "mobo":
            return b.has("mobo")
        if k == "cpu":
            return b.has("cpu")
        if k == "ram":
            return len(b.ram_sticks()) >= 2
        if k == "m2":
            return b.has("m2_1") or b.has("m2_2")
        if k == "cooler":
            return b.has("cooler")
        if k == "case":
            return b.has("case")
        if k == "psu":
            return b.has("psu")
        if k == "gpu":
            return b.has("gpu")
        if k == "sata":
            return b.has("sata1") or b.has("sata2")
        if k == "cables":
            return self.cables_done
        if k == "boot":
            return self.running
        return False

    def hint_slots(self):
        if not self.guide_on.get() or self.view_name != "build":
            return ()
        k = GUIDE_STEPS[self.guide_idx]["key"]
        b = self.build
        tgt = {"mobo": ["mobo"], "cpu": ["cpu"], "m2": ["m2_1"], "cooler": ["cooler"], "case": ["case"],
               "psu": ["psu"], "gpu": ["gpu"], "sata": ["sata1"]}.get(k, [])
        if k == "ram" and b.has("mobo"):
            tgt = [s for s in E.dual_channel_slots(b)]
        vis = E.visible_slots(b)
        return tuple(s for s in tgt if s in vis and not b.has(s))

    def refresh_guide(self):
        i = self.guide_idx
        step = GUIDE_STEPS[i]
        n = len(GUIDE_STEPS)
        done = self.step_done(i)
        suffix = "   -   DONE" if done else ("   -   optional" if step.get("optional") else "")
        self.g_step.configure(text=f"Step {i + 1} of {n}{suffix}", fg=OK if done else MUTED)
        self.g_title.configure(text=step["title"])
        self.g_text.configure(text=step["text"] if self.guide_on.get() else
                              "Guide is off. Turn it on to get step-by-step instructions with highlighted slots.")
        self.g_tip.configure(text=step["tip"] if self.guide_on.get() else "")
        self.g_next.configure(text="Next >" if i < n - 1 else "Finish")
        c = self.g_dots
        c.delete("all")
        w = max(100, c.winfo_width())
        for j in range(n):
            x = 8 + j * (w - 16) / (n - 1)
            col = ACCENT_H if j == i else (OK if self.step_done(j) else LINE)
            r = 5 if j == i else 3.5
            c.create_oval(x - r, 8 - r, x + r, 8 + r, fill=col, outline="")
        # open the matching library category
        cat = GUIDE_CAT.get(step["key"])
        if cat and self.guide_on.get():
            for key, _ in CATEGORIES:
                self.tree.item(f"cat:{key}", open=(key == cat))
            self.tree.see(f"cat:{cat}")

    def guide_go(self, d):
        k = GUIDE_STEPS[self.guide_idx]["key"]
        if d > 0:
            if k == "prep":
                self.prep_done = True
            if k == "cables":
                self.cables_done = True
        self.guide_idx = max(0, min(len(GUIDE_STEPS) - 1, self.guide_idx + d))
        self.refresh_guide()
        self._draw()

    def _auto_advance(self):
        self._after_adv = None
        if not self.guide_on.get():
            return
        i = self.guide_idx
        if i < len(GUIDE_STEPS) - 1 and self.step_done(i) and GUIDE_STEPS[i]["key"] not in ("prep", "cables", "boot"):
            j = i + 1
            while j < len(GUIDE_STEPS) - 1 and self.step_done(j):
                j += 1
            self.guide_idx = j
            self.refresh_guide()
            self._draw()

    # ---------------------------------------------------------------- library interaction
    def _tree_press(self, e):
        row = self.tree.identify_row(e.y)
        self.drag = {"row": row, "x": e.x_root, "y": e.y_root, "active": False}
        if row.startswith("cat:") and self.tree.identify_element(e.x, e.y) != "Treeitem.indicator":
            self.tree.item(row, open=not self.tree.item(row, "open"))

    def _tree_motion(self, e):
        d = self.drag
        if not d or d["row"] not in PARTS_BY_ID:
            return
        if not d["active"] and abs(e.x_root - d["x"]) + abs(e.y_root - d["y"]) > 8:
            d["active"] = True
            self.arm(PARTS_BY_ID[d["row"]])
            self.ghost = tk.Toplevel(self)
            self.ghost.overrideredirect(True)
            try:
                self.ghost.attributes("-topmost", True)
            except Exception:
                pass
            tk.Label(self.ghost, text="  " + PARTS_BY_ID[d["row"]]["short"] + "  ", bg=ACCENT, fg="white",
                     font=(FONT, 10, "bold"), padx=6, pady=4).pack()
        if d["active"] and self.ghost:
            self.ghost.geometry(f"+{e.x_root + 14}+{e.y_root + 10}")

    def _tree_release(self, e):
        d, self.drag = self.drag, None
        if self.ghost:
            self.ghost.destroy()
            self.ghost = None
        if not d or d["row"] not in PARTS_BY_ID:
            return
        part = PARTS_BY_ID[d["row"]]
        if d["active"]:
            w = self.winfo_containing(e.x_root, e.y_root)
            if w is self.canvas:
                self.place_at(e.x_root - self.canvas.winfo_rootx(), e.y_root - self.canvas.winfo_rooty())
        else:
            self.arm(part)

    def arm(self, part):
        self.armed = part
        self.show_part(part)
        self.say(f"Selected: {part['name']}  -  click a green slot (or drag the part onto the board). Esc to cancel.",
                 ACCENT_H)
        self._draw()

    def disarm(self):
        if self.armed is not None:
            self.armed = None
            self.say("Selection cleared")
            self._draw()

    def show_part(self, part, slot=None):
        parts = [(part["name"] + "\n", "h1"),
                 (f"{E.part_label(part)}  -  {part['brand']}\n", "muted"),
                 (part["desc"] + "\n", "val"), ("SPECIFICATIONS\n", "h2")]
        for k, v in spec_lines(part):
            parts += [(f"{k}:  ", "key"), (v + "\n", "val")]
        parts += [("HOW IT IS INSTALLED\n", "h2"), (INSTALL_TIPS[part["cat"]] + "\n", "val")]
        if slot:
            parts += [("\nInstalled in: ", "muted"), (SLOT_NAMES[slot] + "  (double-click to remove)\n", "ok")]
        self._set_text(self.info, parts)

    # ---------------------------------------------------------------- canvas geometry
    def _world(self, x, y):
        s, ox, oy = self.view_t
        return (x - ox) / s, (y - oy) / s

    def _bounds(self):
        case = self.build.get("case")
        cw, ch = case["px"] if case else E.DEFAULT_CASE
        return E.CX - 24, E.CY - 24, E.CX + cw + 30, E.CY + ch + 36

    def set_zoom(self, f):
        self.zoom = 1.0 if f is None else max(0.5, min(2.2, self.zoom * f))
        self._draw()

    def _ctx(self):
        t = self.t
        return dict(t=t, running=self.running, angle=(t * 11) if self.running else 0.45,
                    labels=self.labels_on.get(), cables=self.cables_on.get())

    def _draw(self):
        if self.view_name != "build" or not hasattr(self, "canvas"):
            return
        cv = self.canvas
        cv.delete("all")
        w, h = max(100, cv.winfo_width()), max(100, cv.winfo_height())
        for gx in range(0, w, 40):
            for gy in range(0, h, 40):
                cv.create_oval(gx - 1, gy - 1, gx + 1, gy + 1, fill="#1d2130", outline="")
        G = E.geometry(self.build, self.armed)
        bx0, by0, bx1, by1 = self._bounds()
        fit = min(w / (bx1 - bx0), h / (by1 - by0)) * 0.97 * self.zoom
        ox = (w - (bx1 - bx0) * fit) / 2 - bx0 * fit
        oy = (h - (by1 - by0) * fit) / 2 - by0 * fit
        self.view_t = (fit, ox, oy)
        p = D.TkPainter(cv, fit, ox, oy)
        now = time.time()
        fl = {s: (now - t0) / 0.6 for s, t0 in self.flashes.items() if now - t0 < 0.6}
        D.render_scene(p, self.build, G, self._ctx(), armed=self.armed, hints=self.hint_slots(), flashes=fl,
                       hover=self.hover, selected=self.sel_slot)
        if self.toast and now < self.toast[2]:
            txt, col, _ = self.toast
            tw = 16 + 7.2 * min(len(txt), 90)
            cv.create_rectangle(w / 2 - tw / 2, 12, w / 2 + tw / 2, 46, fill=PANEL, outline=col, width=2)
            cv.create_text(w / 2, 29, text=txt[:110], fill=col, font=(FONT, 10, "bold"))
        elif self.toast:
            self.toast = None
        if self.running:
            cv.create_oval(14, 14, 28, 28, fill=OK, outline="")
            cv.create_text(36, 21, text="SYSTEM RUNNING", fill=OK, anchor="w", font=(FONT, 9, "bold"))

    def _tick(self):
        self.t = time.time() - self.t0
        if self.view_name == "build":
            need = (self.running or self.flashes or self.toast or self.hint_slots())
            if self.flashes:
                now = time.time()
                self.flashes = {s: t0 for s, t0 in self.flashes.items() if now - t0 < 0.6}
            if need:
                self._draw()
        self.after(50, self._tick)

    # ---------------------------------------------------------------- canvas events
    def _on_motion(self, e):
        wx, wy = self._world(e.x, e.y)
        G = E.geometry(self.build, self.armed)
        s = E.slot_at(self.build, G, wx, wy)
        if s != self.hover:
            self.hover = s
            if s and not self.armed:
                cur = self.build.get(s)
                self.say(f"{SLOT_NAMES[s]}: " + (cur["name"] + "  (click to inspect, double-click to remove)"
                                                  if cur else "empty"))
            self._draw()

    def place_at(self, x, y):
        """Try to install the armed part at canvas pixel (x, y)."""
        part = self.armed
        if part is None:
            return
        wx, wy = self._world(x, y)
        G = E.geometry(self.build, part)
        accept = [s for s in E.natural_slots(part)]
        slot = E.slot_at(self.build, G, wx, wy, only=accept)
        if slot is None:
            cr = G["case_rect"]
            if cr[0] <= wx <= cr[2] and cr[1] <= wy <= cr[3]:
                slot = self._smart_slot(part)
        if slot is None:
            self.notify("Drop the part on one of the highlighted slots.", WARN)
            return
        self.install_part(slot, part)

    def _smart_slot(self, part):
        order = {"ram": ["ram2", "ram4", "ram1", "ram3"]}.get(part["cat"])
        if part["cat"] == "storage":
            order = ["m2_1", "m2_2"] if part["kind"] == "nvme" else ["sata1", "sata2"]
        cand = order or E.natural_slots(part)
        for s in cand:
            if E.can_install(self.build, s, part)[0]:
                return s
        return cand[0] if cand else None

    def install_part(self, slot, part):
        ok, msg = E.can_install(self.build, slot, part)
        if not ok:
            self.notify(msg, ERR, 6.0)
            self.flashes = {}
            return False
        self._push_undo()
        E.install(self.build, slot, part)
        self.flashes[slot] = time.time()
        if part["cat"] != "ram":
            self.armed = None
        self.sel_slot = slot
        self.stop_if_running()
        self.notify(f"Installed {part['name']} in {SLOT_NAMES[slot]}.", OK, 3.0)
        self.show_part(part, slot)
        self.refresh_all()
        if self._after_adv:
            self.after_cancel(self._after_adv)
        self._after_adv = self.after(900, self._auto_advance)
        return True

    def _on_click(self, e):
        self.canvas.focus_set()
        if self.armed is not None:
            self.place_at(e.x, e.y)
            return
        wx, wy = self._world(e.x, e.y)
        G = E.geometry(self.build)
        s = E.slot_at(self.build, G, wx, wy)
        if s and self.build.has(s):
            self.sel_slot = s
            self.show_part(self.build.get(s), s)
        else:
            self.sel_slot = None
        self._draw()

    def _on_double(self, e):
        wx, wy = self._world(e.x, e.y)
        s = E.slot_at(self.build, E.geometry(self.build), wx, wy)
        if s and self.build.has(s):
            self.remove_slot(s)

    def _on_right(self, e):
        wx, wy = self._world(e.x, e.y)
        s = E.slot_at(self.build, E.geometry(self.build), wx, wy)
        if not s or not self.build.has(s):
            return
        self.sel_slot = s
        self._draw()
        m = tk.Menu(self, tearoff=0, bg=CARD, fg=TEXT, activebackground=ACCENT)
        m.add_command(label=f"Inspect {self.build.get(s)['short']}",
                      command=lambda: self.show_part(self.build.get(s), s))
        m.add_command(label="Remove", command=lambda: self.remove_slot(s))
        m.tk_popup(e.x_root, e.y_root)

    # ---------------------------------------------------------------- editing
    def _push_undo(self):
        self.undo_stack.append(self.build.to_json())
        self.undo_stack = self.undo_stack[-80:]
        self.redo_stack.clear()

    def undo(self):
        if not self.undo_stack:
            return
        self.redo_stack.append(self.build.to_json())
        self.build = E.Build.from_json(self.undo_stack.pop())
        self.sel_slot = None
        self.stop_if_running()
        self.refresh_all()

    def redo(self):
        if not self.redo_stack:
            return
        self.undo_stack.append(self.build.to_json())
        self.build = E.Build.from_json(self.redo_stack.pop())
        self.sel_slot = None
        self.stop_if_running()
        self.refresh_all()

    def remove_slot(self, s):
        if not self.build.has(s):
            return
        self._push_undo()
        removed = E.remove(self.build, s)
        self.sel_slot = None
        self.stop_if_running()
        extra = f" (also removed: {', '.join(removed[1:])})" if len(removed) > 1 else ""
        self.notify(f"Removed {removed[0]}{extra}", WARN, 4.0)
        self.refresh_all()

    def remove_selected(self):
        if self.sel_slot:
            self.remove_slot(self.sel_slot)

    def clear_build(self):
        if self.build.slots and messagebox.askyesno("Clear build", "Remove every installed part?"):
            self._push_undo()
            self.build = E.Build()
            self.sel_slot = None
            self.armed = None
            self.stop_if_running()
            self.refresh_all()

    def new_project(self):
        if self.build.slots and not messagebox.askyesno("New project", "Start a new empty build?"):
            return
        self._push_undo()
        self.build = E.Build()
        self.name_var.set("My first PC")
        self.guide_idx, self.prep_done, self.cables_done = 0, False, False
        self.armed = self.sel_slot = None
        self.stop_if_running()
        self.refresh_all()

    def load_quick(self, name, slots):
        self._push_undo()
        self.build = E.Build(slots)
        self.name_var.set(name)
        self.armed = self.sel_slot = None
        self.stop_if_running()
        now = time.time()
        self.flashes = {s: now for s in slots}
        self.prep_done = self.cables_done = True
        self.guide_idx = len(GUIDE_STEPS) - 1
        self.notify(f"Loaded example build: {name}. Press POWER ON to test it!", OK, 5.0)
        self.refresh_all()

    # ---------------------------------------------------------------- refresh
    def refresh_all(self):
        self.refresh_checks()
        self.refresh_guide()
        self._draw()

    def refresh_checks(self):
        b = self.build
        parts = []
        icons = {"ok": "[OK]  ", "warn": "[!]  ", "err": "[X]  ", "info": "[i]  "}
        for lvl, txt in E.analyze(b):
            parts += [(icons[lvl], lvl), (txt + "\n", "val")]
        self._set_text(self.checks, parts)
        est = E.power_estimate(b)
        psu = b.get("psu")
        lines = [f"RAM: {E.ram_summary(b)}",
                 f"Estimated power: ~{est} W   (suggested PSU: {E.recommended_psu(est)} W)" if est else
                 "Estimated power: -",
                 (f"PSU load: {est / psu['watts'] * 100:.0f}% of {psu['watts']} W" if psu and est else "PSU: none"),
                 f"Parts cost (approx.): ${E.total_cost(b)}",
                 f"Good for: {E.build_profile(b)}"]
        self.stats.configure(text="\n".join(lines))

    # ================================================================ power on / POST
    def stop_if_running(self):
        if self.running:
            self.running = False
            self.power_btn.configure(text="POWER ON", bg=ACCENT)
            self.say("The PC was powered off because the hardware changed.", WARN)
            if self.post_win and self.post_win.winfo_exists():
                self.post_win.destroy()

    def toggle_power(self):
        if self.running:
            self.running = False
            self.power_btn.configure(text="POWER ON", bg=ACCENT)
            if self.post_win and self.post_win.winfo_exists():
                self.post_win.destroy()
            self.say("PC shut down.")
            self._draw()
            return
        problems = E.boot_problems(self.build)
        if problems:
            msg = "\n\n".join(f"- {t}\n   {d}" for t, d in problems)
            messagebox.showwarning("Your PC won't start yet", "Problems found:\n\n" + msg +
                                   "\n\nFix these and try again.")
            return
        self.running = True
        self.power_btn.configure(text="SHUT DOWN", bg="#c0392b")
        self.refresh_guide()
        self._post_window()

    def _post_window(self):
        b = self.build
        cpu, gpu, psu, cooler = b.get("cpu"), b.get("gpu"), b.get("psu"), b.get("cooler")
        est = E.power_estimate(b)
        ch = E.channel_state(b)
        lines = [f"RigLab BIOS v1.0  -  Power-On Self-Test",
                 "-" * 52,
                 f"CPU       : {cpu['name']} ({cpu['cores']}C/{cpu['threads']}T, up to {cpu['boost']} GHz) ..... OK",
                 f"Memory    : {E.ram_summary(b)}  ({len(b.ram_sticks())} stick(s), "
                 f"{'dual' if ch == 'dual' else 'single'}-channel) ..... OK",
                 (f"Graphics  : {gpu['name']} ({gpu['vram']} GB) ..... OK" if gpu else
                  "Graphics  : CPU integrated graphics ..... OK"),
                 f"Cooling   : {cooler['name']}  CPU temp 34 C ..... OK",
                 f"Power     : {psu['watts']} W {psu['eff']}  (est. load {est} W) ..... OK"]
        drives = b.drives()
        for d in drives:
            lines.append(f"Storage   : {d['name']} ..... OK")
        if ch != "dual":
            lines.append("NOTICE    : memory not in dual-channel - performance reduced.")
        lines.append(f"TIP       : enable XMP/EXPO in BIOS to run RAM at full speed.")
        lines.append("")
        if drives:
            lines.append("Boot device found - starting operating system...")
        else:
            lines.append("No boot device found. Insert an installer USB / add a drive and press any key.")
        lines.append("")
        lines.append(f"Build profile: {E.build_profile(b)}")
        w = tk.Toplevel(self)
        self.post_win = w
        w.title("Monitor - first boot")
        w.configure(bg="#000")
        w.geometry("720x420")
        txt = tk.Text(w, bg="#000", fg="#55ff99", font=("Consolas", 11), relief="flat", bd=0, padx=16, pady=14,
                      highlightthickness=0, insertbackground="#55ff99")
        txt.pack(fill="both", expand=True)
        self._btn(w, "Shut down", self.toggle_power, bg="#c0392b").pack(pady=8)

        def type_line(i=0):
            if not w.winfo_exists() or i >= len(lines):
                return
            txt.insert("end", lines[i] + "\n")
            txt.see("end")
            w.after(220, lambda: type_line(i + 1))
        type_line()

    # ================================================================ files
    def save_project(self):
        path = filedialog.asksaveasfilename(defaultextension=".rig.json",
                                            filetypes=[("RigLab build", "*.rig.json"), ("JSON", "*.json")])
        if not path:
            return
        data = {"app": APP, "version": 1, "name": self.name_var.get(), "slots": self.build.slots}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        self.say(f"Build saved: {path}")

    def open_project(self):
        path = filedialog.askopenfilename(filetypes=[("RigLab build", "*.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            slots = {s: pid for s, pid in data.get("slots", {}).items() if s in E.ALL_SLOTS and pid in PARTS_BY_ID}
            self._push_undo()
            self.build = E.Build(slots)
            self.name_var.set(data.get("name", "Imported build"))
            self.stop_if_running()
            self.refresh_all()
            self.say(f"Opened: {path}")
        except Exception as exc:
            messagebox.showerror("Open failed", str(exc))

    def render_png(self, path, scale=2):
        from PIL import Image as PI
        b = self.build
        G = E.geometry(b)
        bx0, by0, bx1, by1 = self._bounds()
        ss = 2
        s = scale * ss
        W, H = int((bx1 - bx0) * s), int((by1 - by0) * s + 60 * s)
        img = PI.new("RGB", (W, H), CANVAS_BG)
        p = D.PilPainter(img, s, -bx0 * s, -by0 * s)
        ctx = dict(t=0, running=False, angle=0.45, labels=self.labels_on.get(), cables=self.cables_on.get())
        D.render_scene(p, b, G, ctx, overlays=False)
        p.text(bx0 + 14, by1 + 4, f"{self.name_var.get()}  -  RigLab", fill="#edf0fa", size=16, bold=True)
        p.text(bx0 + 14, by1 + 28, f"{E.ram_summary(b)}  |  ~{E.power_estimate(b)} W  |  ${E.total_cost(b)} approx.",
               fill="#9299ad", size=11)
        img.resize((W // ss, H // ss), PI.LANCZOS).save(path)

    def export_png(self):
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG image", "*.png")])
        if path:
            self.render_png(path)
            self.say(f"PNG exported: {path}")

    def export_list(self):
        if not self.build.slots:
            messagebox.showinfo("Parts list", "Add some parts first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text file", "*.txt")])
        if not path:
            return
        b = self.build
        lines = [f"{self.name_var.get()}  -  RigLab parts list", "=" * 60]
        for s in E.ALL_SLOTS:
            p = b.get(s)
            if p:
                lines.append(f"{SLOT_NAMES[s]:<18} {p['name']:<36} ${p['price']}")
        lines += ["-" * 60, f"Approx. total: ${E.total_cost(b)}", f"Estimated power: ~{E.power_estimate(b)} W",
                  "", "Checks:"]
        lines += [f"  [{lvl.upper()}] {t}" for lvl, t in E.analyze(b)]
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        self.say(f"Parts list saved: {path}")

    # ================================================================ LEARN view
    def _learn_view(self):
        v = tk.Frame(self.body, bg=BG)
        left = tk.Frame(v, bg=PANEL, width=260)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        self._section(left, "TOPICS", (14, 6))
        self.topics = [("overview", "The big picture")] + \
                      [(k, l) for k, l in CATEGORIES] + [("glossary", "Glossary of terms")]
        self.topic_list = tk.Listbox(left, bg=PANEL, fg=TEXT, selectbackground=ACCENT, relief="flat", bd=0,
                                     highlightthickness=0, font=(FONT, 10), activestyle="none")
        for _, label in self.topics:
            self.topic_list.insert("end", "   " + label)
        self.topic_list.pack(fill="both", expand=True, padx=8, pady=(0, 10))
        self.topic_list.bind("<<ListboxSelect>>", self._topic_select)
        self.topic_list.selection_set(0)
        self.cur_topic = "overview"
        right = tk.Frame(v, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        self.lv_canvas = tk.Canvas(right, bg=CANVAS_BG, height=250, highlightthickness=0)
        self.lv_canvas.pack(fill="x")
        self.lv_canvas.bind("<Configure>", lambda e: self._learn_redraw())
        self.lv_text = tk.Text(right, bg=BG, fg=TEXT, relief="flat", bd=0, wrap="word", font=(FONT, 10), padx=28,
                               pady=16, highlightthickness=0, cursor="arrow")
        self.lv_text.pack(fill="both", expand=True)
        self._text_tags(self.lv_text)
        self.lv_text.tag_configure("h1", font=(FONT, 18, "bold"), foreground=TEXT, spacing3=2)
        self.lv_text.tag_configure("h2", font=(FONT, 11, "bold"), foreground=ACCENT_H, spacing1=14, spacing3=3)
        self.lv_text.tag_configure("val", font=(FONT, 10), spacing3=2)
        self.lv_text.tag_configure("bul", font=(FONT, 10), lmargin1=14, lmargin2=28, spacing3=3)
        self.lv_text.tag_configure("term", font=(FONT, 10, "bold"), foreground=OK)
        bar = tk.Frame(right, bg=PANEL)
        bar.pack(fill="x")
        self._btn(bar, "Open these parts in the builder", self._learn_open_in_builder, bg=ACCENT,
                  padx=14, pady=8).pack(side="right", padx=12, pady=8)
        self._learn_fill("overview")
        return v

    def _topic_select(self, e=None):
        sel = self.topic_list.curselection()
        if sel:
            self.cur_topic = self.topics[sel[0]][0]
            self._learn_fill(self.cur_topic)
            self._learn_redraw()

    def _learn_fill(self, key):
        t = self.lv_text
        t.configure(state="normal")
        t.delete("1.0", "end")
        if key == "glossary":
            t.insert("end", "Glossary\n", "h1")
            t.insert("end", "Short definitions of the words you will meet while building a PC.\n", "muted")
            for term, d in GLOSSARY:
                t.insert("end", "\n" + term + "  ", "term")
                t.insert("end", d, "val")
        else:
            c = LEARN[key]
            t.insert("end", c["title"] + "\n", "h1")
            t.insert("end", c["tagline"] + "\n", "muted")
            for head, body in c["sections"]:
                t.insert("end", head + "\n", "h2")
                if isinstance(body, str):
                    t.insert("end", body + "\n", "val")
                else:
                    for line in body:
                        t.insert("end", "\u2022  " + line + "\n", "bul")
        t.configure(state="disabled")

    def _learn_redraw(self):
        cv = self.lv_canvas
        cv.delete("all")
        w, h = max(300, cv.winfo_width()), max(100, cv.winfo_height())
        for gx in range(0, w, 40):
            for gy in range(0, h, 40):
                cv.create_oval(gx - 1, gy - 1, gx + 1, gy + 1, fill="#1d2130", outline="")
        key = self.cur_topic
        if key == "glossary":
            try:
                self._glo_img = ImageTk.PhotoImage(make_logo(130))
                cv.create_image(w / 2, h / 2, image=self._glo_img)
            except Exception:
                pass
            return
        ids = LEARN[key]["preview"]
        n = len(ids)
        bw = w / n
        ctx = dict(t=0, running=False, angle=0.5, labels=True)
        for i, pid in enumerate(ids):
            part = PARTS_BY_ID[pid]
            p = D.TkPainter(cv, 1.0, 0, 0)
            D.draw_part_preview(p, part, (i * bw + 20, 16, (i + 1) * bw - 20, h - 46), ctx)
            cv.create_text(i * bw + bw / 2, h - 24, text=part["name"], fill=TEXT, font=(FONT, 9, "bold"))
            cv.create_text(i * bw + bw / 2, h - 9, text=" | ".join(f"{v}" for _, v in spec_lines(part)[:2]),
                           fill=MUTED, font=(FONT, 8))

    def _learn_open_in_builder(self):
        key = self.cur_topic
        self.show_view("build")
        for k, _ in CATEGORIES:
            self.tree.item(f"cat:{k}", open=(k == key))
        if key in dict(CATEGORIES):
            self.tree.see(f"cat:{key}")

    # ================================================================ QUIZ view
    def _quiz_view(self):
        v = tk.Frame(self.body, bg=BG)
        wrap = tk.Frame(v, bg=BG)
        wrap.place(relx=0.5, rely=0.46, anchor="center")
        self.q_head = tk.Label(wrap, text="", bg=BG, fg=ACCENT_H, font=(FONT, 10, "bold"))
        self.q_head.pack(anchor="w")
        self.q_text = tk.Label(wrap, text="", bg=BG, fg=TEXT, font=(FONT, 17, "bold"), wraplength=720,
                               justify="left")
        self.q_text.pack(anchor="w", pady=(8, 18))
        self.q_opts = []
        for i in range(4):
            b = tk.Button(wrap, text="", anchor="w", justify="left", relief="flat", bd=0, bg=CARD, fg=TEXT,
                          activebackground=ACCENT, activeforeground="white", font=(FONT, 11), padx=16,
                          pady=11, width=62, cursor="hand2", command=lambda k=i: self.quiz_answer(k))
            b.pack(pady=4, anchor="w")
            self.q_opts.append(b)
        self.q_expl = tk.Label(wrap, text="", bg=BG, fg=INFO, font=(FONT, 10), wraplength=720, justify="left")
        self.q_expl.pack(anchor="w", pady=(14, 6))
        self.q_next = self._btn(wrap, "Next question >", self.quiz_next, bg=ACCENT, padx=16, pady=9,
                                font=(FONT, 10, "bold"))
        self.q_next.pack(anchor="w", pady=6)
        self.quiz_reset()
        return v

    def quiz_reset(self):
        self.q_order = random.sample(range(len(QUIZ)), len(QUIZ))
        self.q_i, self.q_score, self.q_answered = 0, 0, False
        self.quiz_show()

    def quiz_show(self):
        if self.q_i >= len(self.q_order):
            pct = round(100 * self.q_score / len(QUIZ))
            msg = ("Excellent - you are ready to build a PC!" if pct >= 80 else
                   "Good job - review the LEARN tab to fill the gaps." if pct >= 50 else
                   "Keep going - read the LEARN tab and try again.")
            self.q_head.configure(text="QUIZ COMPLETE")
            self.q_text.configure(text=f"Score: {self.q_score} / {len(QUIZ)}  ({pct}%)")
            for b in self.q_opts:
                b.pack_forget()
            self.q_expl.configure(text=msg, fg=OK)
            self.q_next.configure(text="Restart quiz", command=self.quiz_reset)
            return
        q, opts, ans, _ = QUIZ[self.q_order[self.q_i]]
        self.q_head.configure(text=f"QUESTION {self.q_i + 1} OF {len(QUIZ)}     Score: {self.q_score}")
        self.q_text.configure(text=q)
        for i, b in enumerate(self.q_opts):
            b.pack(pady=4, anchor="w")
            b.configure(text=f"  {'ABCD'[i]}.   {opts[i]}", bg=CARD, state="normal")
        self.q_expl.configure(text="", fg=INFO)
        self.q_next.configure(text="Next question >", command=self.quiz_next, state="disabled")
        self.q_answered = False

    def quiz_answer(self, k):
        if self.q_answered or self.q_i >= len(self.q_order):
            return
        self.q_answered = True
        q, opts, ans, expl = QUIZ[self.q_order[self.q_i]]
        for i, b in enumerate(self.q_opts):
            if i == ans:
                b.configure(bg="#1f7a52")
            elif i == k:
                b.configure(bg="#9a2b3d")
        if k == ans:
            self.q_score += 1
            self.q_expl.configure(text="Correct!  " + expl, fg=OK)
        else:
            self.q_expl.configure(text="Not quite.  " + expl, fg=WARN)
        self.q_next.configure(state="normal", text="Next question >" if self.q_i < len(QUIZ) - 1 else "See my score")

    def quiz_next(self):
        if not self.q_answered:
            return
        self.q_i += 1
        self.quiz_show()


if __name__ == "__main__":
    RigLab().mainloop()
