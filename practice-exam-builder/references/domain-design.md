# Thiết kế và chấm theo môn

Bộ skill `build-math-test` được thiết kế chuyên biệt cho **Toán**, **Phân tích thống kê dữ liệu** và các môn khoa học tự nhiên thiên về tính toán gồm **Vật lí**, **Hóa học**, **Sinh học**. Khi thiết kế câu hỏi theo [thang đo tư duy Bloom](bloom-taxonomy.md):
- **Mức Vận dụng (`VD`: `apply`/`analyze`):** **giấu công thức sau các bài toán thực tế** — không nêu lộ tên công thức hay định luật để thí sinh tự nhận diện mô hình từ bối cảnh.
- **Mức Vận dụng cao (`VDC`: `evaluate`/`create`):** kết hợp **khó về mặt bài toán + vấn đề thực tiễn**, chia thành **2 loại**: (1) *khó về mặt thời gian tính toán* (`computational`: nhiều chặng/nhiều định luật nối tiếp, xử lý dữ liệu dài) và (2) *khó về mặt phương pháp/cách làm đòi hỏi sáng tạo* (`creative_method`: tự mô hình hóa, đặt ẩn/chọn góc nhìn mới, tối ưu nhiều ràng buộc).

## Toán

- Xác định định nghĩa, định lý và các giả thiết có vai trò quyết định. Với ký hiệu có nhiều quy ước, dùng quy ước của tài liệu nguồn hoặc ghi rõ trong đề.
- Tầng `NB`/`TH` (`remember`/`understand`): kiểm tra nhận diện công thức, đọc bảng biến thiên/đồ thị, biến đổi 1 bước hoặc thế số trực tiếp trên dữ kiện gọn.
- Tầng `VD`/`VDC` (`apply`/`analyze`/`evaluate`/`create`): chuyển từ tính thuần túy sang **mô hình hóa và giải bài toán thực tiễn** — chẳng hạn tối ưu chi phí vật liệu/thể tích/quỹ đạo, tăng trưởng–lãi suất, hình học không gian Oxyz trong kiến trúc/định vị, hoặc đại số tuyến tính ứng dụng (biến đổi tọa độ, trạng thái Markov, hệ phương trình cân bằng). Chỉ ra bài chứng minh thuần lý thuyết khi người dùng yêu cầu riêng.
- Chấm theo công thức/mô hình thiết lập, bước biến đổi chính, điều kiện ràng buộc và đáp số cuối cùng. Chấp nhận các cách giải và cách viết kết quả tương đương (ví dụ các cơ sở khác nhau của cùng một không gian).

## Phân tích thống kê dữ liệu

- Xác định rõ đơn vị quan sát, quần thể/mẫu khảo sát, đại lượng cần đo, mẫu số, đơn vị và quy ước làm tròn. Nêu rõ cách xử lý dữ liệu thiếu hoặc trọng số nếu ảnh hưởng đáp án.
- Tầng `NB`/`TH`: đọc bảng tần số/biểu đồ, tính chỉ số mô tả cơ bản (trung bình, trung vị, phương sai, xác suất đơn) và diễn giải ý nghĩa đại lượng.
- Tầng `VD`/`VDC`: sử dụng **dữ liệu khảo sát, y sinh, kinh doanh hoặc kiểm định chất lượng thực tế** — áp dụng công thức Bayes, khoảng tin cậy, kiểm định giả thuyết, so sánh theo nhóm (kể cả hiệu ứng gộp nhóm) và ra quyết định định lượng dựa trên kỳ vọng/rủi ro.
- Soát tổng xác suất, cỡ mẫu, chiều biểu đồ và mức ý nghĩa. Chấm riêng phần tính toán và phần kết luận; chỉ chấp nhận kết luận nhân quả khi thiết kế nghiên cứu trong đề hỗ trợ.

## Vật lí

