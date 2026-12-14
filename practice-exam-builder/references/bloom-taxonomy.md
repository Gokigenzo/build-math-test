# Thang đo Mức độ Tư duy Bloom cho Đề Toán, Thống kê và Khoa học Tự nhiên

Tài liệu này chuẩn hóa **6 bậc Bloom cải tiến** (Anderson & Krathwohl) kết hợp **ánh xạ 2 chiều sang 4 mức đánh giá của Bộ GD&ĐT Việt Nam (`NB`, `TH`, `VD`, `VDC`)** để điều kiện hóa toàn bộ quy trình sinh câu hỏi, gây nhiễu và kiểm định đề trong `build-math-test`.

## 1. Bảng ánh xạ 2 chiều: 6 bậc Bloom ↔ 4 mức Việt Nam

| Thứ tự | Mã JSON (`bloom`) | Tên Tiếng Việt | Mức VN (`vn_level`) | Bản chất tư duy & Yêu cầu đầu ra |
| :-: | :--- | :--- | :-: | :--- |
| 1 | `remember` | **Nhớ** | `NB` (Nhận biết) | Nhận diện định nghĩa, ký hiệu, đơn vị SI, định luật/công thức nguyên mẫu; đọc trực tiếp số liệu từ bảng, đồ thị hoặc sơ đồ không qua biến đổi. |
| 2 | `understand` | **Hiểu** | `TH` (Thông hiểu) | Diễn giải ý nghĩa vật lí/hóa học/sinh học/thống kê của đại lượng; biến đổi tương đương 1 bước; thế số trực tiếp vào công thức chuẩn; nhận diện điều kiện áp dụng. |
| 3 | `apply` | **Vận dụng** | `VD` (Vận dụng) | **Giấu công thức sau bài toán thực tế:** không nêu lộ tên công thức hay định luật; thí sinh phải đọc hiểu tình huống thực tiễn, tự rút trích dữ kiện, đổi đơn vị, nhận diện đúng công thức và ghép 2–3 bước tính để ra đáp số. |
| 4 | `analyze` | **Phân tích** | `VD` (Vận dụng) | **Giấu công thức và cấu trúc giải sau bài toán thực tế nhiều dữ kiện** (bảng đo, đồ thị quá trình, sơ đồ phản ứng/phả hệ); tự tách biến số ảnh hưởng, phân rã bài toán thành các bước liên kết, so sánh trạng thái hoặc chỉ ra nguyên nhân sai lệch. |
| 5 | `evaluate` | **Đánh giá** | `VDC` (Vận dụng cao) | **Khó về bài toán + vấn đề thực tiễn**, thường thuộc **Loại 1 (khó thời gian tính toán)** hoặc **Loại 2 (khó phương pháp sáng tạo)**: liên kết nhiều giai đoạn/định luật để kiểm định giới hạn an toàn, tối ưu chi phí–hiệu suất hoặc ra quyết định định lượng có ràng buộc chặt. |
| 6 | `create` | **Sáng tạo** | `VDC` (Vận dụng cao) | **Khó về bài toán + vấn đề thực tiễn**, chủ yếu thuộc **Loại 2 (khó phương pháp đòi hỏi sáng tạo)**: không giải được theo lối mòn công thức có sẵn; đòi hỏi tự mô hình hóa, đặt ẩn/chọn góc nhìn mới, phát hiện cấu trúc ẩn hoặc thiết kế phương án thỏa đồng thời nhiều ràng buộc định lượng. |

