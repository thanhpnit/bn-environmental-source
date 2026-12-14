# Xuất bản & cập nhật website

## Link gửi khách

**https://thanhpnit.github.io/bn-environmental-web/**

## Cách tổ chức

| Repo | Chế độ | Nội dung |
| --- | --- | --- |
| `thanhpnit/bn-environmental-source` | **Public** | Toàn bộ mã nguồn: `src/`, `tools/`, `assets/` gốc, `content.py`, `dist/`, README, DEPLOY, CREDITS |
| `thanhpnit/bn-environmental-web` | **Public** | Chỉ bản production trong `dist/`: HTML/CSS/JS đã minify (không sourcemap, không comment), ảnh, font, bản đồ. Bật GitHub Pages từ nhánh `main`. |

Khách xem web chỉ thấy những gì trình duyệt tải về. Repo nguồn và repo production đều công khai theo yêu cầu; bản production được minify để gọn và dễ triển khai.

## Cập nhật nội dung

1. Sửa nội dung: dự án/tin tức trong `tools/content.py`, chữ tĩnh trong `src/pages/*.html`, giao diện trong `assets/css/style.css`, hành vi trong `assets/js/main.js`, thông tin liên hệ trong `tools/build.py` (`CONTACT`) và `assets/js/main.js` (`CONTACT_EMAIL`).
2. Build lại bản production:
   ```bash
   .venv/bin/python tools/build.py
   python3 tools/build_dist.py
   ```
   (cần `node_modules/esbuild` — nếu chưa có thì chạy `npm install` một lần.)
3. Lưu mã nguồn:
   ```bash
   git add -A
   git commit -m "Mô tả thay đổi"
   git push
   ```
4. Đẩy bản production lên repo public (GitHub Pages tự build lại sau khoảng 30–60 giây):
   ```bash
   python3 tools/publish_public.py
   ```

`publish_public.py` tự chạy lại build, thay toàn bộ nội dung repo public bằng đúng những gì trong `dist/`, rồi commit + push.

## Đổi link / gắn domain riêng

- Đổi tên repo public hoặc đổi tài khoản: sửa `OWNER` / `PUBLIC_REPO` trong `tools/publish_public.py` và `SITE_URL` trong `tools/build.py` (canonical/OG), sau đó bật Pages cho repo mới.
- Gắn domain riêng (ví dụ `bnenvironmental.vn`): trong repo public thêm file `CNAME` chứa tên miền, tạo bản ghi CNAME trỏ về `thanhpnit.github.io`, rồi bật HTTPS trong Settings → Pages. Bản build giữ đường dẫn tương đối nên không cần sửa code.
- Có thể dùng Cloudflare Pages/Netlify nối thẳng repo nguồn: Build command để trống, Output directory = `dist`.

## Lưu ý dữ liệu

- Email liên hệ hiện tại: `moitruongbaongoc.ltd@gmail.com` (khai báo ở `CONTACT` trong `tools/build.py`, footer, biểu mẫu liên hệ và `main.js`).
- Nội dung số liệu dự án/tác động là minh hoạ, xem mục cuối README trước khi công bố chính thức.
- Ảnh Wikimedia Commons được ghi công tại `nguon-anh.html` và [CREDITS.md](CREDITS.md); giữ lại trang này khi xuất bản.
