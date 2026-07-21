import tkinter as tk
from tkinter import filedialog, messagebox
import numpy as np
import math
from PIL import Image, ImageTk


class XuLyAnh:
    # Palette sáng, dễ nhìn (không dùng dark mode)
    BG = "#EEF2F6"
    PANEL = "#FFFFFF"
    SIDEBAR = "#F8FAFC"
    BORDER = "#D8E0EA"
    TEXT = "#1E293B"
    MUTED = "#64748B"
    ACCENT = "#0F766E"
    ACCENT_SOFT = "#CCFBF1"
    ACCENT_HOVER = "#0D9488"
    CANVAS_BG = "#E2E8F0"
    DANGER = "#DC2626"
    WARN = "#D97706"

    def __init__(self, root):
        self.root = root
        self.root.title("Xử lý ảnh — Hệ màu & Biến đổi cơ bản")
        self.root.geometry("1280x820")
        self.root.configure(bg=self.BG)
        self.root.minsize(960, 640)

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

        self.tao_giao_dien()

    # ======================== GIAO DIỆN ========================

    def _nut(self, parent, text, command, primary=False, width=None):
        """Nút phẳng, sáng."""
        bg = self.ACCENT if primary else self.PANEL
        fg = "#FFFFFF" if primary else self.TEXT
        active = self.ACCENT_HOVER if primary else self.ACCENT_SOFT
        btn = tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", 10),
            bg=bg, fg=fg, activebackground=active, activeforeground=fg,
            relief=tk.FLAT, bd=0, padx=14, pady=7, cursor="hand2",
            highlightthickness=1, highlightbackground=self.BORDER,
        )
        if width:
            btn.config(width=width)
        return btn

    def _menu_nut(self, parent, text, command, key=None, primary=False):
        """Nút trên thanh menu ngang."""
        bg = self.ACCENT if primary else self.PANEL
        fg = "#FFFFFF" if primary else self.TEXT
        active = self.ACCENT_HOVER if primary else self.ACCENT_SOFT
        btn = tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", 10),
            bg=bg, fg=fg, activebackground=active, activeforeground=fg,
            relief=tk.FLAT, bd=0, padx=12, pady=8, cursor="hand2",
            highlightthickness=1, highlightbackground=self.BORDER,
        )
        btn.pack(side=tk.LEFT, padx=3, pady=6)
        if key:
            self._menu_btns[key] = btn
        return btn

    def _menu_sep(self, parent):
        tk.Frame(parent, bg=self.BORDER, width=1).pack(
            side=tk.LEFT, fill=tk.Y, padx=6, pady=10,
        )

    def tao_giao_dien(self):
        # ----- Header -----
        header = tk.Frame(self.root, bg=self.PANEL)
        header.pack(fill=tk.X)

        top_h = tk.Frame(header, bg=self.PANEL)
        top_h.pack(fill=tk.X, padx=16, pady=(10, 0))

        tk.Label(
            top_h, text="Xử lý ảnh",
            font=("Segoe UI", 16, "bold"),
            fg=self.TEXT, bg=self.PANEL,
        ).pack(side=tk.LEFT)
        tk.Label(
            top_h, text="Chuyển đổi hệ màu · Lọc · Biến đổi cơ bản",
            font=("Segoe UI", 9),
            fg=self.MUTED, bg=self.PANEL,
        ).pack(side=tk.LEFT, padx=(12, 0), pady=(6, 0))

        # ----- Thanh menu ngang -----
        menu_bar = tk.Frame(header, bg=self.PANEL)
        menu_bar.pack(fill=tk.X, padx=12, pady=(6, 10))

        self._menu_nut(menu_bar, "Mở ảnh", self.mo_anh, primary=True)
        self._menu_nut(menu_bar, "Lưu", self.luu_anh)
        self._menu_sep(menu_bar)

        self._menu_nut(menu_bar, "Hệ màu", self.toggle_mau, key="mau")
        self._menu_nut(menu_bar, "Lọc / Khử nhiễu", self.toggle_loc, key="loc")
        self._menu_nut(menu_bar, "Biến đổi", self.toggle_bien_doi, key="bien_doi")
        self._menu_nut(menu_bar, "Độ sáng / Tương phản", self.toggle_dieu_chinh, key="dieu_chinh")
        self._menu_nut(menu_bar, "Lấy màu", self.toggle_cham_diem, key="cham_diem")
        self._menu_sep(menu_bar)

        self._menu_nut(menu_bar, "Undo", self.undo)
        self._menu_nut(menu_bar, "Redo", self.redo)
        self._menu_nut(menu_bar, "Reset", self.reset_anh)

        tk.Frame(self.root, bg=self.BORDER, height=1).pack(fill=tk.X)

        # ----- Nội dung chính -----
        main = tk.Frame(self.root, bg=self.BG)
        main.pack(fill=tk.BOTH, expand=True)

        # Panel tùy chọn (ẩn mặc định)
        self.frame_lua_chon = tk.Frame(main, bg=self.PANEL, height=72)
        self.frame_lua_chon.pack(fill=tk.X, padx=16, pady=(14, 0))
        self.frame_lua_chon.pack_propagate(False)

        self.frame_dieu_chinh = tk.Frame(main, bg=self.PANEL, height=140)
        self.frame_dieu_chinh.pack(fill=tk.X, padx=16, pady=(14, 0))
        self.frame_dieu_chinh.pack_propagate(False)

        # Panel giá trị màu
        self.frame_gia_tri_mau = tk.Frame(main, bg=self.PANEL)
        self.frame_gia_tri_mau.pack(fill=tk.X, padx=16, pady=(14, 0))

        top_mau = tk.Frame(self.frame_gia_tri_mau, bg=self.PANEL)
        top_mau.pack(fill=tk.X, padx=14, pady=(12, 4))

        self.swatch = tk.Canvas(
            top_mau, width=36, height=36, bg=self.CANVAS_BG,
            highlightthickness=1, highlightbackground=self.BORDER,
        )
        self.swatch.pack(side=tk.LEFT, padx=(0, 12))

        self.label_gia_tri_mau = tk.Label(
            top_mau,
            text="Bật «Lấy màu» trên thanh menu rồi click vào ảnh để xem RGB / HSV / CMYK / YCbCr",
            font=("Consolas", 10), fg=self.TEXT, bg=self.PANEL,
            justify=tk.LEFT, anchor="w",
        )
        self.label_gia_tri_mau.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Vùng xem ảnh
        canvas_wrap = tk.Frame(main, bg=self.BG)
        canvas_wrap.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

        canvas_card = tk.Frame(
            canvas_wrap, bg=self.PANEL,
            highlightthickness=1, highlightbackground=self.BORDER,
        )
        canvas_card.pack(fill=tk.BOTH, expand=True)

        title_bar = tk.Frame(canvas_card, bg=self.PANEL)
        title_bar.pack(fill=tk.X, padx=14, pady=(10, 0))
        tk.Label(
            title_bar, text="Vùng hiển thị ảnh",
            font=("Segoe UI", 9, "bold"),
            fg=self.MUTED, bg=self.PANEL,
        ).pack(side=tk.LEFT)
        self.badge_he_mau = tk.Label(
            title_bar, text="RGB",
            font=("Segoe UI", 8, "bold"),
            fg=self.ACCENT, bg=self.ACCENT_SOFT,
            padx=8, pady=2,
        )
        self.badge_he_mau.pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(
            canvas_card, bg=self.CANVAS_BG, highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._ve_placeholder()

        # Status bar
        tk.Frame(self.root, bg=self.BORDER, height=1).pack(fill=tk.X)
        status_bar = tk.Frame(self.root, bg=self.PANEL, height=30)
        status_bar.pack(fill=tk.X)
        status_bar.pack_propagate(False)

        self.status_label = tk.Label(
            status_bar, text="Sẵn sàng — mở ảnh để bắt đầu",
            font=("Segoe UI", 9), fg=self.MUTED, bg=self.PANEL,
        )
        self.status_label.pack(side=tk.LEFT, padx=16)

        self.info_label = tk.Label(
            status_bar, text="",
            font=("Segoe UI", 9), fg=self.TEXT, bg=self.PANEL,
        )
        self.info_label.pack(side=tk.RIGHT, padx=16)

        self.canvas.bind("<Configure>", lambda e: self._on_canvas_resize())

        self.frame_lua_chon.pack_forget()
        self.frame_dieu_chinh.pack_forget()
        self.frame_gia_tri_mau.pack_forget()

        self.tao_slider_dieu_chinh()

    def _ve_placeholder(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 400)
        h = max(self.canvas.winfo_height(), 300)
        self.canvas.create_text(
            w // 2, h // 2 - 12,
            text="Chưa có ảnh",
            font=("Segoe UI", 18, "bold"), fill=self.MUTED,
            tags="placeholder",
        )
        self.canvas.create_text(
            w // 2, h // 2 + 18,
            text="Nhấn «Mở ảnh» trên thanh menu",
            font=("Segoe UI", 11), fill="#94A3B8",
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
            if on:
                btn.config(bg=self.ACCENT_SOFT, fg=self.ACCENT, highlightbackground=self.ACCENT)
            else:
                btn.config(bg=self.PANEL, fg=self.TEXT, highlightbackground=self.BORDER)

    def _tao_chip(self, parent, text, command, active=False):
        bg = self.ACCENT if active else self.BG
        fg = "#FFFFFF" if active else self.TEXT
        btn = tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", 10, "bold" if active else "normal"),
            bg=bg, fg=fg,
            activebackground=self.ACCENT_HOVER, activeforeground="#FFFFFF",
            relief=tk.FLAT, bd=0, padx=16, pady=8, cursor="hand2",
            highlightthickness=1,
            highlightbackground=self.ACCENT if active else self.BORDER,
        )
        btn.pack(side=tk.LEFT, padx=4, pady=8)
        return btn

    def tao_slider_dieu_chinh(self):
        for widget in self.frame_dieu_chinh.winfo_children():
            widget.destroy()

        inner = tk.Frame(self.frame_dieu_chinh, bg=self.PANEL)
        inner.pack(fill=tk.BOTH, expand=True, padx=14, pady=8)

        self.sliders = {}
        self.slider_labels = {}

        for ten, min_val, max_val, default in [
            ("Độ sáng", -100, 100, 0),
            ("Tương phản", -100, 100, 0),
        ]:
            row = tk.Frame(inner, bg=self.PANEL)
            row.pack(fill=tk.X, pady=4)

            tk.Label(
                row, text=ten, font=("Segoe UI", 10),
                fg=self.TEXT, bg=self.PANEL, width=12, anchor="w",
            ).pack(side=tk.LEFT)

            val_label = tk.Label(
                row, text=str(default), font=("Segoe UI", 10, "bold"),
                fg=self.ACCENT, bg=self.PANEL, width=4,
            )
            val_label.pack(side=tk.RIGHT)
            self.slider_labels[ten] = val_label

            slider = tk.Scale(
                row, from_=min_val, to=max_val, orient=tk.HORIZONTAL,
                bg=self.PANEL, fg=self.TEXT, highlightthickness=0,
                troughcolor=self.CANVAS_BG, length=420, showvalue=0,
                sliderrelief=tk.FLAT, bd=0,
                command=lambda v, t=ten: self.cap_nhat_gia_tri(t, v),
            )
            slider.set(default)
            slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
            self.sliders[ten] = slider

        btn_row = tk.Frame(inner, bg=self.PANEL)
        btn_row.pack(fill=tk.X, pady=(6, 0))
        self._nut(btn_row, "Áp dụng", self.ap_dung_dieu_chinh, primary=True).pack(side=tk.LEFT)
        self._nut(btn_row, "Đặt lại", self.reset_slider).pack(side=tk.LEFT, padx=8)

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
            # khung nhẹ quanh ảnh
            self.canvas.create_rectangle(
                x - 1, y - 1, x + disp_w + 1, y + disp_h + 1,
                outline=self.BORDER, width=1,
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
            self.info_label.config(text=f"{w}×{h} px  ·  {c} kênh  ·  {self.he_mau_hien_tai}")
            self.badge_he_mau.config(text=self.he_mau_hien_tai)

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
            self.status_label.config(text="Undo")

    def redo(self):
        if self.lich_su_redo:
            item = self.lich_su_redo.pop()
            self.lich_su.append(item)
            anh, he = item
            self.anh_hien_tai = anh.copy()
            self.he_mau_hien_tai = he
            self.cap_nhat_anh_hien_thi()
            self.hien_thi_anh()
            self.status_label.config(text="Redo")

    # ======================== I/O ========================

    def mo_anh(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.bmp *.png *.jpg *.jpeg *.tiff")]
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
        was_cham = self.hien_thi_cham_diem
        self._tat_tat_ca_panel()
        self.hien_thi_mau = on
        if was_cham:
            self.bat_cham_diem(force_on=False)
        self.cap_nhat_hien_thi()

    def toggle_loc(self):
        on = not self.hien_thi_loc
        was_cham = self.hien_thi_cham_diem
        self._tat_tat_ca_panel()
        self.hien_thi_loc = on
        if was_cham:
            self.bat_cham_diem(force_on=False)
        self.cap_nhat_hien_thi()

    def toggle_bien_doi(self):
        on = not self.hien_thi_bien_doi
        was_cham = self.hien_thi_cham_diem
        self._tat_tat_ca_panel()
        self.hien_thi_bien_doi = on
        if was_cham:
            self.bat_cham_diem(force_on=False)
        self.cap_nhat_hien_thi()

    def toggle_dieu_chinh(self):
        on = not self.hien_thi_dieu_chinh
        was_cham = self.hien_thi_cham_diem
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
            self.frame_lua_chon.pack(fill=tk.X, padx=16, pady=(14, 0))
            self.hien_thi_lua_chon_mau()
        elif self.hien_thi_loc:
            self.frame_lua_chon.pack(fill=tk.X, padx=16, pady=(14, 0))
            self.hien_thi_lua_chon_loc()
        elif self.hien_thi_bien_doi:
            self.frame_lua_chon.pack(fill=tk.X, padx=16, pady=(14, 0))
            self.hien_thi_lua_chon_bien_doi()
        elif self.hien_thi_dieu_chinh:
            self.frame_dieu_chinh.pack(fill=tk.X, padx=16, pady=(14, 0))
            self.frame_dieu_chinh.config(height=150)
        elif self.hien_thi_cham_diem:
            self.frame_gia_tri_mau.pack(fill=tk.X, padx=16, pady=(14, 0))
            self.frame_lua_chon.pack(fill=tk.X, padx=16, pady=(10, 0))
            self.hien_thi_lua_chon_cham_diem()

        self._set_menu_active()

    def _fill_option_row(self, items, on_click, active_value=None):
        for widget in self.frame_lua_chon.winfo_children():
            widget.destroy()
        frame = tk.Frame(self.frame_lua_chon, bg=self.PANEL)
        frame.pack(fill=tk.BOTH, expand=True, padx=10)
        for text, value in items:
            self._tao_chip(
                frame, text,
                lambda v=value: on_click(v),
                active=(value == active_value),
            )

    # ======================== HỆ MÀU ========================

    def hien_thi_lua_chon_mau(self):
        self._fill_option_row(
            [("RGB", "RGB"), ("HSV", "HSV"), ("CMYK", "CMYK"), ("YCbCr", "YCbCr")],
            self.chon_mau,
            active_value=self.he_mau_hien_tai,
        )

    def chon_mau(self, target):
        if self.anh_hien_tai is None:
            return
        if target == self.he_mau_hien_tai:
            self.status_label.config(text=f"Đang ở hệ màu {target}")
            return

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
            self.hien_thi_lua_chon_mau()
            self.status_label.config(text=f"Đã chuyển sang {target}")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))

    # ======================== LỌC ========================

    def hien_thi_lua_chon_loc(self):
        self._fill_option_row(
            [
                ("Trung bình", "Trung bình"),
                ("Trung vị (khử nhiễu)", "Trung vị"),
                ("Cực đại", "Cực đại"),
                ("Cực tiểu", "Cực tiểu"),
            ],
            self.chon_loc,
        )

    def chon_loc(self, value):
        if self.anh_hien_tai is None:
            return
        if self.he_mau_hien_tai != "RGB":
            messagebox.showinfo("Thông báo", "Hãy chuyển về RGB trước khi lọc.")
            return
        self.luu_trang_thai()
        self.status_label.config(text=f"Đang lọc {value}...")
        self.root.update_idletasks()
        self.anh_hien_tai = self.loc_khong_gian(self.anh_hien_tai, value, 3)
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

    # ======================== BIẾN ĐỔI ========================

    def hien_thi_lua_chon_bien_doi(self):
        self._fill_option_row(
            [("Âm bản", "Âm bản"), ("Log", "Log"), ("Gamma", "Gamma")],
            self.chon_bien_doi,
        )

    def chon_bien_doi(self, value):
        if self.anh_hien_tai is None:
            return
        if self.he_mau_hien_tai != "RGB":
            messagebox.showinfo("Thông báo", "Hãy chuyển về RGB trước khi biến đổi.")
            return

        self.luu_trang_thai()
        img = self.anh_hien_tai.astype(np.float32)

        if value == "Âm bản":
            result = 255.0 - img
        elif value == "Log":
            max_val = float(np.max(img)) or 1.0
            c = 255.0 / math.log(1.0 + max_val)
            result = c * np.log1p(img)
        elif value == "Gamma":
            gamma = 1.5
            max_val = float(np.max(img)) or 1.0
            c = 255.0 / (max_val ** gamma)
            result = c * np.power(img, gamma)
        else:
            return

        self.anh_hien_tai = np.clip(result, 0, 255).astype(np.uint8)
        self.cap_nhat_anh_hien_thi()
        self.hien_thi_anh()
        self.status_label.config(text=f"Đã áp dụng {value}")

    # ======================== LẤY MÀU ========================

    def hien_thi_lua_chon_cham_diem(self):
        for widget in self.frame_lua_chon.winfo_children():
            widget.destroy()
        frame = tk.Frame(self.frame_lua_chon, bg=self.PANEL)
        frame.pack(fill=tk.BOTH, expand=True, padx=14)

        trang_thai = "Đang bật — click vào ảnh" if self.mode_cham_diem else "Đang tắt"
        tk.Label(
            frame,
            text=f"Lấy màu: {trang_thai}  ·  Hiển thị RGB, HSV, CMYK, YCbCr (thuật toán viết tay)",
            font=("Segoe UI", 10), fg=self.TEXT, bg=self.PANEL,
        ).pack(side=tk.LEFT, pady=16)

        self._nut(
            frame,
            "Tắt" if self.mode_cham_diem else "Bật",
            lambda: self.bat_cham_diem(),
            primary=self.mode_cham_diem,
        ).pack(side=tk.RIGHT, pady=14)

    def bat_cham_diem(self, force_on=None):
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
            self.status_label.config(text="Click vào ảnh để lấy giá trị màu")
        else:
            self.canvas.unbind("<Button-1>")
            self.canvas.config(cursor="")
            self.canvas.delete("marker")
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
        text = (
            f"Tọa độ ({px}, {py})  ·  HEX {hex_color}\n"
            f"RGB    R={r:3d}   G={g:3d}   B={b:3d}\n"
            f"HSV    H={h:6.1f}°  S={s:5.1f}%  V={v:5.1f}%\n"
            f"CMYK   C={c:5.1f}%  M={m:5.1f}%  Y={y_c:5.1f}%  K={k:5.1f}%\n"
            f"YCbCr  Y={Y:6.1f}   Cb={Cb:6.1f}   Cr={Cr:6.1f}"
        )
        self.label_gia_tri_mau.config(text=text)
        self.swatch.delete("all")
        self.swatch.configure(bg=hex_color)

        self.canvas.delete("marker")
        self.canvas.create_oval(
            x - 7, y - 7, x + 7, y + 7,
            outline=self.DANGER, width=2, tags="marker",
        )
        self.canvas.create_oval(
            x - 2, y - 2, x + 2, y + 2,
            fill=self.DANGER, outline="", tags="marker",
        )
        self.canvas.create_text(
            x + 14, y - 12,
            text=f"RGB({r},{g},{b})",
            fill=self.TEXT, font=("Segoe UI", 10, "bold"),
            tags="marker", anchor="w",
        )
        self.status_label.config(
            text=f"({px},{py})  RGB({r},{g},{b})  ·  HSV({h:.0f}°, {s:.0f}%, {v:.0f}%)"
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
