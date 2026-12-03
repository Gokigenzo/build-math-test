# Thiết kế và chấm theo môn

## Toán

- Xác định định nghĩa, định lý và các giả thiết có vai trò quyết định. Với ký hiệu có nhiều quy ước, dùng quy ước của tài liệu hoặc ghi rõ trong đề.
- Đi từ tính trực tiếp trên dữ kiện số đến tự chọn phương pháp, kết hợp nhiều phép tính hoặc tính ngược một ẩn cụ thể. Ví dụ với đại số tuyến tính, cho ma trận cụ thể rồi yêu cầu tính tích, tìm nghịch đảo, giải hệ, tính hạng, tìm cơ sở của hạt nhân hoặc tính ma trận đổi cơ sở.
- Với câu khó, chọn dữ kiện số làm xuất hiện một bước quyết định, chẳng hạn chốt bằng 0 cần đổi hàng hoặc hệ có biến tự do cần viết nghiệm tường minh. Chấm công thức hoặc thao tác, bước tính chính và đáp án. Chấp nhận các kết quả tương đương, ví dụ các cơ sở khác nhau của cùng một không gian.

## Lập trình

- Nêu chữ ký hoặc giao thức nhập/xuất, miền đầu vào, hành vi khi hòa hay khi thiếu dữ liệu nếu liên quan, và giới hạn kích thước nếu cần phân biệt thuật toán. Xác định phiên bản hoặc ngôn ngữ nếu ảnh hưởng kết quả.
- Từ mô phỏng trạng thái và viết hàm nhỏ đến đổi giả thiết dữ liệu, tìm phản ví dụ, sửa thuật toán và phân tích chi phí. Chẳng hạn, cửa sổ trượt cho bài tìm đoạn dài nhất có tổng không vượt ngưỡng có thể bỏ lỡ đoạn [4, -3] với ngưỡng 2 nếu áp dụng cách thu hẹp của bài số không âm.
- Kiểm tra kết quả trên ca thường, ca biên liên quan và ca phân biệt hai cách làm. Chấm tính đúng, lập luận hoặc bất biến và độ phức tạp theo yêu cầu đề.

## Phân tích thống kê dữ liệu

- Xác định đơn vị quan sát, quần thể hoặc nhóm đích, đại lượng cần đo, mẫu số, đơn vị và cách lấy mẫu khi ảnh hưởng diễn giải. Nêu quy ước về dữ liệu thiếu hoặc trọng số nếu cần.
- Từ đọc bảng và tính chỉ số đến chọn cách tổng hợp, so sánh theo nhóm và diễn giải độ bất định nếu nằm trong phần học. Biến thể khó có thể yêu cầu giải thích vì sao kết quả theo nhóm và kết quả gộp thay đổi, hoặc trả lời hai câu hỏi bằng hai cách chuẩn hóa.
- Soát tổng xác suất, cỡ mẫu, chiều của biểu đồ và quy tắc làm tròn. Chấm tính toán và diễn giải riêng. Chỉ chấp nhận kết luận nhân quả khi thiết kế và giả thiết của đề hỗ trợ.

## Cơ sở dữ liệu

- Xác định mỗi dòng đại diện cho gì, khóa, lực lượng quan hệ, mức gom nhóm và định nghĩa dữ liệu được tính. Nêu hệ SQL khi cú pháp hay ngữ nghĩa phụ thuộc hệ. Ghi quy tắc về thứ tự, hòa hạng, giá trị NULL hoặc thời gian nếu ảnh hưởng đáp án.
- Từ dự đoán kết quả truy vấn nhỏ đến tự viết truy vấn, rồi tạo bộ dữ liệu khiến hai truy vấn khác nhau. Ví dụ, một dòng mỗi sinh viên, đếm bài bắt buộc đã nộp ít nhất một lần và giữ sinh viên chưa nộp với giá trị 0. Ca thử phân biệt nên gồm sinh viên chưa nộp, lượt nộp lặp và bài ngoài phạm vi.
- Chấm theo ngữ nghĩa của đầu ra và ràng buộc đã nêu. Chấp nhận truy vấn tương đương. Với thiết kế lược đồ hoặc giao dịch, chấm cách bảo vệ quy tắc nghiệp vụ theo nội dung tài liệu.