> **Quy chuẩn thiết kế mức `VD` và `VDC`:**
> - **Mức Vận dụng (`VD` — `apply` / `analyze`): Giấu công thức sau bài toán thực tế.** Tuyệt đối không gợi thẳng *"Áp dụng định luật X / dùng công thức Y"* trong đề; mô tả bối cảnh thực tế tự nhiên (đời sống, kỹ thuật, thực nghiệm, y sinh, kinh tế) để thí sinh tự phát hiện quy luật và gọi đúng công thức.
> - **Mức Vận dụng cao (`VDC` — `evaluate` / `create`): Khó về mặt bài toán + vấn đề thực tiễn**, phân rõ **2 loại** (ghi qua trường `vdc_type` trong `blueprint.json`):
>   1. **Loại 1 — Khó về mặt thời gian tính toán (`computational`):** bài toán thực tiễn liên kết nhiều chặng biến đổi, nhiều định luật/bước xử lý dữ liệu nối tiếp (ví dụ chuỗi quá trình nhiệt–khí, nhiều giai đoạn phản ứng có hiệu suất, tính toán qua bảng số liệu thực nghiệm nhiều bước), đòi hỏi tổ chức tính toán mạch lạc và kiểm soát sai số dưới áp lực thời gian.
>   2. **Loại 2 — Khó về mặt phương pháp / cách làm đòi hỏi sáng tạo (`creative_method`):** bài toán thực tiễn không thể giải bằng cách thay số hay áp công thức theo khuôn mẫu; đòi hỏi sáng tạo trong cách làm (tự dựng mô hình toán học/hàm mục tiêu, đặt ẩn phụ hoặc chọn hệ quy chiếu khéo, lập bất đẳng thức/tối ưu nhiều ràng buộc, phát hiện tính bất biến hoặc thiết kế phương án tối ưu mới).
> - Tránh biến câu `VDC` thành bài đánh đố lý thuyết hàn lâm tách rời thực tiễn (chỉ ra chứng minh thuần lý thuyết khi người dùng yêu cầu riêng).

## 2. Động từ hành động & Mẫu thiết kế theo môn

### Toán
- **`remember` (`NB`):** *Nhận diện, chỉ ra, đọc giá trị* — công thức nguyên hàm cơ bản, tọa độ vectơ pháp tuyến, giá trị cực trị nhìn từ bảng biến thiên.
- **`understand` (`TH`):** *Tính trực tiếp, biến đổi, giải thích điều kiện* — thế số tính đạo hàm/tích phân 1 bước, đổi cơ sở đơn giản, xác định điều kiện để ma trận khả nghịch hoặc biểu thức xác định.
- **`apply` (`VD`):** *Áp dụng, tính toán trong tình huống* — tính thể tích bồn chứa bằng tích phân, tính quãng đường chuyển động từ hàm vận tốc, tính khoảng cách/góc giữa hai đường ống trong hệ tọa độ Oxyz.
- **`analyze` (`VD`):** *Phân tích, so sánh, suy luận ngược* — đọc bảng dữ liệu biến thiên để xác định tham số thực nghiệm, phân tách thành phần phương sai/biến đổi tuyến tính trong bài toán chuyển trạng thái Markov, tìm điều kiện hình học để hai cấu kiện đạt khoảng cách cho trước.
- **`evaluate` (`VDC`):** *Tối ưu hóa, đánh giá, chọn phương án* — tìm kích thước/vị trí tối ưu để cực tiểu hóa chi phí vật liệu hoặc thời gian di chuyển có ràng buộc thực tế; kiểm định phương án thiết kế có thỏa ngưỡng kỹ thuật hay không.
- **`create` (`VDC`):** *Mô hình hóa, thiết lập mô hình* — xây dựng hàm số/hệ phương trình mô tả quỹ đạo, tốc độ lan truyền hoặc phân bổ nguồn lực từ mô tả thực tế nhiều ràng buộc rồi tính nghiệm tối ưu.

