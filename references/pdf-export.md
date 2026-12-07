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

- Profile `practice` nhận 1–4 phần. Mỗi phần có `type`, danh sách `questions` và có thể đặt `instruction` (hỗ trợ công thức LaTeX inline). Dùng `instructions` ở cấp đề cho quy ước chung. Các loại hợp lệ gồm `choice`, `true_false`, `short` và `written`. Mỗi câu có `text` và có thể thêm:
  - `image` trỏ tới tệp ảnh tương đối với JSON (nằm trong thư mục chứa JSON hoặc thư mục con), tùy chọn `image_width_mm` (10–170 mm; mặc định tự điều chỉnh trong khoảng 25–90 mm theo độ phân giải ảnh) và `image_caption` (chú thích in nghiêng dưới ảnh).
  - `table` là mảng các hàng với số cột bằng nhau (mỗi ô là chuỗi; hàng đầu là tiêu đề). Dùng `after_table` (chỉ khi có `table`) cho yêu cầu làm bài đặt sau bảng.
- `choice` và `true_false` có đúng bốn mục trong `options` (phương án `choice` ngắn sẽ tự động xếp 4 cột hoặc 2×2 bằng tab stops). `short` và `written` không có `options`. Dùng `$...$` hoặc `\\(...\\)` cho công thức inline, `$$...$$` hoặc `\\[...\\]` cho công thức display căn giữa trên dòng riêng. Trong JSON, nhân đôi dấu gạch ngược của lệnh LaTeX. Xem đặc tả đầy đủ tại [exam.schema.json](exam.schema.json).
- Profile `thpt-math` dùng 90 phút và đúng 3 phần theo thứ tự: 12 câu nhiều lựa chọn, 4 câu đúng/sai với 4 ý mỗi câu, 6 câu trả lời ngắn. Cấu trúc này dùng cho đề mô phỏng Toán theo mẫu năm 2025. Đề luyện theo chương chọn `practice` để giữ số câu và thời lượng phù hợp.

## Chạy công cụ

Từ thư mục gốc của dự án (dùng `python` trên Windows hoặc `python3` / Python trong virtualenv trên Linux/macOS):

```bash
python3 -m pip install -r tools/requirements.txt
python3 -B tools/export_exam.py exam.json exam.pdf --preview preview
```

CLI dựng bố cục và công thức, tự tìm GenOffice (trong `PATH` hoặc đường dẫn cài đặt mặc định như `/opt/GenOffice/resources/cli/genoffice` trên Linux) rồi đến LibreOffice (`soffice`/`libreoffice`), kết xuất PDF, hậu kiểm cấu trúc trang/bảng và tạo PNG khi có `--preview`. Dùng `--renderer genoffice` hoặc truyền đường dẫn tới CLI `genoffice` / `soffice` để chỉ định trình kết xuất. Đổi đuôi đầu ra sang `.docx` nếu cần bản chỉnh sửa.

- **Môi trường & font:** Bản in dùng khổ A4 với font serif `Times New Roman` (trên Linux thường ánh xạ sang `Liberation Serif`).
- **Lưu ý trình kết xuất GenOffice 0.11.0:** Công thức `\cancel`, `\bcancel`, `\xcancel` được biên dịch thành `<m:borderBox>` chuẩn Word/LibreOffice OMML trong `.docx`, nhưng engine PDF của GenOffice 0.11.0 hiện bỏ qua nét gạch chéo của `<m:borderBox>` khi xuất PDF.
- **Chạy kiểm thử tự động:**

```bash
python3 -B -m unittest discover -s tests -v
```

Mở ảnh của từng trang. Đối chiếu dấu tiếng Việt, chỉ số, phân số, ký hiệu, hình và bảng với đề nguồn. Kiểm tra đủ câu, phương án, mã đề, tổng số trang và dòng kết thúc. Khi sửa đề, kết xuất lại từ JSON.

## Mã tái sử dụng

Bố cục và quy trình xuất PDF nằm trong [export_exam.py](../tools/export_exam.py). Mô-đun [math_omml.py](../tools/math_omml.py) chuyển LaTeX thành công thức OMML và đi kèm [giấy phép MIT](../tools/LICENSE.math-omml) của bGiaHuy.
