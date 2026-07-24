# Indigo Theme Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Đổi palette PixLab sang dark tím-indigo theo spec, giữ nguyên layout và hành vi.

**Architecture:** Chỉ sửa hằng số màu và hex cứng trong `ungdungxulyanh.py`. Không tách theme module, không đổi widget tree.

**Tech Stack:** Python 3, tkinter, PIL (không thêm dependency).

## Global Constraints

- Chỉ chỉnh màu — không đổi layout/packing/kích thước widget.
- File duy nhất cần sửa code: `ungdungxulyanh.py`.
- Palette đích lấy nguyên từ `docs/superpowers/specs/2026-07-24-indigo-theme-design.md`.
- Giữ `DANGER` `#E34850`, `SUCCESS` `#2D9B63`.
- Không đổi marker lấy màu trắng/đen trên canvas.
- Không commit trừ khi user yêu cầu rõ.

---

### File map

| File | Vai trò |
|------|---------|
| `ungdungxulyanh.py` | Class `XuLyAnh` — palette + hex cứng UI |
| `docs/superpowers/specs/2026-07-24-indigo-theme-design.md` | Spec nguồn (chỉ đọc) |

---

### Task 1: Cập nhật hằng số palette class

**Files:**
- Modify: `ungdungxulyanh.py` (dòng ~9–25, block hằng số màu)
- Test: verify bằng Python one-liner (không cần file test riêng)

**Interfaces:**
- Consumes: không
- Produces: các attribute class `BG`, `PANEL`, `PANEL_2`, `TITLEBAR`, `TOOLBAR`, `BORDER`, `BORDER_SOFT`, `TEXT`, `MUTED`, `ACCENT`, `ACCENT_DIM`, `CANVAS_BG`, `DANGER`, `SUCCESS`, `HOVER`, `ACTIVE` với giá trị mới

- [ ] **Step 1: Viết script kiểm tra giá trị hiện tại (baseline fail sau khi đổi kỳ vọng)**

Tạo tạm trong shell (không commit file test):

```bash
python3 - <<'PY'
from ungdungxulyanh import XuLyAnh
expected = {
    "BG": "#1C1A24", "PANEL": "#252230", "PANEL_2": "#2E2A3A",
    "TITLEBAR": "#16141E", "TOOLBAR": "#2A2636", "BORDER": "#100E16",
    "BORDER_SOFT": "#4A4458", "TEXT": "#EDE8F5", "MUTED": "#9B94A8",
    "ACCENT": "#8B7CF6", "ACCENT_DIM": "#6B5CE0", "CANVAS_BG": "#12101A",
    "HOVER": "#3A3548", "ACTIVE": "#8B7CF6",
    "DANGER": "#E34850", "SUCCESS": "#2D9B63",
}
bad = [k for k, v in expected.items() if getattr(XuLyAnh, k) != v]
print("MISMATCH:", bad if bad else "none")
assert not bad, bad
print("PASS palette")
PY
```

Expected trước khi sửa: `AssertionError` / `MISMATCH` có nhiều key (palette cũ).

- [ ] **Step 2: Thay block palette**

Trong `ungdungxulyanh.py`, thay:

```python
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
```

bằng:

```python
    # Dark tím-indigo — giữ layout Photoshop, palette mới
    BG = "#1C1A24"
    PANEL = "#252230"
    PANEL_2 = "#2E2A3A"
    TITLEBAR = "#16141E"
    TOOLBAR = "#2A2636"
    BORDER = "#100E16"
    BORDER_SOFT = "#4A4458"
    TEXT = "#EDE8F5"
    MUTED = "#9B94A8"
    ACCENT = "#8B7CF6"
    ACCENT_DIM = "#6B5CE0"
    CANVAS_BG = "#12101A"
    DANGER = "#E34850"
    SUCCESS = "#2D9B63"
    HOVER = "#3A3548"
    ACTIVE = "#8B7CF6"
```

- [ ] **Step 3: Chạy lại script Step 1**

