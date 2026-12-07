# Xuất PDF theo mẫu đề tốt nghiệp THPT

Dùng bố cục từ đề tham khảo môn Toán của Bộ GD&ĐT công bố tháng 10/2024. Mẫu có cụm tiêu đề ở đầu trang, thời gian làm bài, ô họ tên và số báo danh, câu hỏi đánh số lại theo từng phần và chân trang dạng “Trang 1/4”. Với đề do skill tạo, dùng nhãn “ĐỀ MÔ PHỎNG” hoặc “ĐỀ LUYỆN TẬP”. Khổ A4 dọc, Times New Roman 12 pt và các lề 16–18 mm là thông số dàn trang của dự án.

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

- Profile `practice` nhận 1–4 phần. Mỗi phần có `type`, danh sách `questions` và có thể đặt `instruction`. Dùng `instructions` ở cấp đề cho quy ước chung. Các loại hợp lệ gồm `choice`, `true_false`, `short` và `written`. Mỗi câu có `text` và có thể thêm `image` trỏ tới tệp ảnh tương đối với JSON, hoặc `table` là mảng các hàng với số cột bằng nhau. Hàng đầu của `table` là tiêu đề. Dùng `after_table` cho yêu cầu làm bài đặt sau bảng.
- `choice` và `true_false` có đúng bốn mục trong `options`. `short` và `written` chỉ chứa yêu cầu làm bài. Dùng `$...$` hoặc `\\(...\\)` cho công thức. Trong JSON, nhân đôi dấu gạch ngược của lệnh LaTeX.
- Profile `thpt-math` dùng 90 phút và đúng 3 phần theo thứ tự: 12 câu nhiều lựa chọn, 4 câu đúng/sai với 4 ý mỗi câu, 6 câu trả lời ngắn. Cấu trúc này dùng cho đề mô phỏng Toán theo mẫu năm 2025. Đề luyện theo chương chọn `practice` để giữ số câu và thời lượng phù hợp.

## Chạy công cụ

Từ thư mục gốc của dự án:

```powershell
python -m pip install -r tools/requirements.txt
python -B tools/export_exam.py exam.json exam.pdf --preview preview
```

CLI dựng bố cục và công thức, kết xuất PDF bằng GenOffice hoặc LibreOffice cục bộ và tạo PNG khi có `--preview`. Công cụ tự tìm GenOffice trước rồi đến LibreOffice. Dùng `--renderer genoffice` để chỉ định GenOffice hoặc truyền đường dẫn tới `soffice` để chọn LibreOffice. Đổi đuôi đầu ra sang `.docx` nếu cần bản chỉnh sửa.

Mở ảnh của từng trang. Đối chiếu dấu tiếng Việt, chỉ số, phân số, ký hiệu, hình và bảng với đề nguồn. Kiểm tra đủ câu, phương án, mã đề, tổng số trang và dòng kết thúc. Khi sửa đề, kết xuất lại từ JSON.

## Mã tái sử dụng

Bố cục và quy trình xuất PDF nằm trong [export_exam.py](../tools/export_exam.py). Mô-đun [math_omml.py](../tools/math_omml.py) chuyển LaTeX thành công thức OMML và đi kèm [giấy phép MIT](../tools/LICENSE.math-omml) của bGiaHuy.
