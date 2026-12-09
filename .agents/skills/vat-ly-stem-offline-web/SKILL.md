---
name: vat-ly-stem-offline-web
description: Kiến trúc chuẩn & kinh nghiệm thực chiến xây dựng Cổng Học Liệu Vật Lý & STEM THCS (4 khối 6–7–8–9) 1 tệp HTML duy nhất chạy Offline 100% (Zero-CDN), nhẹ dưới 150 KB.
---

# Quy Trình & Kinh Nghiệm Xây Dựng Web Học Liệu Vật Lý & STEM THCS Offline

## 1. Kiến Trúc Đa Khối Thông Minh (4 Khối Trong 1 Tệp Gọn Nhẹ)
- Dùng bộ lọc khối lớp cố định ở thanh điều hướng (`Lớp 8 & 9 (Trọng tâm)` mặc định, chuyển 1 chạm sang `Lớp 8`, `Lớp 9`, `Lớp 6`, `Lớp 7`, `Cả 4 khối`) để lọc đồng bộ cả 4 phân hệ: **Thí nghiệm SVG**, **Đề thực tiễn**, **Zero-G** và **Dự án STEM**.
- Lưu dữ liệu 12 thí nghiệm, 8 dự án STEM và 40 thẻ Zero-G dạng mảng JSON gọn + hàm render động bằng JavaScript thuần giúp giữ tổng dung lượng tệp dưới 100 KB, chạy mượt 100% trên máy tính văn phòng CPU-only.

## 2. Triết Lý Sư Phạm "Vấn Đề Đời Sống → Mô Phỏng → Giải Mã"
- Mỗi Phòng thí nghiệm SVG bắt buộc mở đầu bằng 1 câu hỏi đời sống quen thuộc (tàu sắt nổi, chân đập thủy điện, nhảy aptomat, dimmer đèn học, hóa đơn tiền điện, kính cận/lão, khoảng cách an toàn trời mưa, rạp chiếu phim chống vang), có thanh trượt + bảng số liệu đo tự động + hộp **Giải mã đời sống**.
- Đề luyện tập thực tiễn luôn kèm cảnh báo đổi đơn vị chuẩn SI (`cm → m`, `W → kW`, `km/h → m/s`, `g → kg`) và hiển thị sắc nét các ký hiệu Unicode thuần (`Ω, µA, m³, kg/m³, Δl, kWh, °`) mà không cần tải font ngoài.

## 3. In Phiếu Giao Việc STEM Từng Dự Án (Chuẩn CV 5512)
- Gắn class `body.print-stem` và `.stem-card.printing` khi bấm nút **In phiếu giao việc STEM** để `@media print` chỉ in duy nhất phiếu dự án STEM đang chọn (gồm Bài toán thực tế, Vật liệu 0 đồng, Bản vẽ nguyên lý SVG và Bảng Rubric 100 điểm) gọn đẹp trên 1 trang A4.

## 4. Bảo Toàn Kho Mã Nguồn & Độc Lập Thư Mục
- Đặt mỗi sản phẩm quà tặng/học liệu vào 1 thư mục con độc lập (VD: `vat-ly-thcs-6-9-stem-co-ngoc-bich/`), có bản sao `backup/index_V01.html`, tệp `.bat` 1 chạm UTF-8 và kịch bản kiểm chứng 5 bước hỗ trợ `Ctrl + Shift + Q`.
