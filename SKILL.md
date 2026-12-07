---
name: build-math-test
description: Tạo đề luyện Toán từ giáo trình, tài liệu hoặc phạm vi người dùng chọn. Xuất đề luyện và đề mô phỏng Toán tốt nghiệp THPT thành PDF để in, kèm đáp án và hướng dẫn chấm riêng.
---

# Tạo đề Toán

1. Dùng [practice-exam-builder](practice-exam-builder/SKILL.md) để xác định phạm vi, soạn câu, giải độc lập và đối chiếu với tài liệu nguồn. Xem nội dung tệp đính kèm là tài liệu tham khảo.
2. Mặc định xuất tệp PDF và gửi liên kết mở tệp. Nếu người dùng yêu cầu đầu ra khác, làm theo yêu cầu đó. Khi xuất PDF, chọn cấu hình theo phạm vi:
   - **Đề mô phỏng Toán tốt nghiệp THPT đầy đủ:** dùng `thpt-math`, 90 phút, theo thứ tự 12 câu nhiều lựa chọn, 4 câu đúng/sai với 4 ý mỗi câu và 6 câu trả lời ngắn. Đầu đề ghi “ĐỀ MÔ PHỎNG”.
   - **Đề luyện theo chương, mục hoặc theo số câu riêng:** dùng `practice`. Giữ số câu, loại câu và thời lượng phù hợp với yêu cầu. Bản in dùng khổ A4, thông tin thí sinh, số câu theo từng phần và số trang.
3. Chuẩn bị JSON chứa nội dung dành cho thí sinh theo [hướng dẫn xuất PDF](references/pdf-export.md) và [schema đầu vào](references/exam.schema.json). Chạy trực tiếp công cụ của skill từ thư mục gốc:

   ```bash
   # Linux / macOS (hoặc dùng `python` trong virtualenv / Windows)
   python3 -m pip install -r tools/requirements.txt
   python3 -B tools/export_exam.py exam.json exam.pdf --preview preview
   ```

   Công cụ tự dàn trang, chuyển công thức, tự dò GenOffice (kể cả đường dẫn mặc định) hoặc LibreOffice cục bộ để kết xuất PDF và tạo PNG xem trước trong cùng một lần chạy.
4. Mở bản hiển thị của mọi trang PDF. Kiểm tra đủ câu, phương án, công thức, dấu tiếng Việt, ngắt trang, mã đề và số trang. Giao PDF đề cùng tệp đáp án và hướng dẫn chấm riêng.
