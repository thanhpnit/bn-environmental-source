# BN Environmental Solutions — website

**Link gửi khách:** https://thanhpnit.github.io/bn-environmental-web/

Quy trình xuất bản (repo private cho mã nguồn, repo public chỉ chứa bản build minify) nằm trong [DEPLOY.md](DEPLOY.md).

Bản dựng lại theo cấu trúc nội dung của `ecotech.vn` với nhận diện **BN Environmental Solutions** (logo do khách hàng cung cấp) và giao diện được thiết kế lại hoàn toàn: tông xanh rừng – đồng – ngà, font Playfair Display + Be Vietnam Pro, bố cục editorial, ảnh nền tông trầm.

Trang tĩnh, không phụ thuộc framework hay CDN. Mọi font, ảnh, bản đồ đều nằm trong thư mục `assets/`.

## Xem website

- Mở trực tiếp `index.html` bằng trình duyệt (đã kiểm tra chạy được qua `file://`), hoặc
- Chạy server tĩnh: `python3 -m http.server 8080` rồi vào `http://localhost:8080`.

Không cần bước build để xem. File HTML ở thư mục gốc là bản đã build sẵn.

## Các trang

| File | Nội dung |
| --- | --- |
| `index.html` | Trang chủ: hero, giới thiệu, 5 lĩnh vực, dự án tiêu biểu, tác động, bản đồ 19 tỉnh thành tương tác, tin tức, đối tác, CTA |
| `gioi-thieu.html` | Câu chuyện, tầm nhìn – sứ mệnh, 4 tiêu chí chọn dự án, quy trình triển khai, cột mốc |
| `du-an.html` | 12 dự án, lọc theo lĩnh vực qua URL (`?cat=`), chi tiết dự án trong hộp thoại (`?du-an=slug`) |
| `tac-dong.html` | Bốn thước đo tác động: vốn đầu tư, tiếp cận, việc làm, môi trường + cách đo lường |
| `tin-tuc.html` | 12 bài viết, lọc Tin dự án / Tin tức chung (`?cat=`), đọc bài trong hộp thoại (`?bai=slug`) |
| `tuyen-dung.html` | 4 vị trí tuyển dụng dạng accordion, quy trình tuyển dụng |
| `doi-tac.html` | Ba nhóm đối tác, đối tác tiêu biểu, bốn hình thức hợp tác |
| `lien-he.html` | Thông tin liên hệ, bản đồ tĩnh có ghim vị trí, biểu mẫu có kiểm tra dữ liệu |

## Cấu trúc thư mục

```
.
├── index.html … lien-he.html     # HTML đã build (không sửa tay — sửa trong src/)
├── assets/
│   ├── css/fonts.css             # @font-face tự host (woff2 latin + vietnamese)
│   ├── css/style.css             # toàn bộ giao diện, biến màu ở khối :root
│   ├── js/data.js                # dữ liệu dự án/tin tức sinh từ tools/content.py
│   ├── js/main.js                # menu, reveal, đếm số, filter, modal, bản đồ, biểu mẫu
│   ├── fonts/                    # woff2 (Be Vietnam Pro, Playfair Display)
│   └── img/
│       ├── logo-bn*.png, favicon*, logo-mark.png
│       ├── vietnam-map.svg       # bản đồ hành chính dùng nội tuyến ở trang chủ
│       └── photos/               # ảnh webp đã tối ưu + map-hanoi.webp/json
├── src/
│   ├── base.html                 # khung HTML chung
│   ├── partials/                 # icon sprite, footer
│   └── pages/                    # nội dung từng trang (có token {{…}})
├── tools/
│   ├── content.py                # nguồn dữ liệu dự án + tin tức
│   ├── build.py                  # ghép trang → HTML gốc + data.js
│   ├── process_logo.py           # tạo logo trong suốt từ ảnh gốc
│   ├── fetch_fonts.py            # tải font từ Google Fonts
│   ├── fetch_photos.py           # tải & chuyển ảnh Unsplash sang webp
│   ├── fetch_map.py              # ghép tile OSM thành ảnh bản đồ liên hệ
│   └── source/logo-original.png  # logo gốc do khách hàng gửi
├── README.md
└── .venv/                        # môi trường Python của các script tải ảnh/font
```

## Sửa nội dung & build lại

Nội dung dự án và tin tức nằm trong `tools/content.py` (một nguồn duy nhất: vừa sinh thẻ HTML vừa sinh `assets/js/data.js` cho hộp thoại chi tiết). Chữ tĩnh của từng trang nằm trong `src/pages/*.html`; header/footer trong `src/base.html` và `src/partials/`.

```bash
.venv/bin/python tools/build.py
```

Lệnh trên chỉ dùng thư viện chuẩn Python 3.9+ và ghi đè các file HTML ở thư mục gốc cùng `assets/js/data.js`. Các thẻ lọc, số lượng dự án/tin tức, thẻ tỉnh trên bản đồ và menu đều được sinh tự động.

Các script tài nguyên (chạy lại khi cần, cần `.venv` có Pillow + numpy):

