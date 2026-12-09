---
name: ngoai-ngu-thcs-offline-web
description: Kiến trúc chuẩn & kinh nghiệm thực chiến xây dựng ứng dụng web học tập Tiếng Anh THCS (Global Success 6, 7, 8, 9) 1 tệp HTML duy nhất chạy Offline 100% (Zero-CDN), sẵn sàng triển khai lên GitHub Pages.
---

# Quy Trình & Kinh Nghiệm Xây Dựng Web Ôn Tập Tiếng Anh THCS Offline (Zero-CDN)

## 1. Bố Cục 12 Units (Cả Năm) & 6 Units (Học Kì I)
- Với bản **Cả năm (12 Units)**: Chia mục lục cây thành 2 cụm thu gọn được (`Học kì I: Unit 1–6` và `Học kì II: Unit 7–12`), kèm ô tìm kiếm từ vựng, phiên âm IPA và ngữ pháp tô sáng `<mark class="hl">` thời gian thực.
- Với bản **Học kì I (6 Units)**: Khóa chặt toàn bộ ngân hàng Phonetics, Vocab/Grammar, Cloze, Reading, Writing và 50 thẻ Zero-G trong phạm vi `Unit 1 – Unit 6` (tuyệt đối không lẫn kiến thức HK2).

## 2. Quy Chuẩn Hiển Thị Ký Hiệu IPA & Phát Âm Offline Không Cần Font Ngoài
- Dùng trực tiếp ký tự Unicode UTF-8 chuẩn cho toàn bộ bảng IPA (`/ə/, /ɜː/, /ɪd/, /ʃ/, /ʒ/, /ɒ/, /ɔː/, /tʃ/, /dʒ/, /aɪ/, /eɪ/, /ɪə/, /eə/`) kết hợp font hệ thống `"Segoe UI", "DejaVu Sans", Arial, sans-serif` — hiển thị sắc nét trên cả Windows, Linux, Android và iOS mà không tải Google Fonts.
- Tích hợp nút nghe `🔊` dùng `window.speechSynthesis` (`en-GB`, tốc độ `0.92`) kèm cơ chế dự phòng hiển thị thông báo phiên âm IPA khi thiết bị không có giọng đọc offline.

## 3. Chuẩn Hóa Chấm Câu Tự Động Phần Writing (Rewrite & Reorder)
- Hàm chuẩn hóa `normAns(s)` loại bỏ khoảng trắng thừa, chuyển chữ thường, đồng nhất dấu nháy đơn (`’` → `'`) và bỏ dấu câu cuối câu (`.,!?;:`) giúp chấm chính xác linh hoạt ngay cả khi học sinh quên dấu chấm cuối hoặc gõ dư khoảng trắng.
- Với bài viết lại câu (`Rewrite`), lưu mảng `accepted` gồm cả câu đầy đủ lẫn phần điền tiếp vào chỗ trống để học sinh gõ theo cách nào cũng được chấm đúng công bằng.

## 4. SVG Sơ Đồ Ngữ Pháp Chuẩn Dark Mode & Quy Tắc GitHub Pages
- Sơ đồ **Tam giác đảo ngược `IN – ON – AT`** (Unit 6), bảng phân loại `-ed` (`/ɪd/ – /t/ – /d/`), kệ thực phẩm Đếm được/Không đếm được và biểu đồ năng lượng tái tạo đều dùng biến CSS (`var(--p)`, `var(--in)`, `var(--ac)`, `var(--ok)`, `var(--s2)`) để sắc nét ở cả chế độ Sáng và Tối.
- Mỗi ứng dụng đặt trong 1 thư mục con độc lập viết thường không dấu (`on-tap-tieng-anh-7-ca-nam-global-success/`, `on-tap-tieng-anh-7-hk1-global-success/`), chỉ thêm thẻ dẫn link mới vào Trang Cổng `index.html` mà không đụng chạm các thư mục dự án cũ.