- Chuẩn hóa hệ đơn vị (ưu tiên hệ SI), ghi rõ hằng số vật lí cần dùng (ví dụ $g$, $R$, $N_A$, $c$, đơn vị năng lượng $\text{J}$ / $\text{MeV}$) và quy ước làm tròn.
- Tầng `NB`/`TH`: nhận diện đại lượng, đơn vị, đọc trực tiếp giá trị từ đồ thị/bảng đo, tính trực tiếp 1 bước hoặc đổi đơn vị chuẩn.
- Tầng `VD`/`VDC`: gắn với **thiết bị, hiện tượng đời sống và số liệu thực nghiệm** — chẳng hạn đồ thị chu trình nhiệt động lực học, cân bằng nhiệt có hiệu suất thiết bị, áp suất khí trong bình/lốp xe ở điều kiện nhiệt độ thực tế, phân rã phóng xạ trong y học/khảo cổ, công suất và an toàn mạch điện.
- Kiểm tra tính hợp lý về mặt vật lí của đáp số (dấu, bậc độ lớn, giới hạn hiệu suất $< 100\%$, nhiệt độ tuyệt đối $T > 0\text{ K}$). Chấm cả bước chuyển đổi đơn vị, thiết lập phương trình định luật và đáp số kèm đơn vị.

## Hóa học

- Nêu rõ nguyên tử khối, điều kiện đo (điều kiện chuẩn $25^\circ\text{C}$, $1\text{ bar}$ với $V_m = 24{,}79\text{ L/mol}$ theo chương trình mới hoặc ghi rõ quy ước nếu tài liệu nguồn dùng chuẩn khác), trạng thái chất và hiệu suất phản ứng nếu có.
- Tầng `NB`/`TH`: nhận diện công thức, số oxi hóa, nhóm chức, viết biểu thức hằng số cân bằng, tính nồng độ hoặc $\Delta_r H^\circ$ trực tiếp 1 bước.
- Tầng `VD`/`VDC`: đặt trong **bối cảnh thí nghiệm, sản xuất, môi trường và đời sống** — tính toán hiệu suất quy trình tổng hợp, chuẩn độ xác định nồng độ mẫu thực tế, tính nhiệt lượng nhiên liệu, pha chế dung dịch/phân bón, hoặc đối chiếu hàm lượng chất ô nhiễm với ngưỡng quy chuẩn cho phép.
- Soát bảo toàn khối lượng, bảo toàn nguyên tố, bảo toàn electron và xác định đúng chất dư/chất hết. Chấm phương trình/bảo toàn, xử lý hiệu suất–độ tinh khiết và kết quả làm tròn đúng yêu cầu.

## Sinh học

- Quy ước rõ ký hiệu alen, kiểu gen, quy luật chi phối tính trạng (trội hoàn toàn/không hoàn toàn, liên kết giới tính, quần thể cân bằng hay không) và đơn vị sinh thái/sinh hóa.
- Tầng `NB`/`TH`: nhận diện cấu trúc phân tử (ADN/ARN/protein), bậc dinh dưỡng, tính trực tiếp số nuclêôtit, liên kết hiđrô hoặc tỉ lệ kiểu hình phép lai cơ bản.
- Tầng `VD`/`VDC`: gắn với **phả hệ thực tế, dữ liệu quần thể, nông nghiệp–chọn giống và sinh thái thực nghiệm** — tính xác suất tư vấn di truyền có điều kiện từ phả hệ, tần số alen/người mang gen bệnh trong cộng đồng (Hardy–Weinberg), phân tích bảng số liệu quang hợp/hô hấp theo yếu tố môi trường, hoặc đánh giá hiệu suất truyền năng lượng và quản lý quần thể sinh vật.
- Kiểm tra tổng tần số alen/kiểu gen bằng $1$, xác suất nằm trong $[0, 1]$ và điều kiện sinh học khả thi. Chấm lập luận xác định quy luật/kiểu gen riêng với bước tính xác suất cuối cùng.
