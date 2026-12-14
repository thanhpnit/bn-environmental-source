# BN Environmental Solutions — website xử lý nước thải

Website giới thiệu **BN Environmental Solutions**, doanh nghiệp chuyên sâu xử lý nước thải: nước thải công nghiệp, sinh hoạt, y tế, tư vấn – thiết kế – cải tạo và vận hành – quan trắc.

- **Link gửi khách:** https://thanhpnit.github.io/bn-environmental-web/
- **Mã nguồn (công khai):** https://github.com/thanhpnit/bn-environmental-source
- **Repo public của bản production:** https://github.com/thanhpnit/bn-environmental-web

Trang tĩnh, không phụ thuộc framework hay CDN. Font, ảnh, bản đồ đều nằm trong `assets/`. Quy trình build và xuất bản nằm trong [DEPLOY.md](DEPLOY.md); nguồn ảnh/bản quyền nằm trong [CREDITS.md](CREDITS.md) và trang `nguon-anh.html`.

## Xem website

- Mở trực tiếp `index.html` bằng trình duyệt (chạy được qua `file://`), hoặc
- Chạy server tĩnh: `python3 -m http.server 8080` rồi vào `http://localhost:8080`.

Không cần build để xem. Các file HTML ở thư mục gốc là bản đã build sẵn.

## Các trang

| File | Nội dung |
| --- | --- |
| `index.html` | Trang chủ: hero, giới thiệu, 5 nhóm giải pháp xử lý nước thải, dự án tiêu biểu, tác động, bản đồ 19 tỉnh thành tương tác, tin tức, công nghệ & tiêu chuẩn, CTA |
| `gioi-thieu.html` | Câu chuyện, tầm nhìn – sứ mệnh, 4 tiêu chí chọn công nghệ, quy trình triển khai, cột mốc |
| `du-an.html` | 12 dự án xử lý nước thải, lọc theo lĩnh vực qua URL (`?cat=`), chi tiết trong hộp thoại (`?du-an=slug`) |
| `tac-dong.html` | Bốn thước đo tác động: vốn đầu tư, người được phục vụ, việc làm, môi trường + cách đo lường |
| `tin-tuc.html` | 12 bài viết (QCVN 40:2025/BTNMT, công nghệ, dự án), lọc theo loại (`?cat=`), đọc trong hộp thoại (`?bai=slug`) |
| `tuyen-dung.html` | 4 vị trí tuyển dụng (vận hành, thiết kế công nghệ, QA/QC quan trắc, cơ điện – bảo trì), quy trình tuyển dụng |
| `doi-tac.html` | Ba nhóm đối tác, nền tảng công nghệ (AAO/MBBR, UASB, MBR, quan trắc tự động), bốn hình thức hợp tác |
| `lien-he.html` | Thông tin liên hệ, bản đồ tĩnh có ghim vị trí, biểu mẫu kiểm tra dữ liệu |
| `nguon-anh.html` | Nguồn ảnh Wikimedia Commons, Unsplash, bản đồ, font và bản quyền |

## Thông tin liên hệ đang dùng

- Email: **moitruongbaongoc.ltd@gmail.com**
- Điện thoại: 024 6294 3999
- Địa chỉ: Số 8 – NO6A, Khu đô thị mới Dịch Vọng, Phường Dịch Vọng, Quận Cầu Giấy, TP Hà Nội
- Giờ làm việc: Thứ Hai – Thứ Sáu, 08:00 – 17:30

Email được khai báo tập trung tại `CONTACT` trong `tools/build.py` (header, JSON-LD) và trong `assets/js/main.js` (biểu mẫu mailto); nhớ sửa đồng bộ khi đổi.

## Cấu trúc thư mục

