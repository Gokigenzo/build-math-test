# Chuẩn câu hỏi từ đề ôn MAI391

Nguồn tham chiếu ban đầu là dethi.pdf. Số trang dưới đây là vị trí trong PDF. Các mẫu được mô tả để skill hoạt động độc lập với tệp gốc. Khi người dùng đưa một đề mẫu mới, ưu tiên phong cách và phạm vi của mẫu mới theo yêu cầu, đồng thời kiểm tra tính đúng của từng câu.

| Mốc trong đề mẫu | Kỹ thuật có thể áp dụng lại |
|---|---|
| Chương 3, Câu 40, trang 4 | Đặt cạnh nhau hai mệnh đề dễ nhầm về cùng một khái niệm. Có thể yêu cầu lý do hoặc phản ví dụ ngắn. |
| Chương 3, Câu 42, trang 4 | Cho biết một tính chất đúng rồi hỏi ngược về điều kiện hoặc tham số cần có. Kiểm tra đầy đủ các điều kiện nếu đổi sang bài hỏi mọi tham số hợp lệ. |
| Chương 4, Câu 1, trang 10 | Cho dữ kiện khiến lời giải ngắn nếu nhận ra cấu trúc, như tính vết sau phép đồng dạng. Câu mới nên thưởng cho bước nhận ra cấu trúc. |
| Chương 6, Câu 80, trang 48 | Tính phương sai hỗn hợp bằng cách cộng phần biến thiên trong nhóm và giữa nhóm. Dùng lỗi bỏ một thành phần làm cơ sở viết phương án nhiễu mới. |
| Chương 7, Câu 13, trang 55 | Sau một bước cập nhật, hỏi độ dài dịch chuyển. Cách hỏi đo khả năng phân biệt trạng thái mới, độ dịch chuyển và đại lượng cần trả lời. |
| Chương 11, Câu 2, trang 60 | Tổng trọng số là 0,8. Khi biến thể hóa, chỉ rõ đang kiểm tra chuẩn hóa, tính mômen của biểu thức nguyên dạng hay tính kỳ vọng của mô hình đã chuẩn hóa. |

Một câu mẫu tốt có nhiệm vụ rõ và dữ kiện đủ, số liệu vừa với kỹ năng đang kiểm tra, đáp án kiểm chứng được và bước suy luận có thể nêu trong lời giải. Tra lại câu bị dựng lại, câu bị cắt, lựa chọn trùng nghĩa và quy ước bị thiếu trước khi tái sử dụng. Tăng độ khó bằng cách đổi dữ kiện có ý nghĩa, điều kiện áp dụng hoặc yêu cầu kết luận.

## Quy trình sinh câu hỏi theo hướng giải trước – gây nhiễu quá trình giải

Khi soạn câu hỏi có lựa chọn (nhất là câu `choice` và các ý sai của câu `true_false`), không sinh ngẫu nhiên 4 phương án rồi mới kiểm tra. Thay vào đó, thực hiện tuần tự 4 bước sau:

1. **Soạn thân câu hỏi:** Viết rõ đề bài, giả thiết, ký hiệu và đơn vị cần trả lời; chưa viết phương án lựa chọn.
2. **Sinh lời giải trước và giữ nguyên đáp án đúng:** Giải đầy đủ từng bước từ công thức gốc, biến đổi đại số đến thế số và làm tròn; chốt kết quả cuối cùng và **giữ nguyên** làm đáp án đúng.
3. **Áp dụng nhiễu vào quá trình giải để tạo đáp án sai:** Chọn các điểm dễ sai ngay trên lời giải vừa viết, chèn một lỗi nhận thức hoặc lỗi tính toán cụ thể vào bước giải rồi tính tiếp phần còn lại theo nhánh sai đó để thu được từng phương án nhiễu (với câu `choice`, có thể sinh dư 4–6 ứng viên nhiễu rồi chọn 3 phương án sát thực tế và phân biệt nhất).
4. **Lọc trùng, đồng nhất hiển thị và hoàn thiện câu hỏi:** Kiểm tra không có hai phương án bằng nhau hoặc tương đương nhau, loại phương án vô lý/quá lộ liễu, đồng nhất định dạng biểu diễn (dạng phân số/thập phân, căn thức, đơn vị) và gán nhãn A/B/C/D hợp lý.

### Các dạng nhiễu quá trình giải thường dùng

- **Nhiễu công thức hoặc bỏ thành phần:** Thiếu một số hạng (như bỏ phương sai giữa nhóm trong phương sai hỗn hợp), dùng sai công thức gần giống, quên hệ số tỷ lệ (`1/2`, `2`, `n - 1` thay vì `n`).
- **Nhiễu phép biến đổi đại số:** Sai dấu khi chuyển vế hoặc đạo hàm/tích phân, quên bình phương hoặc quên lấy căn, tính nhầm nhân/chia trước cộng/trừ hoặc nghịch đảo nhầm ma trận/phân số.
- **Nhiễu điều kiện, cận, chuẩn hóa hoặc đơn vị:** Quên chuẩn hóa tổng xác suất/trọng số về `1`, lấy sai cận tích phân, không đổi đơn vị (độ sang radian, phần trăm sang thập phân), hoặc bỏ qua điều kiện biên.
- **Dừng sớm hoặc trả lời nhầm đại lượng:** Lấy kết quả trung gian làm đáp án cuối cùng, trả lời trạng thái mới thay vì độ dịch chuyển, hoặc tính ra $x^2$ nhưng quên suy ra $x$.

### Liên kết dạng nhiễu với bậc tư duy Bloom

Khi chọn lỗi nhiễu cho từng câu, ưu tiên nhóm lỗi tương ứng với bậc Bloom đã khai báo trong ma trận (xem thêm [bloom-taxonomy.md](bloom-taxonomy.md)):

- **`remember` / `understand` (`NB` / `TH`):** nhầm ký hiệu, đảo định nghĩa/công thức, sai dấu, nhầm đơn vị chuẩn hoặc quên điều kiện xác định.
- **`apply` (`VD`):** quên đổi đơn vị thực tế (phút → giây, $\text{cm} \to \text{m}$, $\% \to$ thập phân), quên hệ số/hiệu suất/chuẩn hóa, bỏ một thành phần công thức hoặc dừng ở kết quả trung gian.
- **`analyze` / `evaluate` / `create` (`VD` / `VDC`):** bỏ qua điều kiện biên trong bối cảnh thực tiễn, nhầm chất dư/chất hết, nhầm mẫu số xác suất có điều kiện, chọn cực trị địa phương ngoài miền ràng buộc thực tế hoặc trả lời nhầm đại lượng cần tối ưu.