### Phân tích thống kê dữ liệu
- **`remember` (`NB`):** *Đọc bảng, xác định* — cỡ mẫu, giá trị trung bình/trung vị/mốt từ bảng tần số đơn giản, biến cố độc lập/xung khắc.
- **`understand` (`TH`):** *Diễn giải, tính chỉ số chuẩn* — giải thích ý nghĩa độ lệch chuẩn, hệ số tương quan, khoảng tin cậy; tính xác suất cơ bản từ bảng chéo $2\times 2$.
- **`apply` (`VD`):** *Tính trên bộ dữ liệu thực* — áp dụng công thức Bayes trong xét nghiệm y khoa/kiểm tra chất lượng sản phẩm, tính khoảng tin cậy hoặc sai số chuẩn từ kết quả khảo sát mẫu.
- **`analyze` (`VD`):** *Phân tích phân nhóm, so sánh biến động* — so sánh hai nhóm thực nghiệm dựa trên phương sai/tứ phân vị, phát hiện nghịch lý Simpson khi gộp nhóm dữ liệu, phân tích phần dư mô hình hồi quy tuyến tính.
- **`evaluate` (`VDC`):** *Kiểm định, đánh giá quyết định* — kết luận chấp nhận hay bác bỏ giả thuyết từ dữ liệu thực nghiệm ở mức ý nghĩa $\alpha$, đánh giá rủi ro/kỳ vọng lợi ích để chọn phương án sản xuất hoặc đầu tư.
- **`create` (`VDC`):** *Thiết kế phương án thu thập/mô hình hóa* — xác định cỡ mẫu tối thiểu đáp ứng đồng thời sai số biên và độ tin cậy cho chiến dịch khảo sát thực tế, hoặc xây dựng mô hình dự báo từ dữ liệu đa yếu tố.

### Vật lí
- **`remember` (`NB`):** *Nhận biết, nêu, đọc trực tiếp* — đơn vị SI, đại lượng đặc trưng của quá trình đẳng áp/đẳng tích, cấu tạo hạt nhân, giá trị biên độ/chu kỳ đọc trực tiếp từ đồ thị.
- **`understand` (`TH`):** *Chuyển đổi, tính trực tiếp 1 bước* — đổi nhiệt độ $^{\circ}\text{C} \leftrightarrow \text{K}$, tính công/nhiệt lượng trong một quá trình đơn, tính độ hụt khối hoặc chu kỳ bán rã cơ bản.
- **`apply` (`VD`):** *Vận dụng vào thiết bị/hiện tượng thực tế* — tính áp suất lốp xe khi nhiệt độ thay đổi, tính lượng nhiệt cần đun nước có hiệu suất bếp, tính độ phóng xạ còn lại của nguồn y tế sau thời gian $t$.
- **`analyze` (`VD`):** *Phân tích đồ thị/chu trình/số liệu đo* — đọc đồ thị chu trình $p\text{–}V$ hoặc $p\text{–}T$ để tính công tổng và hiệu suất chu trình, phân tích bảng số liệu thí nghiệm có sai số để suy ra hằng số vật lí.
- **`evaluate` (`VDC`):** *Đánh giá an toàn, tối ưu vận hành* — đánh giá bình khí/van an toàn có chịu được áp suất ở điều kiện vận hành thực tế không, so sánh hiệu suất hai động cơ nhiệt hoặc thời hạn sử dụng an toàn của đồng vị phóng xạ.
- **`create` (`VDC`):** *Thiết kế phương án đo/tính toán* — lập mô hình cân bằng nhiệt hoặc mạch đo gồm nhiều giai đoạn/tổn thất để xác định thông số thiết kế thỏa yêu cầu kỹ thuật cụ thể.

