# Xuất bản & cập nhật website

## Link gửi khách

**https://thanhpnit.github.io/bn-environmental-web/**

## Cách tổ chức

| Repo | Chế độ | Nội dung |
| --- | --- | --- |
| `thanhpnit/bn-environmental-source` | **Private** | Toàn bộ mã nguồn: `src/`, `tools/`, `assets/` gốc, `content.py`, README, `dist/` |
| `thanhpnit/bn-environmental-web` | **Public** | Chỉ bản production trong `dist/`: HTML/CSS/JS đã minify (không sourcemap, không comment), ảnh, font, bản đồ. Bật GitHub Pages từ nhánh `main`. |

Khách xem web chỉ thấy những gì trình duyệt tải về. Repo phát triển (mã nguồn chưa minify, script build, nội dung `content.py`, ghi chú nội bộ) nằm ở repo **private**, không được push sang repo public.

> Lưu ý thực tế: với website tĩnh, trình duyệt của khách luôn tải HTML/CSS/JS về máy và có thể xem qua DevTools. Việc minify + không sourcemap chỉ làm mã khó đọc, không che giấu tuyệt đối được. Muốn không có repo public nào cả thì cần GitHub Pro (Pages cho repo private) hoặc Cloudflare Pages/Netlify nối với repo private.

## Cập nhật nội dung

1. Sửa nội dung: dự án/tin tức trong `tools/content.py`, chữ tĩnh trong `src/pages/*.html`, giao diện trong `assets/css/style.css`, hành vi trong `assets/js/main.js`.
2. Build lại bản production:
   ```bash
   .venv/bin/python tools/build.py
   python3 tools/build_dist.py
   ```
   (cần `node_modules/esbuild` — nếu chưa có thì chạy `npm install` một lần.)
3. Lưu vào repo private:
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

- Đổi tên repo public hoặc đổi tài khoản: sửa `OWNER` / `PUBLIC_REPO` trong `tools/publish_public.py`, sau đó bật Pages cho repo mới.
- Gắn domain riêng (ví dụ `bnenvironmental.vn`): trong repo public thêm file `CNAME` chứa tên miền, tạo bản ghi CNAME `www` trỏ về `thanhpnit.github.io`, rồi bật HTTPS trong Settings → Pages. Bản build giữ đường dẫn tương đối nên không cần sửa code.
- Nếu dùng Cloudflare Pages/Netlify nối thẳng repo private: Build command để trống, Output directory = `dist` — khi đó không cần repo public và link sẽ có dạng `*.pages.dev` / `*.netlify.app`.
