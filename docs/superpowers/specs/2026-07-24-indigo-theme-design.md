# Design: Dark tím-indigo theme (PixLab)

**Ngày:** 2026-07-24  
**Phạm vi:** Chỉ chỉnh màu sắc — giữ nguyên layout/widget/hành vi.  
**File:** `ungdungxulyanh.py`

## Mục tiêu

Đổi palette dark trung tính + accent xanh Photoshop sang dark tím-indigo, rõ ràng và dễ nhìn hơn, không đổi cấu trúc giao diện.

## Cách làm

Chỉ cập nhật hằng số màu class `XuLyAnh` và các hex cứng liên quan (separator, tab, placeholder, toolbar active, trough slider, swatch border). Không tách theme object, không thêm file mới ngoài spec này.

## Palette

| Token | Giá trị | Ghi chú |
|-------|---------|---------|
| BG | `#1C1A24` | Nền app |
| PANEL | `#252230` | Menu, options, status |
| PANEL_2 | `#2E2A3A` | Tab strip, chip idle |
| TITLEBAR | `#16141E` | Thanh trên |
| TOOLBAR | `#2A2636` | Thanh công cụ |
| BORDER | `#100E16` | Đường kẻ tối |
| BORDER_SOFT | `#4A4458` | Viền chip |
| TEXT | `#EDE8F5` | Chữ chính |
| MUTED | `#9B94A8` | Chữ phụ |
| ACCENT | `#8B7CF6` | Nút chính, chip active, giá trị slider |
| ACCENT_DIM | `#6B5CE0` | Hover / pressed |
| CANVAS_BG | `#12101A` | Vùng canvas |
| HOVER | `#3A3548` | Hover nút xám |
| ACTIVE | `#8B7CF6` | Đồng bộ accent |
| DANGER | `#E34850` | Giữ nguyên |
| SUCCESS | `#2D9B63` | Giữ nguyên |

### Hex cứng cập nhật theo

- Toolbar `active_bg`: `#3D3560`
- Separator dark / light: `#1C1A24` / `#5A5470`
- Doc label: `#C8C0D8`
- Tab active bg: `#4A4458`
- Placeholder checkerboard: `#1C1A24` / `#18161F`
- Placeholder text: `#8A8498` / `#6A6478`
- Slider trough: `#12101A`
- Swatch border: `#0A0810`
- Danger button bg/hover: `#3A2228` / `#4A2A30` (giữ cảm giác đỏ, hòa nền mới)

### Không đổi

- Layout, packing, kích thước widget
- Marker lấy màu (trắng/đen — cần tương phản trên ảnh)
- Logic xử lý ảnh

## Kiểm tra

Chạy app, mở ảnh, bật lần lượt Hệ màu / Lọc / Biến đổi / Độ sáng / Lấy màu — xác nhận accent tím, panel đồng bộ, không lệch layout.