### Hóa học
- **`remember` (`NB`):** *Nhận diện, gọi tên, đọc tính chất* — số oxi hóa, nhóm chức, công thức phân tử, chiều dịch chuyển cân bằng cơ bản, nhận biết chất điện li.
- **`understand` (`TH`):** *Tính trực tiếp, viết biểu thức* — tính nồng độ mol/phần trăm, pH dung dịch đơn giản, tính $\Delta_r H^\circ$ từ nhiệt tạo thành chuẩn có sẵn.
- **`apply` (`VD`):** *Tính toán pha chế/chuẩn độ/hiệu suất* — tính khối lượng nguyên liệu cần dùng trong quy trình sản xuất có hiệu suất $H\%$, tính nồng độ dung dịch từ số liệu chuẩn độ thực tế.
- **`analyze` (`VD`):** *Phân tích hỗn hợp/số liệu thực nghiệm* — xác định thành phần mẫu quặng/hợp kim hoặc lượng chất dư–hết qua nhiều giai đoạn phản ứng, phân tích ảnh hưởng của nhiệt độ/áp suất lên hiệu suất tổng hợp.
- **`evaluate` (`VDC`):** *Đánh giá tiêu chuẩn môi trường/kinh tế* — đối chiếu nồng độ ion kim loại nặng hoặc chỉ số COD/BOD tính được với quy chuẩn cho phép, đánh giá phương án xử lý nước thải hoặc sản xuất tối ưu chi phí hóa chất.
- **`create` (`VDC`):** *Thiết lập quy trình định lượng* — tính toán thiết kế công thức pha trộn dung dịch đệm/hỗn hợp phân bón hoặc phối trộn nhiên liệu thỏa đồng thời nhiều ràng buộc về nồng độ, pH và nhiệt tỏa ra.

### Sinh học
- **`remember` (`NB`):** *Nhận biết, xác định* — thành phần cấu trúc ADN/ARN, quy luật di truyền cơ bản, bậc dinh dưỡng trong chuỗi thức ăn, giai đoạn chu kỳ tế bào.
- **`understand` (`TH`):** *Tính trực tiếp 1 bước* — tính chiều dài/số liên kết hiđrô của đoạn ADN, tính tỉ lệ kiểu hình của phép lai một tính trạng theo Mendel.
- **`apply` (`VD`):** *Tính toán di truyền/quần thể thực tế* — áp dụng cân bằng Hardy–Weinberg tính tần số người mang gen bệnh thể dị hợp trong cộng đồng, tính hiệu suất sinh thái qua các bậc dinh dưỡng.
- **`analyze` (`VD`):** *Phân tích phả hệ/dữ liệu thực nghiệm* — đọc sơ đồ phả hệ gia đình để xác định quy luật di truyền và kiểu gen từng cá thể, phân tích bảng số liệu tốc độ quang hợp/hô hấp theo cường độ ánh sáng và nồng độ $\text{CO}_2$.
- **`evaluate` (`VDC`):** *Đánh giá xác suất/rủi ro sinh học* — tính xác suất sinh con mang đồng thời hai tính trạng từ phả hệ thực tế có thông tin điều kiện để tư vấn di truyền, đánh giá khả năng phục hồi quần thể sinh vật dưới tác động khai thác.
- **`create` (`VDC`):** *Thiết kế phương án lai/quản lý sinh thái* — lập sơ đồ lai chọn giống đạt tỉ lệ dòng thuần mục tiêu sau số thế hệ tối thiểu hoặc mô hình hóa cân bằng năng lượng/sinh khối cho hệ sinh thái nuôi trồng khép kín.

## 3. Khung phân bố Bloom mặc định (Default Presets)

Khi người dùng chưa chỉ định tỷ lệ phân bố cụ thể, chọn khung mặc định phù hợp với `profile` và nêu rõ trong ma trận:

### A. Đề luyện theo chương/mục (`profile: "practice"`)
- `NB` (`remember`): **~20%**
- `TH` (`understand`): **~30%**
- `VD` (`apply` ~25% + `analyze` ~15%): **~40%**
- `VDC` (`evaluate` / `create`): **~10%**

*(Nếu phạm vi chỉ là một mục ngắn 4–6 câu khởi động, có thể giản lược `VDC` xuống 0–1 câu và giữ trục chính ở `NB`–`TH`–`VD`.)*