```
.
├── index.html … nguon-anh.html   # HTML đã build (không sửa tay — sửa trong src/)
├── dist/                         # bản production minify (nguồn của GitHub Pages)
├── assets/
│   ├── css/fonts.css             # @font-face tự host (woff2 latin + vietnamese)
│   ├── css/style.css             # toàn bộ giao diện, biến màu ở :root
│   ├── js/data.js                # dữ liệu dự án/tin tức sinh từ tools/content.py
│   ├── js/main.js                # menu, reveal, đếm số, filter, modal, bản đồ, biểu mẫu
│   ├── fonts/                    # woff2 (Be Vietnam Pro, Playfair Display)
│   └── img/
│       ├── logo-bn*.png, favicon*, og-cover.jpg
│       ├── vietnam-map.svg       # bản đồ hành chính dùng nội tuyến ở trang chủ
│       └── photos/               # ảnh webp + map-hanoi.webp/json (chỉ ảnh đang dùng)
├── src/
│   ├── base.html                 # khung HTML chung
│   ├── partials/                 # icon sprite, footer
│   └── pages/                    # nội dung từng trang (có token {{…}})
├── tools/
│   ├── content.py                # nguồn dữ liệu dự án + tin tức
│   ├── build.py                  # ghép trang → HTML gốc + data.js + trang nguồn ảnh
│   ├── build_dist.py             # tạo dist/ minify (HTML/CSS/JS) bằng esbuild
│   ├── publish_public.py         # build + đẩy dist/ sang repo public (GitHub Pages)
│   ├── process_logo.py           # logo trong suốt/favicon từ ảnh gốc
│   ├── fetch_fonts.py            # tải font Google Fonts
│   ├── fetch_photos.py           # tải ảnh Unsplash đang dùng → webp
│   ├── fetch_photos_water.py     # tải ảnh Wikimedia Commons (có credits) về tools/source/water
│   ├── process_photos_water.py   # cắt khung + chỉnh tông ảnh nước thải → webp
│   ├── fetch_map.py              # dựng ảnh bản đồ liên hệ từ tile OSM
│   ├── make_og.py                # ảnh chia sẻ 1200×630
│   ├── source/logo-original.png  # logo gốc khách hàng gửi
│   └── source/water/credits_water.json
├── CREDITS.md, DEPLOY.md, README.md
├── package.json / package-lock.json  # esbuild cho build_dist
└── .venv/                        # môi trường Python của các script tải ảnh/font
```

## Sửa nội dung & build lại

Nội dung dự án và tin tức nằm trong `tools/content.py` (một nguồn duy nhất: vừa sinh thẻ HTML vừa sinh `assets/js/data.js` cho hộp thoại chi tiết). Chữ tĩnh của từng trang nằm trong `src/pages/*.html`; header/footer trong `src/base.html` và `src/partials/`.

```bash
.venv/bin/python tools/build.py          # build HTML gốc + data.js
python3 tools/build_dist.py              # tạo dist/ minify (cần npm install một lần cho esbuild)
python3 tools/publish_public.py          # build + đẩy dist/ lên GitHub Pages (repo public)
```

Các script tài nguyên (cần `.venv` có Pillow + numpy):

```bash
.venv/bin/python tools/process_logo.py        # logo/favicon từ tools/source/logo-original.png
.venv/bin/python tools/fetch_fonts.py
.venv/bin/python tools/fetch_photos.py        # ảnh Unsplash đang dùng
.venv/bin/python tools/fetch_photos_water.py  # tải ảnh Wikimedia Commons (cần mạng)
.venv/bin/python tools/process_photos_water.py # tạo ảnh webp nước thải
.venv/bin/python tools/fetch_map.py           # bản đồ liên hệ + tọa độ ghim
.venv/bin/python tools/make_og.py             # og-cover.jpg
```

Màu sắc, font, khoảng cách sửa ở đầu `assets/css/style.css` (`:root`). Chủ yếu cập nhật `--forest`, `--copper*`, `--ivory`, `--ink`.

## Tương tác đã kiểm tra

