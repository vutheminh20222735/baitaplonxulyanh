import tkinter as tk
from tkinter import filedialog, messagebox
import numpy as np
import math
from PIL import Image, ImageTk


class XuLyAnh:
    # Phong cách Photoshop — dark UI, trung tính, chuyên nghiệp
    BG = "#2A2A2A"
    PANEL = "#323232"
    PANEL_2 = "#3A3A3A"
    TITLEBAR = "#262626"
    TOOLBAR = "#3E3E3E"
    BORDER = "#1F1F1F"
    BORDER_SOFT = "#4A4A4A"
    TEXT = "#E8E8E8"
    MUTED = "#A0A0A0"
    ACCENT = "#0D99FF"
    ACCENT_DIM = "#0A6EBA"
    CANVAS_BG = "#1E1E1E"
    DANGER = "#E34850"
    SUCCESS = "#2D9B63"
    HOVER = "#4A4A4A"
    ACTIVE = "#0D99FF"

    def __init__(self, root):
        self.root = root
        self.root.title("PixLab")
        self.root.geometry("1360x880")
        self.root.configure(bg=self.BG)
        self.root.minsize(1024, 700)

        self.anh_goc = None
        self.anh_hien_tai = None
        self.anh_hien_thi_rgb = None
        self.he_mau_hien_tai = "RGB"
        self.lich_su = []
        self.lich_su_redo = []

        self.hien_thi_mau = False
        self.hien_thi_loc = False
        self.hien_thi_bien_doi = False
        self.hien_thi_dieu_chinh = False
        self.hien_thi_cham_diem = False

        self.mode_cham_diem = False
        self._anh_offset = (0, 0)
        self._anh_scale = 1.0
        self._anh_disp_size = (0, 0)
        self._menu_btns = {}
        self._menu_meta = {}

        self.tao_giao_dien()

    # ======================== GIAO DIỆN ========================

    def _bind_hover(self, btn, bg, hover, fg, active_check=None):
        def on_enter(_e):
            if active_check and active_check():
                return
            btn.config(bg=hover)

        def on_leave(_e):
            if active_check and active_check():
                return
            btn.config(bg=bg)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    def _nut(self, parent, text, command, style="primary", width=None):
        styles = {
            "primary": (self.ACCENT, "#FFFFFF", self.ACCENT_DIM),
            "ghost": (self.PANEL_2, self.TEXT, self.HOVER),
            "danger": ("#4A2A2A", self.DANGER, "#5A3030"),
        }
        bg, fg, hover = styles.get(style, styles["primary"])
        btn = tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", 9),
            bg=bg, fg=fg, activebackground=hover, activeforeground=fg,
            relief=tk.FLAT, bd=0, padx=12, pady=5, cursor="hand2",
            highlightthickness=0,
        )
        if width:
            btn.config(width=width)
        self._bind_hover(btn, bg, hover, fg)
        return btn

    def _tb_btn(self, parent, text, command, key=None):
        """Nút toolbar kiểu Photoshop — xám phẳng, xanh khi active."""
        bg, fg = self.TOOLBAR, self.TEXT
        hover = self.HOVER
        btn = tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", 9),
            bg=bg, fg=fg, activebackground=hover, activeforeground="#FFFFFF",
            relief=tk.FLAT, bd=0, padx=11, pady=6, cursor="hand2",
            highlightthickness=0,
        )
        btn.pack(side=tk.LEFT, padx=1, pady=4)

        meta = {
            "idle_bg": bg, "idle_fg": fg,
            "active_bg": "#1A4A6E", "active_fg": "#FFFFFF",
            "hover_bg": hover, "active": False,
        }
        self._menu_meta[id(btn)] = meta
        if key:
            self._menu_btns[key] = btn

        def on_enter(_e, b=btn):
            m = self._menu_meta[id(b)]
            if not m["active"]:
                b.config(bg=m["hover_bg"])

        def on_leave(_e, b=btn):
            m = self._menu_meta[id(b)]
            if m["active"]:
                b.config(bg=m["active_bg"], fg=m["active_fg"])
            else:
                b.config(bg=m["idle_bg"], fg=m["idle_fg"])

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def _sep(self, parent, dark=False):
        color = "#2A2A2A" if dark else "#505050"
        tk.Frame(parent, bg=color, width=1).pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=8)

    def tao_giao_dien(self):
        # ----- Title bar -----
        titlebar = tk.Frame(self.root, bg=self.TITLEBAR, height=36)
        titlebar.pack(fill=tk.X)
        titlebar.pack_propagate(False)

        tk.Label(
            titlebar, text="PixLab",
            font=("Segoe UI", 11, "bold"),
            fg="#FFFFFF", bg=self.TITLEBAR,
        ).pack(side=tk.LEFT, padx=14)
        tk.Label(
            titlebar, text="Ứng dụng xử lý ảnh",
            font=("Segoe UI", 9),
            fg=self.MUTED, bg=self.TITLEBAR,
        ).pack(side=tk.LEFT)

        self.doc_label = tk.Label(
            titlebar, text="Chưa mở ảnh",
            font=("Segoe UI", 9),
            fg="#C8C8C8", bg=self.TITLEBAR,
        )
        self.doc_label.pack(side=tk.RIGHT, padx=14)

        # ----- Menu bar -----
        menubar = tk.Frame(self.root, bg=self.PANEL, height=28)
        menubar.pack(fill=tk.X)
        menubar.pack_propagate(False)

        for text, cmd in [
            ("Tệp", None), ("Chỉnh sửa", None), ("Ảnh", None),
            ("Bộ lọc", None), ("Xem", None),
        ]:
            lbl = tk.Label(
                menubar, text=text, font=("Segoe UI", 9),
                fg=self.TEXT, bg=self.PANEL, padx=10, cursor="hand2",
            )
            lbl.pack(side=tk.LEFT, pady=4)
            if text == "Tệp":
                lbl.bind("<Button-1>", lambda e: self.mo_anh())

        # ----- Thanh công cụ -----
        toolbar = tk.Frame(self.root, bg=self.TOOLBAR, height=42)
        toolbar.pack(fill=tk.X)
        toolbar.pack_propagate(False)
        tk.Frame(self.root, bg=self.BORDER, height=1).pack(fill=tk.X)

        tb = tk.Frame(toolbar, bg=self.TOOLBAR)
        tb.pack(fill=tk.X, padx=6)

        self._tb_btn(tb, "Mở ảnh", self.mo_anh)
        self._tb_btn(tb, "Lưu", self.luu_anh)
        self._sep(tb)
        self._tb_btn(tb, "Hệ màu", self.toggle_mau, key="mau")
        self._tb_btn(tb, "Lọc", self.toggle_loc, key="loc")
        self._tb_btn(tb, "Biến đổi", self.toggle_bien_doi, key="bien_doi")
        self._tb_btn(tb, "Độ sáng / Tương phản", self.toggle_dieu_chinh, key="dieu_chinh")
        self._tb_btn(tb, "Lấy màu", self.toggle_cham_diem, key="cham_diem")
        self._sep(tb)
        self._tb_btn(tb, "Hoàn tác", self.undo)
        self._tb_btn(tb, "Làm lại", self.redo)
        self._tb_btn(tb, "Đặt lại", self.reset_anh)

        # ----- Main workspace -----
        main = tk.Frame(self.root, bg=self.BG)
        main.pack(fill=tk.BOTH, expand=True)

        # Options panel (context bar)
        self.frame_lua_chon = tk.Frame(main, bg=self.PANEL, height=48)
        self.frame_lua_chon.pack(fill=tk.X)
        self.frame_lua_chon.pack_propagate(False)

        self.frame_dieu_chinh = tk.Frame(main, bg=self.PANEL, height=130)
        self.frame_dieu_chinh.pack(fill=tk.X)
        self.frame_dieu_chinh.pack_propagate(False)

        self.frame_gia_tri_mau = tk.Frame(main, bg=self.PANEL)
        self.frame_gia_tri_mau.pack(fill=tk.X)

        top_mau = tk.Frame(self.frame_gia_tri_mau, bg=self.PANEL)
        top_mau.pack(fill=tk.X, padx=12, pady=10)

        info_mau = tk.Frame(top_mau, bg=self.PANEL)
        info_mau.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.label_toa_do = tk.Label(
            info_mau, text="Chọn RGB / HSV / CMYK / YCbCr ở trên để xem giá trị các kênh",
            font=("Segoe UI", 9, "bold"), fg=self.ACCENT, bg=self.PANEL, anchor="w",
        )
        self.label_toa_do.pack(fill=tk.X)

        self.label_kenh_1 = tk.Label(
            info_mau, text="",
            font=("Consolas", 11), fg=self.TEXT, bg=self.PANEL, anchor="w",
        )
        self.label_kenh_1.pack(fill=tk.X, pady=(6, 0))
        self.label_kenh_2 = tk.Label(
            info_mau, text="",
            font=("Consolas", 11), fg=self.TEXT, bg=self.PANEL, anchor="w",
        )
        self.label_kenh_2.pack(fill=tk.X)
        self.label_kenh_3 = tk.Label(
            info_mau, text="",
            font=("Consolas", 11), fg=self.TEXT, bg=self.PANEL, anchor="w",
        )
        self.label_kenh_3.pack(fill=tk.X)
        self.label_kenh_4 = tk.Label(
            info_mau, text="",
            font=("Consolas", 11), fg=self.TEXT, bg=self.PANEL, anchor="w",
        )
        self.label_kenh_4.pack(fill=tk.X)

        self.label_mau_mau = tk.Label(
            info_mau, text="",
            font=("Consolas", 10), fg=self.MUTED, bg=self.PANEL, anchor="w",
        )
        self.label_mau_mau.pack(fill=tk.X, pady=(6, 0))

        # alias / swatch (dùng cho Lấy màu)
        swatch_border = tk.Frame(top_mau, bg="#111111", padx=1, pady=1)
        swatch_border.pack(side=tk.RIGHT, padx=(14, 0), anchor="n")
        self.swatch = tk.Canvas(
            swatch_border, width=56, height=56, bg="#555555",
            highlightthickness=0,
        )
        self.swatch.pack()

        self.label_rgb = self.label_kenh_1
        self.label_hsv = self.label_kenh_2
        self.label_cmyk = self.label_kenh_3
        self.label_ycbcr = self.label_kenh_4
        self.label_gia_tri_mau = self.label_toa_do

        # Canvas area
        canvas_wrap = tk.Frame(main, bg=self.BG)
        canvas_wrap.pack(fill=tk.BOTH, expand=True)

        tab_strip = tk.Frame(canvas_wrap, bg=self.PANEL_2, height=28)
        tab_strip.pack(fill=tk.X)
        tab_strip.pack_propagate(False)
        self.tab_label = tk.Label(
            tab_strip, text="  Chưa mở ảnh  ",
            font=("Segoe UI", 9),
            fg="#FFFFFF", bg="#4A4A4A", padx=8,
        )
        self.tab_label.pack(side=tk.LEFT, padx=(8, 0), pady=4)
        self.badge_he_mau = tk.Label(
            tab_strip, text="RGB / 8",
            font=("Segoe UI", 8),
            fg=self.MUTED, bg=self.PANEL_2, padx=10,
        )
        self.badge_he_mau.pack(side=tk.RIGHT, padx=10)

        self.canvas = tk.Canvas(
            canvas_wrap, bg=self.CANVAS_BG, highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        self._ve_placeholder()

        # Status bar
        tk.Frame(self.root, bg=self.BORDER, height=1).pack(fill=tk.X)
        status_bar = tk.Frame(self.root, bg=self.PANEL, height=26)
        status_bar.pack(fill=tk.X)
        status_bar.pack_propagate(False)

        self.status_label = tk.Label(
            status_bar, text="Sẵn sàng",
            font=("Segoe UI", 8), fg=self.MUTED, bg=self.PANEL,
        )
        self.status_label.pack(side=tk.LEFT, padx=10)

        self.info_label = tk.Label(
            status_bar, text="",
            font=("Segoe UI", 8), fg=self.TEXT, bg=self.PANEL,
        )
        self.info_label.pack(side=tk.RIGHT, padx=10)

        self.canvas.bind("<Configure>", lambda e: self._on_canvas_resize())

        self.frame_lua_chon.pack_forget()
        self.frame_dieu_chinh.pack_forget()
        self.frame_gia_tri_mau.pack_forget()

        self.tao_slider_dieu_chinh()

    def _ve_placeholder(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 400)
        h = max(self.canvas.winfo_height(), 300)
        cx, cy = w // 2, h // 2

        # checkerboard gợi ý vùng làm việc
        size = 16
        for row in range(cy // size - 4, cy // size + 5):
            for col in range(cx // size - 6, cx // size + 7):
                x0, y0 = col * size, row * size
                color = "#2A2A2A" if (row + col) % 2 == 0 else "#252525"
                self.canvas.create_rectangle(
                    x0, y0, x0 + size, y0 + size,
                    fill=color, outline="", tags="placeholder",
                )

        self.canvas.create_text(
            cx, cy - 8,
            text="Chưa có ảnh",
            font=("Segoe UI", 13), fill="#888888",
            tags="placeholder",
        )
        self.canvas.create_text(
            cx, cy + 16,
            text="Chọn Tệp → Mở ảnh   hoặc   nhấn «Mở ảnh» trên thanh công cụ",
            font=("Segoe UI", 9), fill="#666666",
            tags="placeholder",
        )

    def _on_canvas_resize(self):
        if self.anh_hien_thi_rgb is None:
            self._ve_placeholder()
        else:
            self.hien_thi_anh()

    def _set_menu_active(self):
        mapping = {
            "mau": self.hien_thi_mau,
            "loc": self.hien_thi_loc,
            "bien_doi": self.hien_thi_bien_doi,
            "dieu_chinh": self.hien_thi_dieu_chinh,
            "cham_diem": self.hien_thi_cham_diem,
        }
        for k, on in mapping.items():
            btn = self._menu_btns.get(k)
            if not btn:
                continue
            meta = self._menu_meta.get(id(btn))
            if not meta:
                continue
            meta["active"] = on
            if on:
                btn.config(bg=meta["active_bg"], fg=meta["active_fg"])
            else:
                btn.config(bg=meta["idle_bg"], fg=meta["idle_fg"])

    def _tao_chip(self, parent, text, command, active=False, color=None):
        bg = self.ACCENT if active else self.PANEL_2
        fg = "#FFFFFF" if active else self.TEXT
        btn = tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", 9),
            bg=bg, fg=fg,
            activebackground=self.ACCENT_DIM, activeforeground="#FFFFFF",
            relief=tk.FLAT, bd=0, padx=14, pady=5, cursor="hand2",
            highlightthickness=1,
            highlightbackground=self.ACCENT if active else self.BORDER_SOFT,
            highlightcolor=self.ACCENT,
        )
        btn.pack(side=tk.LEFT, padx=3, pady=4)

        def on_enter(_e, b=btn, a=active):
            if not a:
                b.config(bg=self.HOVER)

        def on_leave(_e, b=btn, a=active):
            b.config(bg=self.ACCENT if a else self.PANEL_2)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def tao_slider_dieu_chinh(self):
        for widget in self.frame_dieu_chinh.winfo_children():
            widget.destroy()

        inner = tk.Frame(self.frame_dieu_chinh, bg=self.PANEL)
        inner.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        tk.Label(
            inner, text="Độ sáng / Tương phản",
            font=("Segoe UI", 8, "bold"), fg=self.MUTED, bg=self.PANEL, anchor="w",
        ).pack(fill=tk.X, pady=(0, 6))

        self.sliders = {}
        self.slider_labels = {}

        for ten, min_val, max_val, default in [
            ("Độ sáng", -100, 100, 0),
            ("Tương phản", -100, 100, 0),
        ]:
            row = tk.Frame(inner, bg=self.PANEL)
            row.pack(fill=tk.X, pady=2)

            tk.Label(
                row, text=ten, font=("Segoe UI", 9),
                fg=self.TEXT, bg=self.PANEL, width=12, anchor="w",
            ).pack(side=tk.LEFT)

            val_label = tk.Label(
                row, text=str(default), font=("Segoe UI", 9),
                fg=self.ACCENT, bg=self.PANEL, width=4,
            )
            val_label.pack(side=tk.RIGHT)
            self.slider_labels[ten] = val_label

            slider = tk.Scale(
                row, from_=min_val, to=max_val, orient=tk.HORIZONTAL,
                bg=self.PANEL, fg=self.TEXT, highlightthickness=0,
                troughcolor="#1A1A1A", length=480, showvalue=0,
                sliderrelief=tk.FLAT, bd=0, activebackground=self.ACCENT,
                command=lambda v, t=ten: self.cap_nhat_gia_tri(t, v),
            )
            slider.set(default)
            slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
            self.sliders[ten] = slider

        btn_row = tk.Frame(inner, bg=self.PANEL)
        btn_row.pack(fill=tk.X, pady=(8, 0))
        self._nut(btn_row, "Áp dụng", self.ap_dung_dieu_chinh, style="primary").pack(side=tk.LEFT)
        self._nut(btn_row, "Đặt lại", self.reset_slider, style="ghost").pack(side=tk.LEFT, padx=6)

    def cap_nhat_gia_tri(self, ten, val):
        label = self.slider_labels.get(ten)
        if label:
            label.config(text=str(int(float(val))))

    def reset_slider(self):
        for ten, slider in self.sliders.items():
            slider.set(0)
            self.slider_labels[ten].config(text="0")

    def ap_dung_dieu_chinh(self):
        if self.anh_goc is None:
            return
        if self.he_mau_hien_tai != "RGB":
            messagebox.showinfo("Thông báo", "Hãy chuyển về RGB trước khi điều chỉnh.")
            return

        self.luu_trang_thai()
        do_sang = self.sliders["Độ sáng"].get()
        tuong_phan = self.sliders["Tương phản"].get()
        a = max(0.1, 1.0 + tuong_phan / 50.0)
        b = float(do_sang)
        img = self.anh_goc.astype(np.float32)
        mean = np.mean(img)
        img = a * (img - mean) + mean + b
        self.anh_hien_tai = np.clip(img, 0, 255).astype(np.uint8)
        self.cap_nhat_anh_hien_thi()
        self.hien_thi_anh()
        self.status_label.config(text=f"Đã áp dụng: sáng={do_sang}, tương phản={tuong_phan}")

    # ======================== HIỂN THỊ ========================

    def cap_nhat_anh_hien_thi(self):
        if self.anh_hien_tai is None:
            self.anh_hien_thi_rgb = None
            return
        self.anh_hien_thi_rgb = self.sang_rgb_de_hien_thi(
            self.anh_hien_tai, self.he_mau_hien_tai
        )

    def hien_thi_anh(self):
        if self.anh_hien_thi_rgb is None:
            return
        try:
            img = Image.fromarray(self.anh_hien_thi_rgb)
            w = self.canvas.winfo_width()
            h = self.canvas.winfo_height()
            if w <= 10 or h <= 10:
                return

            orig_w, orig_h = img.size
            scale = min((w - 24) / orig_w, (h - 24) / orig_h, 1.0)
            disp_w = max(1, int(orig_w * scale))
            disp_h = max(1, int(orig_h * scale))
            img = img.resize((disp_w, disp_h), Image.Resampling.LANCZOS)

            self._anh_scale = scale
            self._anh_disp_size = (disp_w, disp_h)
            x = (w - disp_w) // 2
            y = (h - disp_h) // 2
            self._anh_offset = (x, y)

            self.photo = ImageTk.PhotoImage(img)
            self.canvas.delete("all")
            self.canvas.create_rectangle(
                x - 1, y - 1, x + disp_w + 1, y + disp_h + 1,
                outline="#555555", width=1,
            )
            self.canvas.create_image(x, y, image=self.photo, anchor=tk.NW)
            self.cap_nhat_thong_tin()
        except Exception as e:
            print(f"Lỗi hiển thị: {e}")

    def cap_nhat_thong_tin(self):
        if self.anh_hien_tai is not None:
            shape = self.anh_hien_tai.shape
            h, w = shape[0], shape[1]
            c = shape[2] if len(shape) == 3 else 1
            self.info_label.config(text=f"{w} × {h} px   ·   {c} kênh   ·   {self.he_mau_hien_tai}/8")
            self.badge_he_mau.config(text=f"{self.he_mau_hien_tai} / 8")

    # ======================== UNDO / REDO ========================

    def luu_trang_thai(self):
        if self.anh_hien_tai is not None:
            self.lich_su.append((self.anh_hien_tai.copy(), self.he_mau_hien_tai))
            if len(self.lich_su) > 30:
                self.lich_su.pop(0)
            self.lich_su_redo = []

    def undo(self):
        if len(self.lich_su) > 1:
            self.lich_su_redo.append(self.lich_su.pop())
            anh, he = self.lich_su[-1]
            self.anh_hien_tai = anh.copy()
            self.he_mau_hien_tai = he
            self.cap_nhat_anh_hien_thi()
            self.hien_thi_anh()
            self.status_label.config(text="Hoàn tác")

    def redo(self):
        if self.lich_su_redo:
            item = self.lich_su_redo.pop()
            self.lich_su.append(item)
            anh, he = item
            self.anh_hien_tai = anh.copy()
            self.he_mau_hien_tai = he
            self.cap_nhat_anh_hien_thi()
            self.hien_thi_anh()
            self.status_label.config(text="Làm lại")

    # ======================== I/O ========================

    def mo_anh(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Ảnh", "*.bmp *.png *.jpg *.jpeg *.tiff")]
        )
        if not file_path:
            return
        try:
            img = Image.open(file_path).convert("RGB")
            rgb = np.array(img)
            self.anh_goc = rgb[:, :, ::-1].copy()
            self.anh_hien_tai = self.anh_goc.copy()
            self.he_mau_hien_tai = "RGB"
            self.lich_su = [(self.anh_hien_tai.copy(), "RGB")]
            self.lich_su_redo = []
            self.cap_nhat_anh_hien_thi()
            self.hien_thi_anh()
            ten = file_path.replace("\\", "/").split("/")[-1]
            self.status_label.config(text=f"Đã mở: {ten}")
            self.doc_label.config(text=ten)
            self.tab_label.config(text=f"  {ten}  ")
            self.root.title(f"PixLab — {ten}")
            if self.hien_thi_cham_diem:
                self.bat_cham_diem(force_on=True)
            if self.hien_thi_mau:
                self.hien_thi_gia_tri_he_mau(self.he_mau_hien_tai)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể mở ảnh: {e}")

    def luu_anh(self):
        if self.anh_hien_thi_rgb is None:
            messagebox.showwarning("Cảnh báo", "Chưa có ảnh để lưu!")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("BMP", "*.bmp"), ("JPEG", "*.jpg")],
        )
        if file_path:
            try:
                Image.fromarray(self.anh_hien_thi_rgb).save(file_path)
                ten = file_path.replace("\\", "/").split("/")[-1]
                self.status_label.config(text=f"Đã lưu: {ten}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu: {e}")

    def reset_anh(self):
        if self.anh_goc is None:
            return
        self.anh_hien_tai = self.anh_goc.copy()
        self.he_mau_hien_tai = "RGB"
        self.lich_su = [(self.anh_hien_tai.copy(), "RGB")]
        self.lich_su_redo = []
        self.reset_slider()
        self.cap_nhat_anh_hien_thi()
        self.hien_thi_anh()
        self.status_label.config(text="Đã reset về ảnh gốc")

    # ======================== TOGGLE ========================

    def _tat_tat_ca_panel(self):
        self.hien_thi_mau = False
        self.hien_thi_loc = False
        self.hien_thi_bien_doi = False
        self.hien_thi_dieu_chinh = False
        self.hien_thi_cham_diem = False

    def toggle_mau(self):
        on = not self.hien_thi_mau
        was_pick = self.mode_cham_diem and self.hien_thi_cham_diem
        self._tat_tat_ca_panel()
        self.hien_thi_mau = on
        if was_pick or self.mode_cham_diem:
            self.bat_cham_diem(force_on=False)
        self.cap_nhat_hien_thi()
        if on and self.anh_hien_tai is not None:
            self.hien_thi_gia_tri_he_mau(self.he_mau_hien_tai)

    def toggle_loc(self):
        on = not self.hien_thi_loc
        was_cham = self.mode_cham_diem
        self._tat_tat_ca_panel()
        self.hien_thi_loc = on
        if was_cham:
            self.bat_cham_diem(force_on=False)
        self.cap_nhat_hien_thi()

    def toggle_bien_doi(self):
        on = not self.hien_thi_bien_doi
        was_cham = self.mode_cham_diem
        self._tat_tat_ca_panel()
        self.hien_thi_bien_doi = on
        if was_cham:
            self.bat_cham_diem(force_on=False)
        self.cap_nhat_hien_thi()

    def toggle_dieu_chinh(self):
        on = not self.hien_thi_dieu_chinh
        was_cham = self.mode_cham_diem
        self._tat_tat_ca_panel()
        self.hien_thi_dieu_chinh = on
        if was_cham:
            self.bat_cham_diem(force_on=False)
        self.cap_nhat_hien_thi()

    def toggle_cham_diem(self):
        on = not self.hien_thi_cham_diem
        self._tat_tat_ca_panel()
        self.hien_thi_cham_diem = on
        self.bat_cham_diem(force_on=on)
        self.cap_nhat_hien_thi()

    def cap_nhat_hien_thi(self):
        self.frame_lua_chon.pack_forget()
        self.frame_dieu_chinh.pack_forget()
        self.frame_gia_tri_mau.pack_forget()

        if self.hien_thi_mau:
            self.frame_lua_chon.pack(fill=tk.X)
            self.frame_gia_tri_mau.pack(fill=tk.X)
            self.hien_thi_lua_chon_mau()
        elif self.hien_thi_loc:
            self.frame_lua_chon.pack(fill=tk.X)
            self.hien_thi_lua_chon_loc()
        elif self.hien_thi_bien_doi:
            self.frame_lua_chon.config(height=56)
            self.frame_lua_chon.pack(fill=tk.X)
            self.hien_thi_lua_chon_bien_doi()
        elif self.hien_thi_dieu_chinh:
            self.frame_dieu_chinh.pack(fill=tk.X)
            self.frame_dieu_chinh.config(height=130)
        elif self.hien_thi_cham_diem:
            self.frame_gia_tri_mau.pack(fill=tk.X)
            self.frame_lua_chon.pack(fill=tk.X)
            self.hien_thi_lua_chon_cham_diem()

        self._set_menu_active()

    def _fill_option_row(self, items, on_click, active_value=None, color=None, title="Tùy chọn"):
        for widget in self.frame_lua_chon.winfo_children():
            widget.destroy()

        bar = tk.Frame(self.frame_lua_chon, bg=self.PANEL)
        bar.pack(fill=tk.BOTH, expand=True, padx=8)

        tk.Label(
            bar, text=title,
            font=("Segoe UI", 8), fg=self.MUTED, bg=self.PANEL,
        ).pack(side=tk.LEFT, padx=(4, 10))

        for text, value in items:
            self._tao_chip(
                bar, text,
                lambda v=value: on_click(v),
                active=(value == active_value),
            )

    # ======================== HỆ MÀU ========================

    def hien_thi_lua_chon_mau(self):
        for widget in self.frame_lua_chon.winfo_children():
            widget.destroy()

        bar = tk.Frame(self.frame_lua_chon, bg=self.PANEL)
        bar.pack(fill=tk.BOTH, expand=True, padx=8)

        tk.Label(
            bar, text="Chọn hệ màu",
            font=("Segoe UI", 8), fg=self.MUTED, bg=self.PANEL,
        ).pack(side=tk.LEFT, padx=(4, 10))

        for text, value in [
            ("RGB", "RGB"), ("HSV", "HSV"), ("CMYK", "CMYK"), ("YCbCr", "YCbCr"),
        ]:
            self._tao_chip(
                bar, text,
                lambda v=value: self.chon_mau(v),
                active=(value == self.he_mau_hien_tai),
            )

        tk.Label(
            bar, text="→ Bấm nút để xem giá trị các kênh",
            font=("Segoe UI", 8), fg=self.ACCENT, bg=self.PANEL,
        ).pack(side=tk.LEFT, padx=12)

    def chon_mau(self, target):
        """Bấm RGB/HSV/CMYK/YCbCr → chuyển hệ màu + hiện giá trị kênh."""
        if self.anh_hien_tai is None:
            messagebox.showwarning("Cảnh báo", "Chưa có ảnh!")
            return

        if target != self.he_mau_hien_tai:
            self.luu_trang_thai()
            try:
                rgb = self.sang_rgb_de_hien_thi(self.anh_hien_tai, self.he_mau_hien_tai)
                bgr = rgb[:, :, ::-1]

                if target == "RGB":
                    self.anh_hien_tai = bgr
                elif target == "HSV":
                    self.anh_hien_tai = self.rgb_sang_hsv(bgr)
                elif target == "CMYK":
                    self.anh_hien_tai = self.rgb_sang_cmyk(bgr)
                elif target == "YCbCr":
                    self.anh_hien_tai = self.rgb_sang_ycbcr(bgr)

                self.he_mau_hien_tai = target
                self.cap_nhat_anh_hien_thi()
                self.hien_thi_anh()
            except Exception as e:
                messagebox.showerror("Lỗi", str(e))
                return

        self.he_mau_hien_tai = target
        self.hien_thi_lua_chon_mau()
        self.hien_thi_gia_tri_he_mau(target)
        self.status_label.config(text=f"Đã chọn hệ màu {target} — xem giá trị kênh bên dưới")

    def hien_thi_gia_tri_he_mau(self, he_mau):
        """Hiện giá trị trung bình / min / max của từng kênh khi bấm hệ màu."""
        if self.anh_hien_tai is None:
            return

        anh = self.anh_hien_tai.astype(np.float64)
        h, w = anh.shape[:2]
        cy, cx = h // 2, w // 2
        pixel = anh[cy, cx]

        # RGB hiển thị để tô swatch
        rgb_view = self.sang_rgb_de_hien_thi(self.anh_hien_tai, he_mau)
        pr, pg, pb = [int(v) for v in rgb_view[cy, cx]]
        hex_color = f"#{pr:02X}{pg:02X}{pb:02X}"
        self.swatch.configure(bg=hex_color)

        def thong_ke(kenh):
            return float(np.mean(kenh)), float(np.min(kenh)), float(np.max(kenh))

        self.label_toa_do.config(
            text=f"Hệ màu {he_mau} — giá trị các kênh trên toàn ảnh  ({w}×{h} px)"
        )

        if he_mau == "RGB":
            # anh đang BGR
            b, g, r = anh[:, :, 0], anh[:, :, 1], anh[:, :, 2]
            mr, mir, mar = thong_ke(r)
            mg, mig, mag = thong_ke(g)
            mb, mib, mab = thong_ke(b)
            self.label_kenh_1.config(
                text=f"R (Đỏ)         trung bình = {mr:6.1f}    min = {mir:6.1f}    max = {mar:6.1f}"
            )
            self.label_kenh_2.config(
                text=f"G (Xanh lục)   trung bình = {mg:6.1f}    min = {mig:6.1f}    max = {mag:6.1f}"
            )
            self.label_kenh_3.config(
                text=f"B (Xanh dương) trung bình = {mb:6.1f}    min = {mib:6.1f}    max = {mab:6.1f}"
            )
            self.label_kenh_4.config(text="")
            self.label_mau_mau.config(
                text=f"Pixel giữa ảnh ({cx}, {cy}):  R={int(pixel[2])}  G={int(pixel[1])}  B={int(pixel[0])}   ·   HEX {hex_color}"
            )

        elif he_mau == "HSV":
            # H lưu 0-180 → nhân 2 ra độ; S,V 0-255 → %
            H, S, V = anh[:, :, 0] * 2.0, anh[:, :, 1] / 255.0 * 100.0, anh[:, :, 2] / 255.0 * 100.0
            mh, mih, mah = thong_ke(H)
            ms, mis, mas = thong_ke(S)
            mv, miv, mav = thong_ke(V)
            self.label_kenh_1.config(
                text=f"H (Hue – màu sắc)     trung bình = {mh:6.1f}°   min = {mih:6.1f}°   max = {mah:6.1f}°"
            )
            self.label_kenh_2.config(
                text=f"S (Saturation – bão hòa) trung bình = {ms:6.1f}%   min = {mis:6.1f}%   max = {mas:6.1f}%"
            )
            self.label_kenh_3.config(
                text=f"V (Value – độ sáng)   trung bình = {mv:6.1f}%   min = {miv:6.1f}%   max = {mav:6.1f}%"
            )
            self.label_kenh_4.config(text="")
            self.label_mau_mau.config(
                text=f"Pixel giữa ảnh ({cx}, {cy}):  H={pixel[0]*2:.1f}°  S={pixel[1]/255*100:.1f}%  V={pixel[2]/255*100:.1f}%"
            )

        elif he_mau == "CMYK":
            C = anh[:, :, 0] / 255.0 * 100.0
            M = anh[:, :, 1] / 255.0 * 100.0
            Y = anh[:, :, 2] / 255.0 * 100.0
            K = anh[:, :, 3] / 255.0 * 100.0
            mc, mic, mac = thong_ke(C)
            mm, mim, mam = thong_ke(M)
            my, miy, may = thong_ke(Y)
            mk, mik, mak = thong_ke(K)
            self.label_kenh_1.config(
                text=f"C (Cyan)      trung bình = {mc:6.1f}%   min = {mic:6.1f}%   max = {mac:6.1f}%"
            )
            self.label_kenh_2.config(
                text=f"M (Magenta)   trung bình = {mm:6.1f}%   min = {mim:6.1f}%   max = {mam:6.1f}%"
            )
            self.label_kenh_3.config(
                text=f"Y (Yellow)    trung bình = {my:6.1f}%   min = {miy:6.1f}%   max = {may:6.1f}%"
            )
            self.label_kenh_4.config(
                text=f"K (Black)     trung bình = {mk:6.1f}%   min = {mik:6.1f}%   max = {mak:6.1f}%"
            )
            self.label_mau_mau.config(
                text=(
                    f"Pixel giữa ảnh ({cx}, {cy}):  "
                    f"C={pixel[0]/255*100:.1f}%  M={pixel[1]/255*100:.1f}%  "
                    f"Y={pixel[2]/255*100:.1f}%  K={pixel[3]/255*100:.1f}%"
                )
            )

        elif he_mau == "YCbCr":
            Yc, Cb, Cr = anh[:, :, 0], anh[:, :, 1], anh[:, :, 2]
            my, miy, may = thong_ke(Yc)
            mcb, micb, macb = thong_ke(Cb)
            mcr, micr, macr = thong_ke(Cr)
            self.label_kenh_1.config(
                text=f"Y  (Độ sáng)     trung bình = {my:6.1f}   min = {miy:6.1f}   max = {may:6.1f}"
            )
            self.label_kenh_2.config(
                text=f"Cb (Sắc độ xanh) trung bình = {mcb:6.1f}   min = {micb:6.1f}   max = {macb:6.1f}"
            )
            self.label_kenh_3.config(
                text=f"Cr (Sắc độ đỏ)   trung bình = {mcr:6.1f}   min = {micr:6.1f}   max = {macr:6.1f}"
            )
            self.label_kenh_4.config(text="")
            self.label_mau_mau.config(
                text=f"Pixel giữa ảnh ({cx}, {cy}):  Y={pixel[0]:.1f}  Cb={pixel[1]:.1f}  Cr={pixel[2]:.1f}"
            )

    # ======================== LỌC ========================

    def hien_thi_lua_chon_loc(self):
        self._fill_option_row(
            [
                ("Trung bình", "Trung bình"),
                ("Trung vị", "Trung vị"),
                ("Cực đại", "Cực đại"),
                ("Cực tiểu", "Cực tiểu"),
            ],
            self.chon_loc,
        )

    def chon_loc(self, value):
        if self.anh_hien_tai is None:
            messagebox.showwarning("Cảnh báo", "Chưa có ảnh!")
            return
        self.luu_trang_thai()
        if not self._dam_bao_rgb():
            return
        self.status_label.config(text=f"Đang lọc {value}...")
        self.root.update_idletasks()
        self.anh_hien_tai = self.loc_khong_gian(self.anh_hien_tai, value, 3)
        self.he_mau_hien_tai = "RGB"
        self.cap_nhat_anh_hien_thi()
        self.hien_thi_anh()
        self.status_label.config(text=f"Đã áp dụng lọc {value} (viết tay, k=3)")

    def loc_khong_gian(self, image, loai, ksize):
        height, width, channels = image.shape
        pad = ksize // 2
        padded = np.pad(image, ((pad, pad), (pad, pad), (0, 0)), mode="edge")
        result = np.zeros_like(image, dtype=np.float32)

        for c in range(channels):
            for y in range(height):
                for x in range(width):
                    window = padded[y:y + ksize, x:x + ksize, c]
                    flat = window.reshape(-1)
                    if loai == "Trung bình":
                        val = self._trung_binh(flat)
                    elif loai == "Trung vị":
                        val = self._trung_vi(flat)
                    elif loai == "Cực đại":
                        val = self._cuc_dai(flat)
                    elif loai == "Cực tiểu":
                        val = self._cuc_tieu(flat)
                    else:
                        val = flat[len(flat) // 2]
                    result[y, x, c] = val
        return np.clip(result, 0, 255).astype(np.uint8)

    @staticmethod
    def _trung_binh(arr):
        s = 0.0
        for v in arr:
            s += float(v)
        return s / len(arr)

    @staticmethod
    def _trung_vi(arr):
        a = sorted(float(v) for v in arr)
        n = len(a)
        mid = n // 2
        if n % 2 == 1:
            return a[mid]
        return (a[mid - 1] + a[mid]) / 2.0

    @staticmethod
    def _cuc_dai(arr):
        m = float(arr[0])
        for v in arr:
            if float(v) > m:
                m = float(v)
        return m

    @staticmethod
    def _cuc_tieu(arr):
        m = float(arr[0])
        for v in arr:
            if float(v) < m:
                m = float(v)
        return m

    # ======================== BIẾN ĐỔI CƠ BẢN ========================

    def _dam_bao_rgb(self):
        """Chuyển ảnh về RGB (BGR nội bộ) nếu đang ở hệ màu khác."""
        if self.anh_hien_tai is None:
            return False
        if self.he_mau_hien_tai == "RGB":
            return True
        rgb = self.sang_rgb_de_hien_thi(self.anh_hien_tai, self.he_mau_hien_tai)
        self.anh_hien_tai = rgb[:, :, ::-1].copy()
        self.he_mau_hien_tai = "RGB"
        self.cap_nhat_anh_hien_thi()
        return True

    def hien_thi_lua_chon_bien_doi(self):
        self._fill_option_row(
            [
                ("Âm bản", "Âm bản"),
                ("Log", "Log"),
                ("Gamma sáng", "Gamma sáng"),
                ("Gamma tối", "Gamma tối"),
            ],
            self.chon_bien_doi,
            title="Biến đổi",
        )

    def chon_bien_doi(self, value):
        """Áp dụng phép biến đổi điểm ảnh cơ bản (âm bản, log, gamma)."""
        if self.anh_hien_tai is None:
            messagebox.showwarning("Cảnh báo", "Chưa có ảnh!")
            return

        self.luu_trang_thai()

        if not self._dam_bao_rgb():
            return

        # Luôn xử lý trên RGB rồi mới lưu lại BGR — tránh lệch màu R/B
        rgb = self.anh_hien_tai[:, :, ::-1].astype(np.float32)

        if value == "Âm bản":
            # s = 255 - r  (đảo từng kênh R, G, B)
            result_rgb = 255.0 - rgb
        elif value == "Log":
            c = 255.0 / math.log(1.0 + 255.0)
            result_rgb = c * np.log1p(rgb)
        elif value == "Gamma sáng":
            r = np.clip(rgb / 255.0, 0.0, 1.0)
            result_rgb = 255.0 * np.power(r, 0.5)
        elif value == "Gamma tối":
            r = np.clip(rgb / 255.0, 0.0, 1.0)
            result_rgb = 255.0 * np.power(r, 2.0)
        else:
            return

        self.anh_hien_tai = np.clip(result_rgb, 0, 255).astype(np.uint8)[:, :, ::-1]
        self.he_mau_hien_tai = "RGB"
        self.cap_nhat_anh_hien_thi()
        self.hien_thi_anh()
        self.badge_he_mau.config(text="RGB / 8")
        self.status_label.config(text=f"Đã áp dụng biến đổi: {value}")

    # ======================== LẤY MÀU ========================

    def hien_thi_lua_chon_cham_diem(self):
        for widget in self.frame_lua_chon.winfo_children():
            widget.destroy()

        bar = tk.Frame(self.frame_lua_chon, bg=self.PANEL)
        bar.pack(fill=tk.BOTH, expand=True, padx=8)

        trang_thai = "Đang bật — click vào ảnh" if self.mode_cham_diem else "Đang tắt"
        tk.Label(
            bar,
            text=f"Lấy màu: {trang_thai}",
            font=("Segoe UI", 9), fg=self.TEXT, bg=self.PANEL,
        ).pack(side=tk.LEFT, padx=6, pady=12)

        self._nut(
            bar,
            "Tắt" if self.mode_cham_diem else "Bật",
            lambda: self.bat_cham_diem(),
            style="primary" if self.mode_cham_diem else "ghost",
        ).pack(side=tk.RIGHT, pady=8, padx=6)

    def bat_cham_diem(self, force_on=None):
        if force_on is True and self.anh_hien_tai is None:
            self.mode_cham_diem = False
            self.status_label.config(text="Mở ảnh trước, rồi click vào ảnh để xem giá trị màu")
            return
        if self.anh_hien_tai is None and force_on is not False:
            messagebox.showwarning("Cảnh báo", "Chưa có ảnh!")
            return

        if force_on is None:
            self.mode_cham_diem = not self.mode_cham_diem
        else:
            self.mode_cham_diem = force_on

        if self.mode_cham_diem:
            self.canvas.bind("<Button-1>", self.chon_mau_tu_anh)
            self.canvas.config(cursor="crosshair")
            self.status_label.config(text="Click vào ảnh để xem giá trị màu")
        else:
            self.canvas.unbind("<Button-1>")
            self.canvas.config(cursor="")
            self.canvas.delete("marker")
            if force_on is False:
                pass
            else:
                self.status_label.config(text="Đã tắt chế độ lấy màu")

        if self.hien_thi_cham_diem:
            self.hien_thi_lua_chon_cham_diem()

    def chon_mau_tu_anh(self, event):
        if not self.mode_cham_diem or self.anh_hien_thi_rgb is None:
            return

        ox, oy = self._anh_offset
        disp_w, disp_h = self._anh_disp_size
        x, y = event.x, event.y

        if x < ox or y < oy or x >= ox + disp_w or y >= oy + disp_h:
            self.status_label.config(text="Click ngoài vùng ảnh")
            return

        img_h, img_w = self.anh_hien_thi_rgb.shape[:2]
        px = int((x - ox) / self._anh_scale)
        py = int((y - oy) / self._anh_scale)
        px = max(0, min(px, img_w - 1))
        py = max(0, min(py, img_h - 1))

        r, g, b = [int(v) for v in self.anh_hien_thi_rgb[py, px]]
        h, s, v = self.pixel_rgb_sang_hsv(r, g, b)
        c, m, y_c, k = self.pixel_rgb_sang_cmyk(r, g, b)
        Y, Cb, Cr = self.pixel_rgb_sang_ycbcr(r, g, b)

        hex_color = f"#{r:02X}{g:02X}{b:02X}"
        self.label_toa_do.config(
            text=f"Lấy màu tại pixel ({px}, {py})   ·   HEX {hex_color}"
        )
        self.label_kenh_1.config(text=f"RGB    :  R = {r:3d}     G = {g:3d}     B = {b:3d}")
        self.label_kenh_2.config(text=f"HSV    :  H = {h:6.1f}°   S = {s:5.1f}%   V = {v:5.1f}%")
        self.label_kenh_3.config(text=f"CMYK   :  C = {c:5.1f}%   M = {m:5.1f}%   Y = {y_c:5.1f}%   K = {k:5.1f}%")
        self.label_kenh_4.config(text=f"YCbCr  :  Y = {Y:6.1f}    Cb = {Cb:6.1f}    Cr = {Cr:6.1f}")
        self.label_mau_mau.config(text="")

        self.swatch.delete("all")
        self.swatch.configure(bg=hex_color)

        self.canvas.delete("marker")
        self.canvas.create_oval(
            x - 8, y - 8, x + 8, y + 8,
            outline="#FFFFFF", width=1, tags="marker",
        )
        self.canvas.create_oval(
            x - 7, y - 7, x + 7, y + 7,
            outline="#000000", width=1, tags="marker",
        )
        self.canvas.create_line(x - 12, y, x - 4, y, fill="#FFFFFF", tags="marker")
        self.canvas.create_line(x + 4, y, x + 12, y, fill="#FFFFFF", tags="marker")
        self.canvas.create_line(x, y - 12, x, y - 4, fill="#FFFFFF", tags="marker")
        self.canvas.create_line(x, y + 4, x, y + 12, fill="#FFFFFF", tags="marker")
        self.canvas.create_text(
            x + 14, y - 12,
            text=f"R{r} G{g} B{b}",
            fill="#FFFFFF", font=("Segoe UI", 9),
            tags="marker", anchor="w",
        )
        self.status_label.config(
            text=f"({px}, {py})  RGB({r},{g},{b})  HSV({h:.0f}°,{s:.0f}%,{v:.0f}%)"
        )

    @staticmethod
    def pixel_rgb_sang_hsv(r, g, b):
        rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
        max_v = max(rf, gf, bf)
        min_v = min(rf, gf, bf)
        delta = max_v - min_v

        if delta == 0:
            h = 0.0
        elif max_v == rf:
            h = 60.0 * (((gf - bf) / delta) % 6)
        elif max_v == gf:
            h = 60.0 * (((bf - rf) / delta) + 2)
        else:
            h = 60.0 * (((rf - gf) / delta) + 4)
        if h < 0:
            h += 360.0

        s = 0.0 if max_v == 0 else (delta / max_v) * 100.0
        v = max_v * 100.0
        return h, s, v

    @staticmethod
    def pixel_rgb_sang_cmyk(r, g, b):
        rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
        k = 1.0 - max(rf, gf, bf)
        if k >= 1.0 - 1e-9:
            return 0.0, 0.0, 0.0, 100.0
        c = (1.0 - rf - k) / (1.0 - k) * 100.0
        m = (1.0 - gf - k) / (1.0 - k) * 100.0
        y = (1.0 - bf - k) / (1.0 - k) * 100.0
        return c, m, y, k * 100.0

    @staticmethod
    def pixel_rgb_sang_ycbcr(r, g, b):
        Y = 0.299 * r + 0.587 * g + 0.114 * b
        Cb = -0.168736 * r - 0.331264 * g + 0.5 * b + 128
        Cr = 0.5 * r - 0.418688 * g - 0.081312 * b + 128
        return Y, Cb, Cr

    # ======================== CHUYỂN ĐỔI ẢNH ========================

    def sang_rgb_de_hien_thi(self, anh, he_mau):
        if he_mau == "RGB":
            return anh[:, :, ::-1].copy()
        if he_mau == "HSV":
            return self.hsv_sang_rgb(anh)
        if he_mau == "CMYK":
            return self.cmyk_sang_rgb(anh)
        if he_mau == "YCbCr":
            return self.ycbcr_sang_rgb(anh)
        return anh[:, :, :3][:, :, ::-1].copy()

    def rgb_sang_hsv(self, bgr):
        rgb = bgr.astype(np.float32) / 255.0
        r, g, b = rgb[:, :, 2], rgb[:, :, 1], rgb[:, :, 0]
        max_v = np.maximum(np.maximum(r, g), b)
        min_v = np.minimum(np.minimum(r, g), b)
        diff = max_v - min_v

        h = np.zeros_like(max_v)
        mask = diff > 1e-8
        m = mask & (max_v == r)
        h[m] = (60.0 * ((g[m] - b[m]) / diff[m])) % 360
        m = mask & (max_v == g) & (max_v != r)
        h[m] = 60.0 * (2.0 + (b[m] - r[m]) / diff[m])
        m = mask & (max_v == b) & (max_v != r) & (max_v != g)
        h[m] = 60.0 * (4.0 + (r[m] - g[m]) / diff[m])
        h[h < 0] += 360.0

        s = np.zeros_like(max_v)
        m = max_v > 1e-8
        s[m] = diff[m] / max_v[m]
        v = max_v
        return np.stack([h / 2.0, s * 255.0, v * 255.0], axis=2).astype(np.uint8)

    def hsv_sang_rgb(self, hsv):
        h = hsv[:, :, 0].astype(np.float32) * 2.0
        s = hsv[:, :, 1].astype(np.float32) / 255.0
        v = hsv[:, :, 2].astype(np.float32) / 255.0

        c = v * s
        x = c * (1.0 - np.abs((h / 60.0) % 2.0 - 1.0))
        m = v - c

        r = np.zeros_like(h)
        g = np.zeros_like(h)
        b = np.zeros_like(h)

        mask = (h >= 0) & (h < 60)
        r[mask], g[mask], b[mask] = c[mask], x[mask], 0
        mask = (h >= 60) & (h < 120)
        r[mask], g[mask], b[mask] = x[mask], c[mask], 0
        mask = (h >= 120) & (h < 180)
        r[mask], g[mask], b[mask] = 0, c[mask], x[mask]
        mask = (h >= 180) & (h < 240)
        r[mask], g[mask], b[mask] = 0, x[mask], c[mask]
        mask = (h >= 240) & (h < 300)
        r[mask], g[mask], b[mask] = x[mask], 0, c[mask]
        mask = (h >= 300) & (h < 360)
        r[mask], g[mask], b[mask] = c[mask], 0, x[mask]

        rgb = np.stack([(r + m) * 255, (g + m) * 255, (b + m) * 255], axis=2)
        return np.clip(rgb, 0, 255).astype(np.uint8)

    def rgb_sang_cmyk(self, bgr):
        rgb = bgr.astype(np.float32) / 255.0
        r, g, b = rgb[:, :, 2], rgb[:, :, 1], rgb[:, :, 0]
        k = 1.0 - np.maximum(np.maximum(r, g), b)
        denom = np.maximum(1.0 - k, 1e-6)
        c = (1.0 - r - k) / denom
        m = (1.0 - g - k) / denom
        y = (1.0 - b - k) / denom
        black = k >= 1.0 - 1e-6
        c[black] = m[black] = y[black] = 0.0
        return np.clip(np.stack([c, m, y, k], axis=2) * 255.0, 0, 255).astype(np.uint8)

    def cmyk_sang_rgb(self, cmyk):
        c = cmyk[:, :, 0].astype(np.float32) / 255.0
        m = cmyk[:, :, 1].astype(np.float32) / 255.0
        y = cmyk[:, :, 2].astype(np.float32) / 255.0
        k = cmyk[:, :, 3].astype(np.float32) / 255.0
        r = 255.0 * (1.0 - c) * (1.0 - k)
        g = 255.0 * (1.0 - m) * (1.0 - k)
        b = 255.0 * (1.0 - y) * (1.0 - k)
        return np.clip(np.stack([r, g, b], axis=2), 0, 255).astype(np.uint8)

    def rgb_sang_ycbcr(self, bgr):
        rgb = bgr.astype(np.float32)
        r, g, b = rgb[:, :, 2], rgb[:, :, 1], rgb[:, :, 0]
        Y = 0.299 * r + 0.587 * g + 0.114 * b
        Cb = -0.168736 * r - 0.331264 * g + 0.5 * b + 128
        Cr = 0.5 * r - 0.418688 * g - 0.081312 * b + 128
        return np.clip(np.stack([Y, Cb, Cr], axis=2), 0, 255).astype(np.uint8)

    def ycbcr_sang_rgb(self, ycbcr):
        Y = ycbcr[:, :, 0].astype(np.float32)
        Cb = ycbcr[:, :, 1].astype(np.float32) - 128.0
        Cr = ycbcr[:, :, 2].astype(np.float32) - 128.0
        r = Y + 1.402 * Cr
        g = Y - 0.344136 * Cb - 0.714136 * Cr
        b = Y + 1.772 * Cb
        return np.clip(np.stack([r, g, b], axis=2), 0, 255).astype(np.uint8)


if __name__ == "__main__":
    root = tk.Tk()
    app = XuLyAnh(root)
    root.mainloop()