```bash
.venv/bin/python tools/process_logo.py   # dựng lại logo/favicon từ tools/source/logo-original.png
.venv/bin/python tools/fetch_fonts.py    # tải lại font
.venv/bin/python tools/fetch_photos.py   # tải lại ảnh theo danh sách ID Unsplash trong script
.venv/bin/python tools/fetch_map.py      # dựng lại bản đồ liên hệ + toạ độ ghim
```

Màu sắc, font, khoảng cách sửa ở đầu `assets/css/style.css` (`:root`). Nếu đổi gốc màu, chủ yếu cập nhật `--forest`, `--copper*`, `--ivory`, `--ink`.

## Tương tác đã kiểm tra

- Header co gọn khi cuộn; menu mobile dạng ngăn kéo, submenu đóng/mở, đóng bằng Escape/click ngoài.
- Bộ lọc dự án/tin tức đồng bộ tham số `?cat=`, cập nhật số lượng hiển thị, trạng thái rỗng.
- Hộp thoại chi tiết dự án/bài viết dùng `<dialog>`: mở bằng thẻ, deep link `?du-an=` / `?bai=`, đóng bằng nút/Escape/click nền.
- Bản đồ Việt Nam trang chủ: hover/click tên tỉnh làm sáng tỉnh trên bản đồ (và chiều ngược lại), lọc Miền Bắc/Trung/Nam.
- Biểu mẫu liên hệ: kiểm tra bắt buộc, email, số điện thoại, hiển thị lỗi tại từng trường; khi hợp lệ thì soạn sẵn email (mailto) tới `info@bnenvironmental.vn` và hiện hướng dẫn dự phòng. Có prefill khi mở từ nút "Ứng tuyển" (`?vi-tri=`).
- Accordion vị trí tuyển dụng dùng `<details>` (hoạt động cả khi tắt JS).
- Tôn trọng `prefers-reduced-motion`; có skip-link, focus-visible, alt text; chạy tốt qua `file://`.

## Dữ liệu & giả định cần thay trước khi lên production

- **Liên hệ**: địa chỉ, số điện thoại `024 6294 3999`, giờ làm việc và link Facebook lấy theo `ecotech.vn`. Email `info@bnenvironmental.vn` và tên pháp lý "Công ty Cổ phần BN Environmental Solutions" là giả định — thay bằng thông tin thật.
- **Số liệu**: 20+ dự án, 19 tỉnh thành, 1.000+ tỷ đồng, 4+ triệu người, 2.000+ việc làm, 120+ nghìn tấn/năm, mốc 2018 và các mô tả/công suất dự án là nội dung minh hoạ theo tinh thần trang tham chiếu, cần đối chiếu số liệu đã duyệt trước khi dùng chính thức.
- **Đối tác**: PowerChina Huadong, InfraCo Asia, ITGreen, BD-ANPHA lấy từ nội dung trang tham chiếu; xác nhận lại trước khi công bố.
- **Biểu mẫu** chưa có backend: gửi bằng ứng dụng email của người dùng (mailto). Nếu cần lưu dữ liệu, nối biểu mẫu với API/Formspree hoặc endpoint riêng trong `assets/js/main.js` (hàm submit của `contactForm`).
- **Bản đồ trang chủ**: file `assets/img/vietnam-map.svg` từ bộ `VictorCazanave/svg-maps` (nguồn simplemaps/amCharts), dùng nội tuyến; không cần mạng.
- **Bản đồ liên hệ**: tile © OpenStreetMap contributors (đã ghi nguồn trên trang), ảnh tĩnh lưu cục bộ; nút "Mở vị trí trong Google Maps" dẫn ra ngoài.
- **Ảnh**: Unsplash (giấy phép Unsplash), danh sách ID trong `tools/fetch_photos.py`; ảnh minh hoạ, không phải công trình thật của BN.

## Bản production & xuất bản

- `python3 tools/build_dist.py` tạo `dist/` chỉ gồm bản public đã minify (HTML/CSS/JS không sourcemap, ảnh, font, bản đồ) — không chứa `src/`, `tools/`, README hay dữ liệu nội bộ. Cần `npm install` một lần để có esbuild.
- `python3 tools/publish_public.py` build lại site, đồng bộ đúng nội dung `dist/` sang repo public `thanhpnit/bn-environmental-web` (GitHub Pages) rồi push. Link công khai và các lưu ý về mức độ che mã xem trong [DEPLOY.md](DEPLOY.md).
- Khi đổi domain hoặc đổi tên repo public, cập nhật `SITE_URL` trong `tools/build.py` (canonical/OG) và `OWNER`/`PUBLIC_REPO` trong `tools/publish_public.py`.

## Ghi chú kỹ thuật

- Menu mobile dùng `position: fixed` nên `.header-bar` phải tắt `backdrop-filter` ở breakpoint ≤1120px (nếu không, header trở thành containing block và menu bị nhốt trong thanh 68px).
- `index.html` nặng ~249 KB do bản đồ SVG 65 tỉnh được nhúng nội tuyến; không có request mạng nào cho bản đồ.
- Biến màu nằm ở `:root`; ảnh dùng `loading="lazy"` trừ ảnh hero; font đã preload qua CSS và ảnh hero có `fetchpriority="high"`.
