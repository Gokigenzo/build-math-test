# Xuất PDF theo mẫu đề tốt nghiệp THPT (Typst)

Dùng bố cục từ đề tham khảo môn Toán của Bộ GD&ĐT công bố tháng 10/2024. Mẫu có cụm tiêu đề ở đầu trang, thời gian làm bài, ô họ tên và số báo danh, khung mã đề, câu hỏi đánh số lại theo từng phần và chân trang dạng “Trang 1/4”. Với đề do skill tạo, dùng nhãn “ĐỀ MÔ PHỎNG” hoặc “ĐỀ LUYỆN TẬP”. Khổ A4 dọc, font serif 12 pt (`Times New Roman` / `Liberation Serif` / `DejaVu Serif`) và các lề 16–18 mm là thông số dàn trang của dự án.

- [Công bố cấu trúc định dạng từ năm 2025](https://vqa.moet.gov.vn/vi/news/thong-bao/cau-truc-dinh-dang-de-thi-tot-nghiep-thpt-tu-nam-2025-74.html)
- [Công bố đề tham khảo tháng 10/2024](https://vqa.moet.gov.vn/vi/news/tin-tuc-su-kien/de-thi-tham-khao-ky-thi-tot-nghiep-thpt-tu-nam-2025-159.html)
- [Bản PDF đề tham khảo môn Toán](https://cmcu.edu.vn/wp-content/uploads/2024/10/De-tham-khao-ki-thi-tot-nghiep-THPT-2025-mon-TOAN-da-nen.pdf)

## Chuẩn bị dữ liệu

Lưu JSON UTF-8 từ đề đã rà đáp án. Chỉ đưa nội dung dành cho thí sinh vào JSON. Giữ đáp án, lời giải và nguồn đối chiếu trong tài liệu riêng. Ví dụ ngắn dùng profile `practice`:

```json
{
  "profile": "practice",
  "title": "ĐỀ LUYỆN TẬP HÀM SỐ",
  "subject": "Toán",
  "minutes": 15,
  "code": "0101",
  "parts": [
    {
      "type": "choice",
      "questions": [
        {
          "text": "Tính $f(2)$ với $f(x)=\\frac{x}{2}$.",
          "options": ["$1$", "$2$", "$3$", "$4$"]
        }
      ]
    }
  ]
}
```

- Profile `practice` nhận 1–4 phần. Có thể đặt `"masthead": true` để bật cụm tiêu đề 2 cột “ĐỀ MÔ PHỎNG | KỲ THI TỐT NGHIỆP THPT” (hữu ích cho đề mô phỏng các môn khác như Vật lí, Hóa học). Mỗi phần có `type`, danh sách `questions` và có thể đặt `instruction` (hỗ trợ LaTeX inline). Dùng `instructions` ở cấp đề cho quy ước chung. Các loại hợp lệ gồm `choice`, `true_false`, `short` và `written`. Mỗi câu có `text` và có thể thêm:
  - `image` trỏ tới tệp ảnh tương đối với JSON (nằm trong thư mục chứa JSON hoặc thư mục con), tùy chọn `image_width_mm` (10–170 mm; mặc định tự điều chỉnh trong khoảng 25–90 mm theo độ phân giải ảnh) và `image_caption` (chú thích in nghiêng bên dưới ảnh, luôn giữ liền khối với ảnh).
  - `table` là mảng các hàng với số cột bằng nhau (mỗi ô là chuỗi; hàng đầu là tiêu đề, hỗ trợ công thức toán trực tiếp trong ô bảng). Dùng `after_table` (chỉ khi có `table`) cho yêu cầu làm bài đặt sau bảng.
- `choice` và `true_false` có đúng bốn mục trong `options` (phương án `choice` ngắn sẽ tự động xếp 4 cột hoặc 2×2). `short` và `written` không có `options`. Dùng `$...$` hoặc `\\(...\\)` cho công thức inline, `$$...$$` hoặc `\\[...\\]` cho công thức display căn giữa trên dòng riêng. Trong JSON, nhân đôi dấu gạch ngược của lệnh LaTeX. Xem đặc tả đầy đủ tại [exam.schema.json](exam.schema.json).
- **Nhãn mức độ tư duy Bloom (tùy chọn):** mỗi câu có thể gắn `"bloom"` (`remember`, `understand`, `apply`, `analyze`, `evaluate`, `create`) và câu `true_false` có thể gắn thêm `"sub_blooms"` (mảng 4 phần tử cho 4 ý `a..d`) để đối chiếu với ma trận [blueprint.schema.json](blueprint.schema.json). Mặc định nhãn **ẩn hoàn toàn** trên PDF phát thí sinh; chỉ hiển thị khi đặt `"show_bloom_tags": true` (kèm tùy chọn `"bloom_label_style": "vn4" | "bloom6" | "both"`) hoặc truyền cờ `--show-bloom` khi chạy CLI.
- Profile `thpt-math` dùng 90 phút và đúng 3 phần theo thứ tự: 12 câu nhiều lựa chọn, 4 câu đúng/sai với 4 ý mỗi câu, 6 câu trả lời ngắn. Cấu trúc này dùng cho đề mô phỏng Toán theo mẫu năm 2025.

## Chạy công cụ

Từ thư mục gốc của skill (trên Linux/macOS nếu hệ thống áp dụng PEP 668 thì tạo `venv` hoặc dùng `uv` trước khi `pip install`):

```bash
python3 -m pip install -r tools/requirements.txt
python3 -B tools/validate_blueprint.py blueprint.json --exam exam.json --report matrix.md
python3 -B tools/export_exam.py exam.json exam.pdf --preview preview
# Tùy chọn hiện nhãn Bloom trên đề tự luyện (hoặc ép ẩn bằng --hide-bloom):
python3 -B tools/export_exam.py exam.json exam-bloom.pdf --show-bloom --bloom-style both
```

CLI dựng mã nguồn Typst, chuyển công thức LaTeX → Typst thuần Python ([math_typst.py](../tools/math_typst.py)), biên dịch trực tiếp thành PDF qua thư viện nhúng `typst` (**không cần GenOffice, LibreOffice hay Word**), hậu kiểm cấu trúc trang/bảng và tạo PNG xem trước khi có `--preview`. Có thể truyền `--emit-typ <file.typ>` để lưu lại mã nguồn Typst trung gian.

- **Chạy kiểm thử tự động:**

```bash
python3 -B -m unittest discover -s tests -v
```

Mở ảnh của từng trang. Đối chiếu dấu tiếng Việt, chỉ số, phân số, ký hiệu, hình và bảng với đề nguồn. Kiểm tra đủ câu, phương án, mã đề, tổng số trang và dòng kết thúc. Khi sửa đề, kết xuất lại từ JSON.

## Mã nguồn chính

Bố cục, kiểm tra dữ liệu và xuất PDF nằm trong [export_exam.py](../tools/export_exam.py). Bộ chuyển LaTeX sang Typst nằm trong [math_typst.py](../tools/math_typst.py).
