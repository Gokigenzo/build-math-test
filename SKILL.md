---
name: build-math-test
description: Tạo đề luyện Toán và các môn THPT từ giáo trình, tài liệu hoặc phạm vi người dùng chọn. Xuất trực tiếp PDF để in qua Typst nhúng, kèm đáp án và hướng dẫn chấm riêng.
---

# Tạo đề thi & đề luyện

1. Dùng [practice-exam-builder](practice-exam-builder/SKILL.md) để xác định phạm vi (chuyên biệt cho **Toán**, **Phân tích thống kê dữ liệu**, **Vật lí**, **Hóa học**, **Sinh học**), lập ma trận đặc tả theo [thang đo tư duy Bloom](practice-exam-builder/references/bloom-taxonomy.md) (`blueprint.json`, ánh xạ 6 bậc Bloom ↔ 4 mức `NB`/`TH`/`VD`/`VDC`; ưu tiên bài toán thực tiễn có bối cảnh cho `VD`/`VDC`), soạn thân câu hỏi khớp từng bậc, sinh lời giải trước rồi áp dụng nhiễu trong quá trình giải để tạo các lựa chọn sai (giữ nguyên đáp án đúng), sau đó kiểm tra độc lập và đối chiếu với tài liệu nguồn. Xem nội dung tệp đính kèm là tài liệu tham khảo.
2. Mặc định xuất tệp PDF và gửi liên kết mở tệp. Nếu người dùng yêu cầu định dạng khác, làm theo yêu cầu đó. Khi xuất PDF, chọn cấu hình theo phạm vi:
   - **Đề mô phỏng Toán tốt nghiệp THPT đầy đủ:** dùng `thpt-math`, 90 phút, theo thứ tự 12 câu nhiều lựa chọn, 4 câu đúng/sai với 4 ý mỗi câu và 6 câu trả lời ngắn. Đầu đề ghi “ĐỀ MÔ PHỎNG”.
   - **Đề luyện theo chương, mục hoặc đề mô phỏng các môn tính toán khác (Thống kê, Vật lí, Hóa học, Sinh học):** dùng `practice` (đặt `"masthead": true` nếu muốn có cụm tiêu đề 2 cột “ĐỀ MÔ PHỎNG | KỲ THI TỐT NGHIỆP THPT”). Giữ số câu, loại câu và thời lượng phù hợp với yêu cầu. Bản in dùng khổ A4, thông tin thí sinh, số câu theo từng phần và số trang.
3. Chuẩn bị `blueprint.json` theo [schema ma trận](references/blueprint.schema.json) và `exam.json` chứa nội dung dành cho thí sinh theo [hướng dẫn xuất PDF](references/pdf-export.md) và [schema đầu vào](references/exam.schema.json). Kiểm định ma trận Bloom rồi chạy công cụ xuất PDF của skill (dùng đường dẫn tuyệt đối tới `<thư-mục-skill>/tools/...` nếu gọi từ thư mục làm việc khác; trên Linux/macOS hiện đại nên tạo virtualenv riêng nếu hệ thống chặn `pip` toàn cục theo PEP 668):

   ```bash
   python3 -m pip install -r tools/requirements.txt
   python3 -B tools/validate_blueprint.py blueprint.json --exam exam.json --report matrix.md
   python3 -B tools/export_exam.py exam.json exam.pdf --preview preview
   ```

   Mặc định PDF phát thí sinh **ẩn** nhãn mức độ Bloom để giữ đề sạch; nếu người dùng cần bản tự luyện có hiện nhãn, thêm `--show-bloom` (tùy chọn `--bloom-style vn4|bloom6|both`). Công cụ tự kiểm tra dữ liệu, chuyển đổi công thức LaTeX sang Typst và biên dịch thẳng thành PDF (không cần cài Office/LibreOffice), đồng thời xuất PNG xem trước trong cùng một lần chạy.
4. Mở bản hiển thị của mọi trang PDF. Kiểm tra đủ câu, phương án, công thức, dấu tiếng Việt, ngắt trang, mã đề và số trang. Giao PDF đề cùng tệp đáp án riêng (kèm bảng Ma trận đặc tả Bloom, cột mức độ từng câu và hướng dẫn chấm).