### B. Đề mô phỏng Toán tốt nghiệp THPT 2025 (`profile: "thpt-math"` — 22 câu)
- **Phần I — Trắc nghiệm nhiều lựa chọn (12 câu):** ~6 `NB` (`remember`), ~4 `TH` (`understand`), ~2 `VD` (`apply`).
- **Phần II — Trắc nghiệm đúng/sai (4 câu × 4 ý = 16 ý):** mỗi câu tăng dần độ khó theo 4 ý `a) → b) → c) → d)`:
  - `a)`: `remember` hoặc `understand` (`NB`/`TH`)
  - `b)`: `understand` hoặc `apply` (`TH`/`VD`)
  - `c)`: `apply` hoặc `analyze` (`VD`)
  - `d)`: `analyze`, `evaluate` hoặc `create` (`VD`/`VDC`)
  - Tránh để ý sau phụ thuộc kết quả tính sai/đúng của ý trước; ưu tiên gắn bối cảnh thực tiễn hoặc bảng số liệu/đồ thị.
- **Phần III — Trắc nghiệm trả lời ngắn (6 câu):** ~3 `VD` (`apply`/`analyze`) và ~3 `VDC` (`evaluate`/`create`), ưu tiên tối đa bài toán thực tiễn có bối cảnh rõ ràng và đáp số định lượng cụ thể.

## 4. Liên kết Phương án nhiễu với Bậc Bloom

Áp dụng cùng quy trình **Giải trước – Gây nhiễu quá trình giải** trong [question-standard.md](question-standard.md), chọn loại lỗi nhận thức tương ứng bậc Bloom của câu:

- **Bậc `remember` / `understand` (`NB` / `TH`):** nhiễu nhầm ký hiệu, đảo công thức/định nghĩa, sai dấu, nhầm đơn vị chuẩn hoặc quên điều kiện xác định.
- **Bậc `apply` (`VD`):** nhiễu dừng ở kết quả trung gian, quên đổi đơn vị thực tế (phút → giây, $\text{cm} \to \text{m}$, $\% \to$ thập phân), quên hệ số/hiệu suất/chuẩn hóa, bỏ một thành phần công thức.
- **Bậc `analyze` / `evaluate` / `create` (`VD` / `VDC`):** nhiễu bỏ qua điều kiện biên thực tế, nhầm chất dư/chất hết, nhầm mẫu số xác suất có điều kiện, chọn cực trị địa phương thay vì cực trị trên miền ràng buộc thực tế, hoặc trả lời nhầm đại lượng được hỏi.

## 5. Cổng kiểm định độ khớp Bloom (Bloom Alignment Gate)

Trước khi chốt `exam.json` và chạy `export_exam.py`, kiểm tra 5 tiêu chí sau trên mọi câu hỏi:

1. **Không lạm phát bậc Bloom:** Nếu câu gắn nhãn `analyze`/`evaluate` nhưng lời giải thực tế chỉ là thay số trực tiếp 1 bước → hạ nhãn về `understand`/`apply` hoặc nâng cấu trúc bài toán.
2. **Đúng quy chuẩn `VD` (giấu công thức) và `VDC` (2 loại: bài toán khó + vấn đề thực tiễn):**
   - Câu `VD` (`apply`/`analyze`) đã giấu tên công thức/định luật sau bối cảnh thực tế, không lộ gợi ý trực tiếp.
   - Mọi câu `VDC` (`evaluate`/`create`) đều có bối cảnh thực tiễn (`context`) và phân loại rõ `vdc_type` (`computational` — khó thời gian tính toán nhiều chặng, hoặc `creative_method` — khó phương pháp đòi hỏi sáng tạo), đảm bảo kết hợp cả độ khó bài toán và vấn đề thực tiễn.
3. **Khớp ma trận `blueprint.json`:** Tổng số câu, từng phần và phân bố 6 bậc Bloom / 4 mức VN đều pass `tools/validate_blueprint.py`.
4. **Tiến cấp hợp lý ở `true_false`:** 4 ý `a) → b) → c) → d)` có bậc Bloom không giảm dần đột ngột và độc lập về mặt kiểm chứng.
5. **Tách sạch nhãn khỏi đề thi thật:** Mặc định không in nhãn Bloom trên PDF phát thí sinh (`show_bloom_tags: false`); chỉ bật khi người dùng yêu cầu bản tự luyện có nhãn.
