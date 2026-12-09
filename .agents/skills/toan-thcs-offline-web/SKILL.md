---
name: toan-thcs-offline-web
description: Kiến trúc chuẩn & kinh nghiệm thực chiến xây dựng ứng dụng web học tập Toán THCS (Toán 6, 7, 8, 9 — SGK KNTT) 1 tệp HTML duy nhất chạy Offline 100% (Zero-CDN), sẵn sàng triển khai lên GitHub Pages.
---

# Quy Trình & Kinh Nghiệm Xây Dựng Web Ôn Tập Toán THCS Offline (Zero-CDN)

## 1. Bố Cục 10 Chương 2 Học Kì Gọn Mắt (Tập 1 & Tập 2)
- Chia mục lục cây thành 2 cụm thu gọn được (`Tập 1: Ch.I–V` và `Tập 2: Ch.VI–X`) để tránh danh sách dài làm mỏi mắt trên Smart Tivi 65" và điện thoại.
- Kèm ô tìm kiếm từ khóa thời gian thực tô sáng `<mark class="hl">` cả trong tiêu đề lẫn nội dung kiến thức/bẫy sai lầm.
- Mỗi chương giữ cố định 3 tab con:
  1. `📖 Kiến thức & Mô phỏng SVG` (đối thoại *Thầy Túc Thông Thái & Bi Tò Mò* + thẻ trọng tâm + hộp đỏ `⚠️ Cảnh báo bẫy` + Phòng thí nghiệm SVG tương tác trực tiếp).
  2. `✏️ Luyện tập 3 cấp độ` (bộ lọc `NB / TH / VD`, nút gợi ý, chấm tức thì).
  3. `🃏 Lật thẻ Đúng/Sai 3D` (tái sử dụng chung kho 50 thẻ với Trạm Zero-G để tiết kiệm dung lượng và đồng bộ sư phạm).

## 2. Quy Tắc Kiểm Định Nghiệm Đẹp & 0% Sai Số Toán Học
- **Mulberry32 Seeded PRNG:** Dùng hạt giống cố định (VD: `20260707 + id * 7919`) để 30 đề thi thử luôn nhất quán số liệu trên mọi thiết bị.
- **Tỉ lệ thức & Dãy tỉ số bằng nhau:** Chọn trước hệ số tỉ lệ nguyên dương `k` rồi nhân ngược ra tổng `(p + q + r) * k` để nghiệm luôn là số nguyên đẹp.
- **Đa thức một biến & Nghiệm:** Chọn trước nghiệm `x₀` rồi tạo hệ số `b = a * x₀` (hoặc `P(x) = (x - r₁)(x - r₂)`), đảm bảo học sinh thử nghiệm nguyên tìm ra `P(x₀) = 0`.
- **Căn bậc hai & Giá trị tuyệt đối:** Luôn dùng số chính phương (`4, 9, 16, 25, 36, 49...`) cho bài tính tay; bẫy kinh điển là `√(a²) = |a| ≥ 0` (không bao giờ viết `√25 = ±5`).
- **Hình học & Bất đẳng thức tam giác:** Sinh cạnh thứ 3 thỏa mãn `|a - b| < c < a + b` (VD: `c = a + b - 2`), còn các phương án nhiễu lấy `a + b`, `a + b + 1`, `|a - b|` để đảm bảo đúng duy nhất 1 phương án và không trùng nhau.
- **Chống trùng phương án nhiễu (`makeMC`):** Luôn lọc trùng bằng `Set` / `includes()` trước khi `shuffle`, rồi chạy kịch bản kiểm thử Node VM (`1209_Kiem_Thu_Toan7_V01.py`) quét toàn bộ 30 đề + biến thể để đảm bảo 0 `NaN`, 0 `undefined`, 0 trùng đáp án.

## 3. SVG Chuẩn Dark Mode / Light Mode & Smart Tivi
- **Tuyệt đối không hardcode màu đen `#000` hay trắng `#fff`** cho nét vẽ và chữ trong SVG; luôn dùng biến CSS (`var(--in)`, `var(--p)`, `var(--ac)`, `var(--dg)`, `var(--mu)`, `var(--pl)`, `var(--s2)`).
- Chế độ Smart Tivi (`html.tv { --fs: 20px }`) dùng đơn vị `em` cho toàn bộ typography để chỉ cần đổi 1 biến `--fs` là phóng đều cả trang; thêm `text-wrap: balance` cho `h1`/`h2` chống rớt từ mồ côi.
- Tối ưu CPU cho Trạm Zero-G: Chỉ chạy `requestAnimationFrame` khi đang mở tab Zero-G và gọi `cancelAnimationFrame` ngay khi chuyển tab khác.

## 4. Quy Tắc Đặt Thư Mục Con Độc Lập Trên GitHub Pages
- Mỗi sản phẩm web đặt trong 1 thư mục con riêng viết thường, không dấu, nối bằng dấu gạch ngang (VD: `on-tap-toan7-ca-nam-kntt/`, `on-tap-toan8-ca-nam-kntt/`, `on-tap-toan9-ca-nam-kntt/`), bên trong có `index.html`, `backup/`, `Mo_Web_*_1Cham.bat` và `README.md`.
- Không bao giờ xóa hay ghi đè thư mục dự án cũ; ở Trang Cổng `index.html` thư mục gốc chỉ thêm 01 thẻ `<article class="card">` mới trỏ tới `./<ten-thu-muc>/`.