- Header co gọn khi cuộn; menu mobile dạng ngăn kéo, submenu đóng/mở, đóng bằng Escape/click ngoài.
- Bộ lọc dự án/tin tức đồng bộ `?cat=`, cập nhật số lượng hiển thị, trạng thái rỗng.
- Hộp thoại chi tiết dự án/bài viết dùng `<dialog>`: mở bằng thẻ, deep link `?du-an=` / `?bai=`, đóng bằng nút/Escape/click nền.
- Bản đồ Việt Nam trang chủ: hover/click tên tỉnh làm sáng tỉnh trên bản đồ (và chiều ngược lại), lọc Miền Bắc/Trung/Nam.
- Biểu mẫu liên hệ: kiểm tra bắt buộc, email, số điện thoại, hiển thị lỗi tại từng trường; khi hợp lệ thì soạn sẵn email (mailto) tới `moitruongbaongoc.ltd@gmail.com` và hiện hướng dẫn dự phòng. Có prefill khi mở từ nút "Ứng tuyển" (`?vi-tri=`).
- Accordion vị trí tuyển dụng dùng `<details>` (hoạt động cả khi tắt JS).
- Tôn trọng `prefers-reduced-motion`; có skip-link, focus-visible, alt text; chạy tốt qua `file://`.

## Dữ liệu & giả định cần thay trước khi lên production chính thức

- **Liên hệ**: điện thoại, địa chỉ, giờ làm việc và link Facebook kế thừa từ trang tham chiếu ban đầu; email `moitruongbaongoc.ltd@gmail.com` do khách hàng cung cấp. Tên pháp lý "Công ty Cổ phần BN Environmental Solutions" là giả định — thay bằng thông tin thật nếu cần.
- **Số liệu**: 45+ công trình, 19 tỉnh thành, 120.000+ m³/ngày đêm, 1.200+ tỷ đồng, 5+ triệu người, 1.800+ việc làm, 20+ tấn COD & amoni/ngày, mốc 2012 và mô tả/công suất dự án là nội dung minh hoạ, cần đối chiếu số liệu đã duyệt trước khi công bố chính thức.
- **Quy chuẩn**: nội dung tham chiếu QCVN 40:2025/BTNMT (ban hành kèm Thông tư 06/2025/TT-BTNMT, hiệu lực 01/09/2025, thay thế QCVN 40:2011 và 10 quy chuẩn chuyên ngành, thời gian chuyển tiếp đến hết 31/12/2031), QCVN 14:2025/BTNMT (nước thải sinh hoạt) và QCVN 62:2025/BTNMT (nước thải chăn nuôi). Cần đối chiếu văn bản pháp luật hiện hành trước khi dùng cho hồ sơ chính thức.
- **Biểu mẫu** chưa có backend: gửi bằng ứng dụng email của người dùng (mailto). Cần lưu dữ liệu thì nối API/endpoint trong `assets/js/main.js` (hàm submit của `contactForm`).
- **Ảnh**: ảnh Wikimedia Commons (có ghi nguồn/giấy phép tại trang `nguon-anh.html`) và ảnh Unsplash là ảnh minh hoạ, không phải công trình thật của BN.

## Ghi chú kỹ thuật

- Menu mobile dùng `position: fixed` nên `.header-bar` phải tắt `backdrop-filter` ở breakpoint ≤1120px (nếu không, header thành containing block và menu bị nhốt trong thanh 68px).
- `index.html` nặng ~250 KB do bản đồ SVG 65 tỉnh được nhúng nội tuyến; không có request mạng cho bản đồ.
- Bản production (`dist/`) được minify HTML/CSS/JS bằng esbuild, không sourcemap, không comment; ảnh/font/bản đồ được copy từ `assets/` sau khi đã kiểm tra tham chiếu.
- Repo public `bn-environmental-web` chỉ chứa nội dung `dist/`; mã nguồn đầy đủ nằm ở repo `bn-environmental-source`.