Expected: `PASS palette`

- [ ] **Step 4: Commit (chỉ nếu user yêu cầu)**

```bash
git add ungdungxulyanh.py
git commit -m "$(cat <<'EOF'
feat: đổi palette UI sang dark tím-indigo

EOF
)"
```

---

### Task 2: Đồng bộ hex cứng còn lại

**Files:**
- Modify: `ungdungxulyanh.py` tại các vị trí hex cứng liệt kê dưới

**Interfaces:**
- Consumes: palette Task 1
- Produces: UI hex cứng khớp spec (toolbar active, separator, tab, placeholder, trough, swatch, danger btn)

- [ ] **Step 1: Cập nhật danger button colors trong `_nut`**

Thay `"danger": ("#4A2A2A", self.DANGER, "#5A3030")` bằng:

```python
            "danger": ("#3A2228", self.DANGER, "#4A2A30"),
```

- [ ] **Step 2: Cập nhật toolbar active trong `_tb_btn`**

Thay `"active_bg": "#1A4A6E"` bằng:

```python
            "active_bg": "#3D3560", "active_fg": "#FFFFFF",
```

(giữ `"active_fg": "#FFFFFF"` nếu đã có trên cùng dòng — chỉ đổi `active_bg`).

- [ ] **Step 3: Cập nhật `_sep`**

Thay:

```python
        color = "#2A2A2A" if dark else "#505050"
```

bằng:

```python
        color = "#1C1A24" if dark else "#5A5470"
```

- [ ] **Step 4: Cập nhật doc_label foreground**

Thay `fg="#C8C8C8"` bằng `fg="#C8C0D8"`.

- [ ] **Step 5: Cập nhật swatch / tab / placeholder / slider trough**

Áp dụng từng thay thế:

| Cũ | Mới | Ngữ cảnh |
|----|-----|----------|
| `bg="#111111"` (swatch_border) | `bg="#0A0810"` | swatch border |
| `bg="#4A4A4A"` (tab_label) | `bg="#4A4458"` | tab active |
| checkerboard `"#2A2A2A"` / `"#252525"` | `"#1C1A24"` / `"#18161F"` | `_ve_placeholder` |
| fill `"#888888"` / `"#666666"` | `"#8A8498"` / `"#6A6478"` | placeholder text |
| `troughcolor="#1A1A1A"` | `troughcolor="#12101A"` | slider |

Giữ nguyên: `swatch` default `bg="#555555"`, marker trắng/đen, outline marker.

- [ ] **Step 6: Verify hex cứng bằng grep**

```bash
rg -n '0D99FF|0A6EBA|1A4A6E|#2A2A2A|#323232|#3E3E3E|#1E1E1E|#4A2A2A|#5A3030' ungdungxulyanh.py
```

Expected: không còn match palette xanh cũ / xám cũ ở trên (trừ nếu nằm trong comment lịch sử — không nên còn).

- [ ] **Step 7: Smoke UI**

```bash
python3 ungdungxulyanh.py
```

Expected: cửa sổ mở, nền tím-xám tối, accent `#8B7CF6`, layout như trước. Bật Hệ màu / Lọc / Độ sáng / Lấy màu — nút active `#3D3560`, chip/slider accent tím.

- [ ] **Step 8: Commit (chỉ nếu user yêu cầu)**

```bash
git add ungdungxulyanh.py
git commit -m "$(cat <<'EOF'
fix: đồng bộ hex cứng UI với palette tím-indigo

EOF
)"
```

---

## Self-review (plan vs spec)

| Spec requirement | Task |
|------------------|------|
| Palette tokens bảng chính | Task 1 |
| Hex cứng toolbar/sep/tab/placeholder/trough/swatch/danger | Task 2 |
| Không đổi layout | Global + không đụng pack/geometry |
| Giữ DANGER/SUCCESS | Task 1 |
| Không đổi marker | Task 2 Step 5 ghi rõ giữ nguyên |
| Kiểm tra mở app + tool | Task 2 Step 7 |
