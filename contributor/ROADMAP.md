# Hướng nghiên cứu, Kiến trúc Mục tiêu & Lộ trình Đóng góp (`build-math-test`)

Tài liệu này xác định **Domain**, **Aim**, **14 công trình nghiên cứu nền tảng (2023–2026)** và **lộ trình phát triển 3 giai đoạn** của [`build-math-test`](../README.md), giúp người đóng góp nắm rõ các hướng cải tiến chất lượng đề thi Toán–STEM và chọn hạng mục phù hợp để mở Pull Request.

**Ngôn ngữ / Language:** [Tiếng Việt](#phần-1--xác-định-domain--aim-của-build-math-test) · [English Summary](#english-contributor-roadmap-summary)

---

## Phần 1 — Xác định Domain & Aim của `build-math-test`

### 1. Domain (Lĩnh vực bài toán)

`build-math-test` nằm tại giao điểm của **4 mảng kỹ thuật và sư phạm**:

1. **Sinh câu hỏi & đề kiểm tra tự động cho Toán – STEM (*Automatic Item / Question Generation — AIG/AQG*):** Tạo câu hỏi trắc nghiệm nhiều lựa chọn (`choice`), đúng/sai nhiều ý (`true_false`), trả lời ngắn (`short`) và tự luận (`written`), ưu tiên bài toán thao tác tính toán cụ thể (80–90% khi tài liệu nguồn hỗ trợ).
2. **Soạn đề bám chặt tài liệu nguồn & chuẩn chương trình Việt Nam (*Curriculum- & Source-Grounded Assessment Authoring*):** Trích xuất phạm vi từ PDF/DOCX/PPTX, ánh xạ chuẩn đầu ra theo từng môn (`Toán`, `Lập trình`, `Phân tích thống kê dữ liệu`, `Cơ sở dữ liệu` trong [domain-design.md](../practice-exam-builder/references/domain-design.md)) và hỗ trợ cấu trúc đề Toán tốt nghiệp THPT từ năm 2025 của Bộ GD&ĐT (`12` câu nhiều lựa chọn + `4` câu đúng/sai + `6` câu trả lời ngắn, 90 phút).
3. **Xuất bản tài liệu kiểm tra xác định (*Deterministic Educational Document Publishing*):** Biên dịch dữ liệu cấu trúc ([exam.schema.json](../references/exam.schema.json)) sang Word OOXML với công thức toán học OMML bản địa ([math_omml.py](../tools/math_omml.py)), dàn trang A4 chuẩn in (tab stops 4 cột / 2×2, khóa bảng `cantSplit` / `tblHeader`, chèn ảnh và mã đề) và hậu kiểm PDF ([export_exam.py](../tools/export_exam.py)).
4. **Kỹ nghệ Agent Skill (*Agent Skills Engineering*):** Đóng gói quy trình sư phạm + công cụ cục bộ thành skill tái sử dụng cho nhiều AI coding agent ([SKILL.md](../SKILL.md), [practice-exam-builder/SKILL.md](../practice-exam-builder/SKILL.md), [openai.yaml](../practice-exam-builder/agents/openai.yaml)).

### 2. Aim (Mục tiêu cốt lõi)

Biến tài liệu học tập thô (giáo trình PDF, slide PPTX, bài giảng DOCX) thành bộ đề luyện tập hoặc đề mô phỏng **đạt chuẩn in ấn A4, bám chặt phạm vi nguồn, kiểm chứng được tính đúng toán học, có phương án nhiễu chẩn đoán lỗi sai thực tế, và tách biệt hoàn toàn bản phát thí sinh với tệp đáp án – lời giải – đối chiếu trang nguồn**.

### 3. Phân biệt vị thế với `vietnamese-docs-style`

| Tiêu chí | `vietnamese-docs-style` | `build-math-test` |
| --- | --- | --- |
| **Bài toán lõi** | Thể thức, quy chuẩn trình bày & chỉnh sửa bố cục `.docx` tiếng Việt tổng quát (NĐ 30/2020, Đảng HD 05, VBQPPL, học thuật, biên bản) | Soạn thảo, kiểm chứng và xuất bản **đề kiểm tra Toán – STEM** bám tài liệu nguồn |
| **Quan hệ kỹ thuật** | Cung cấp module biên dịch công thức `math_omml.py` (MIT) | Tái sử dụng `math_omml.py` làm engine công thức, tập trung phát triển lớp **sư phạm + kiểm chứng toán học + dàn trang đề thi** |
| **Đích tối ưu** | Tuân thủ thể thức, bảo toàn XML (`xml_ntpr = 1.0`), không sai lỗi trình bày | Tính đúng toán học, giá trị chẩn đoán của phương án nhiễu, độ bám phạm vi nguồn và khả năng in/phát đề sạch |

### 4. Phân tích khoảng trống chất lượng hiện tại (Gap Analysis)

Qua rà soát mã nguồn hiện tại, dự án đã có **lớp xuất bản PDF/DOCX/OMML gọn và ổn định** (`14/14` unittest pass), nhưng phần **chất lượng nội dung đề & kiểm định tự động** còn 5 khoảng trống lớn mà cộng đồng có thể tập trung đóng góp:

1. **Chưa có xác minh toán học bằng code/CAS:** Việc kiểm tra đáp án hiện chỉ dựa vào chỉ dẫn prompt *"Giải độc lập từng câu"* trong [practice-exam-builder/SKILL.md](../practice-exam-builder/SKILL.md), chưa có bộ kiểm chứng ký hiệu (`SymPy`) hay kiểm tra tính duy nhất của đáp án đúng.
2. **Chưa có quy trình sinh & xếp hạng phương án nhiễu có cấu trúc:** Dù [question-standard.md](../practice-exam-builder/references/question-standard.md) đã có ý tưởng dùng lỗi thực tế làm nhiễu, quy trình hiện tại chưa bắt buộc agent tạo nhiễu từ *lỗi nhận thức tường minh* (`error -> compute distractor -> tag misconception`) hoặc lọc ứng viên nhiễu trùng lặp/vô lý.
3. **Chưa có ma trận đặc tả (*Specification Matrix*) và kiểm định đề hợp lệ (*Well-posedness*):** Chưa có tệp `blueprint` phân bổ chủ đề × mức độ nhận thức (Bloom / 4 mức Bộ GD&ĐT: Nhận biết – Thông hiểu – Vận dụng – Vận dụng cao) và chưa tự động phát hiện đề thiếu giả thiết/mâu thuẫn.
4. **Chưa có sinh hình vẽ toán học, trộn đa mã đề đẳng cấu và thang chấm lồi THPT 2025:** `export_exam.py` hỗ trợ chèn `image` có sẵn nhưng chưa tự sinh đồ thị/hình học; chưa có bộ tách `1 nguồn master -> nhiều mã đề (0101–0104) + nhiều bộ đáp án`; chưa có bộ sinh rubric thang điểm lồi (`0,1 / 0,25 / 0,5 / 1,0`) cho Phần II Đúng/Sai THPT 2025.
5. **Chưa có Eval Harness & CI tự động:** Chưa có GitHub Actions và chưa có bộ benchmark đo lường định lượng (so sánh `No Skill` vs `Prompt-Only` vs `Full Skill + Verifier`).

---

## Phần 2 — Tổng hợp 14 Bài báo Nghiên cứu Nền tảng (2023–2026)

Các bài báo dưới đây được chọn lọc theo **6 trụ cột** cải thiện trực tiếp chất lượng đề thi và năng lực Agent Skill của `build-math-test`.

### Trụ cột 1 — Phương án nhiễu dựa trên lỗi sai nhận thức (*Misconception-Driven Distractors*)

| # | Công trình & Nguồn | Phát hiện cốt lõi | Hướng áp dụng vào `build-math-test` |
| :-: | --- | --- | --- |
| 1 | **Exploring Automated Distractor Generation for Math Multiple-choice Questions via Large Language Models** — Feng et al. (*Findings of NAACL 2024*, [arXiv:2404.02124](https://arxiv.org/abs/2404.02124)) | LLM rất giỏi tạo số "nhìn giống đáp án đúng" nhưng **kém tự nhiên trong việc dự đoán lỗi nhận thức thật của học sinh** nếu không được neo vào lời giải đúng và danh mục lỗi. | Bắt buộc bước giải đúng hoàn chỉnh **trước** khi tạo phương án nhiễu; bổ sung bảng phân loại lỗi phổ biến theo từng chủ đề vào `question-standard.md`. |
| 2 | **Improving Automated Distractor Generation for Math Multiple-choice Questions with Overgenerate-and-rank** — Scarlatos et al. (*NAACL BEA 2024*, [arXiv:2405.05144](https://arxiv.org/abs/2405.05144)) | Pipeline **sinh dư 6–10 ứng viên nhiễu rồi xếp hạng/lọc** chọn ra 3 phương án sát lỗi học sinh nhất vượt trội so với sinh một lần đúng 3 nhiễu. | Cập nhật workflow `practice-exam-builder`: với mỗi câu `choice`, yêu cầu agent tạo 5–6 ứng viên lỗi khác nhau, loại phương án trùng giá trị hoặc quá lộ liễu, giữ 3 nhiễu tốt nhất. |
| 3 | **DiVERT: Distractor Generation with Variational Errors Represented as Text for Math Multiple-Choice Questions** — Fernandez et al. (*EMNLP 2024*, [arXiv:2406.19356](https://arxiv.org/abs/2406.19356)) | Biểu diễn tường minh **lỗi sai dạng văn bản** trước rồi mới tính ra giá trị nhiễu giúp mô hình 7B vượt cả GPT-4o về chất lượng chẩn đoán. | Áp dụng quy tắc **Error-First**: trong tệp đáp án (`dap-an-*.md`), mỗi phương án nhiễu A/B/C/D phải đi kèm mô tả lỗi sai tương ứng (ví dụ: *"Quên chia $\sqrt{6}$, dùng bình phương chuẩn"*). |

### Trụ cột 2 — Xác minh toán học thần kinh–ký hiệu & kiểm định đề hợp lệ (*Neuro-Symbolic & Well-Posedness*)

| # | Công trình & Nguồn | Phát hiện cốt lõi | Hướng áp dụng vào `build-math-test` |
| :-: | --- | --- | --- |
| 4 | **Let's Verify Math Questions Step by Step** (*MathQ-Verify / ValiMath*, 2025, [arXiv:2505.13903](https://arxiv.org/abs/2505.13903)) | Không chỉ kiểm tra *lời giải*, cần phân rã **chính đề bài** thành các giả thiết nguyên tử để phát hiện đề thiếu dữ kiện, tự mâu thuẫn hoặc vô nghiệm trước khi phát hành. | Xây bước *Question Well-Posedness Check* trong `tools/verify_exam.py` và checklist kiểm định của `practice-exam-builder`. |
| 5 | **MATH-VF: Step-Wise Formal Verification for LLM-Based Mathematical Problem Solving** — Zhou et al. (May 2025, [arXiv:2505.20869](https://arxiv.org/abs/2505.20869)) | Kiến trúc **Formalizer + Critic** dịch từng bước giải tự nhiên sang biểu thức hình thức và dùng CAS/SMT kiểm chứng từng nút để chỉ ra đúng bước sai. | Dùng cho các câu Tự luận / Đáp án chi tiết: kiểm tra tính nhất quán giữa bước thế số và kết quả cuối trong `dap-an-*.md`. |
| 6 | **SymCode: A Neurosymbolic Approach to Mathematical Reasoning via Verifiable Code Generation** — Bagheri Nezhad et al. (Oct 2025, [arXiv:2510.25975](https://arxiv.org/abs/2510.25975)) | Thay vì giải toán bằng văn xuôi dễ ảo giác, ép LLM **sinh mã Python + SymPy tự chạy** trong sandbox cùng vòng tự sửa lỗi để có đáp án chính xác tuyệt đối. | Triển khai `tools/verify_exam.py`: cho phép gắn biểu thức/script kiểm chứng SymPy vào metadata câu hỏi (trong file master) để tự động tính lại đáp án, kiểm tra 4 phương án A/B/C/D không trùng giá trị và đúng duy nhất 1 đáp án. |

### Trụ cột 3 — Biến thể tham số hóa & chống trùng lặp giữa các mã đề (*Symbolic Templates*)

| # | Công trình & Nguồn | Phát hiện cốt lõi | Hướng áp dụng vào `build-math-test` |
| :-: | --- | --- | --- |
| 7 | **GSM-Symbolic: Understanding the Limitations of Mathematical Reasoning in Large Language Models** — Apple Research (Oct 2024, [arXiv:2410.05229](https://arxiv.org/abs/2410.05229)) | Biểu diễn bài toán dưới dạng **khung ký hiệu (*symbolic template*)** rồi gán tham số số học giúp sinh nhiều biến thể đẳng cấu mà không thay đổi cấu trúc suy luận. | Là nền tảng để phát triển tính năng **trộn & sinh nhiều mã đề (`0101`–`0104`)** cùng độ khó từ một khung câu hỏi đã kiểm chứng bằng SymPy, đồng thời tránh làm biến số xấu (căn lẻ, mẫu bằng 0). |

### Trụ cột 4 — Phân tầng nhận thức Bloom & kiểm duyệt chất lượng câu hỏi tự động (*AIG & AIE*)

| # | Công trình & Nguồn | Phát hiện cốt lõi | Hướng áp dụng vào `build-math-test` |
| :-: | --- | --- | --- |
| 8 | **Automated Educational Question Generation at Different Bloom's Skill Levels using Large Language Models: Strategies and Evaluation** (Aug 2024, [arXiv:2408.04394](https://arxiv.org/abs/2408.04394)) | Gắn tường minh cấp độ Bloom vào prompt và đánh giá riêng theo từng tầng nhận thức giúp đề phân hóa rõ từ nhớ/hiểu đến vận dụng/phân tích. | Chuẩn hóa 4 mức độ trong ma trận nội bộ: `NB` (Nhận biết), `TH` (Thông hiểu), `VD` (Vận dụng), `VDC` (Vận dụng cao) tương thích cả THPT và đại học. |
| 9 | **How Teachers Can Use Large Language Models and Bloom's Taxonomy to Create Educational Quizzes** (Jan 2024, [arXiv:2401.05914](https://arxiv.org/abs/2401.05914)) | Quy trình thực hành cho giáo viên kiểm soát độ phủ chương trình và phối hợp người-máy khi duyệt quiz theo Bloom. | Củng cố phần phỏng vấn phạm vi & ma trận xác nhận trước khi xuất đề của `practice-exam-builder`. |
| 10 | **Automated item evaluation: Predicting item acceptance and rejection using LLM-generated critiques** (Aug 2026, [arXiv:2608.06609](https://arxiv.org/abs/2608.06609)) | Kết hợp tự phê bình có cấu trúc (*LLM critiques*) để dự đoán câu hỏi nào nên **Accept / Reject** trước khi đưa vào sử dụng thực tế, giảm mạnh gánh nặng duyệt tay. | Thiết kế cổng kiểm duyệt **AIE Gate** (kiểm tra tính rõ ràng đề bài, sự đầy đủ giả thiết, phân biệt nhiễu, bám nguồn) trước bước gọi `export_exam.py`. |

### Trụ cột 5 — Đặc thù Kỳ thi Toán THPT Việt Nam 2025 (*Curriculum & Convex Scoring*)

| # | Công trình & Nguồn | Phát hiện cốt lõi | Hướng áp dụng vào `build-math-test` |
| :-: | --- | --- | --- |
| 11 | **VNHSGE: VietNamese High School Graduation Examination Dataset for Large Language Models** — Dao et al. (May 2023, [arXiv:2305.12199](https://arxiv.org/abs/2305.12199)) & phân tích Toán theo mức độ ([arXiv:2306.06331](https://arxiv.org/abs/2306.06331)) | LLM đạt độ chính xác cao ở câu Nhận biết (~83%) nhưng **rớt mạnh xuống ~10% ở câu Vận dụng cao**, đặc biệt với hình học không gian, tọa độ Oxyz và bài toán tham số. | Khi soạn đề `thpt-math` có câu VD/VDC hoặc hình học không gian/Oxyz, bắt buộc kiểm chứng bằng SymPy hoặc hình vẽ minh họa thay vì tin vào suy luận văn bản thuần túy của LLM. |
| 12 | **V-Math: An Agentic Approach to the Vietnamese National High School Graduation Mathematics Exams** — Nguyen et al. (Sep 2025, [arXiv:2509.12251](https://arxiv.org/abs/2509.12251)) | Hệ thống agentic cho kỳ thi Toán THPT Việt Nam nhấn mạnh **sinh câu hỏi điều kiện hóa theo ma trận đặc tả (*specification-matrix-conditioned generation*)** kết hợp bộ giải từng bước. | Thiết kế schema `blueprint.json` làm bước đầu vào tùy chọn trước `exam.json` để ép AI phân bổ đúng số câu theo chủ đề × mức độ THPT 2025. |
| 13 | **THPT-Ladder: Measuring the Partial-Credit Gap: A Strict Benchmark on Vietnam's 2025 Convex Marking Scheme** (Aug 2026, [arXiv:2608.18336](https://arxiv.org/abs/2608.18336)) | Đánh giá sát cơ chế **chấm điểm lồi Phần II (Đúng/Sai)** từ năm 2025 (`1 ý = 0,1 đ`; `2 ý = 0,25 đ`; `3 ý = 0,5 đ`; `4 ý = 1,0 đ`): chỉ cần sai 1 ý sẽ mất 50% số điểm câu đó. | Nâng cấp `practice-exam-builder` khi ra câu `true_false` theo chuẩn `thpt-math`: 4 ý `a) -> d)` phải tăng dần hợp lý (từ kiểm tra tính chất trực tiếp ở ý `a)` đến tổng hợp/tham số ở ý `d)`), tránh ý phụ thuộc nhau, và in rõ bảng thang điểm lồi vào đáp án. |

### Trụ cột 6 — Sinh hình vẽ toán học & Đo lường hiệu quả Agent Skill

| # | Công trình & Nguồn | Phát hiện cốt lõi | Hướng áp dụng vào `build-math-test` |
| :-: | --- | --- | --- |
| 14 | **DeTikZify: Synthesizing Graphics Programs for Scientific Figures and Sketches with TikZ** (May 2024, [arXiv:2405.15306](https://arxiv.org/abs/2405.15306)) & **SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks** (Feb 2026, [arXiv:2602.12670](https://arxiv.org/abs/2602.12670)) | *DeTikZify* chứng minh hướng tổng hợp hình khoa học bằng mã nguồn (TikZ / Python) chính xác hơn sinh ảnh pixel thô; *SkillsBench* chuẩn hóa cách đo tác động thực tế của Agent Skill trên tác vụ đầu cuối. | (1) Dùng Python (`matplotlib`/`sympy`) hoặc TikZ render PNG 300 DPI cho đồ thị hàm số, bảng biến thiên, hình học phẳng/Oxyz để gắn vào trường `image`; (2) Xây bộ `evals/` 3 nhánh (`Arm 0 No Skill` vs `Arm 1 Standards Only` vs `Arm 2 Full Skill + Verifier`). |

---

## Phần 3 — Lộ trình Phát triển Đề xuất cho `build-math-test`

### Kiến trúc mục tiêu (*End-to-End Pipeline*)

```mermaid
flowchart LR
    Src["Tài liệu nguồn (PDF / DOCX / PPTX)"] --> BP["Ma trận đặc tả (Blueprint: Chủ đề × NB/TH/VD/VDC)"]
    BP --> Author["Soạn đề Master (Lời giải + Nhiễu theo lỗi sai + Nguồn)"]
    Author --> Verify["Kiểm định (Schema + SymPy Solver + MathQ-Verify + AIE Gate)"]
    Verify -->|"Đạt chuẩn"| Split["Tách & Trộn mã đề (0101–0104) + Render Hình vẽ (PNG)"]
    Verify -->|"Lỗi toán học / Đề mơ hồ"| Author
    Split --> Student["Đề thi A4 OMML/PDF (export_exam.py) + --preview PNG"]
    Split --> Key["Đáp án & Rubric chấm điểm + Tag lỗi sai + Đối chiếu trang"]
```

### Giai đoạn 1 — Ngắn hạn: Chuẩn hóa Repo & Chốt độ tin cậy Toán học (`v0.2`)

- **Chuẩn hóa hạ tầng repo & CI:**
  - Bổ sung tệp `LICENSE` ở thư mục gốc, `AGENTS.md`, `llms.txt`, `pyproject.toml` (đóng gói CLI thống nhất) và GitHub Actions CI tự động chạy `unittest` trên Windows/Ubuntu.
- **Xây công cụ `tools/verify_exam.py` (theo *SymCode* & *MathQ-Verify*):**
  - Kiểm tra đầy đủ JSON Schema ([exam.schema.json](../references/exam.schema.json)), cú pháp LaTeX nghiêm ngặt qua `math_omml.py`, phát hiện trùng lặp câu hỏi/phương án, và cho phép chạy kiểm chứng Python/SymPy cô lập để bảo đảm `choice` có đúng 1 đáp án đúng và không có 2 phương án tương đương nhau.
- **Nâng cấp `practice-exam-builder/SKILL.md`:**
  - Bắt buộc quy trình tạo nhiễu **Error-First** (*DiVERT* + *Overgenerate-and-Rank*): giải trước -> liệt kê 5–6 lỗi thực tế -> chọn 3 nhiễu tốt nhất -> ghi lý do bẫy vào file đáp án.
  - Chuẩn hóa rubric **thang điểm lồi Phần II** (`0,1 / 0,25 / 0,5 / 1,0`) và quy tắc phân tầng độ khó `a) -> d)` cho profile `thpt-math` (*THPT-Ladder*).

### Giai đoạn 2 — Trung hạn: Một nguồn Master, Ma trận Đặc tả, Trộn Mã đề & Hình vẽ (`v0.3`)

- **Định dạng `exam-master.json` & bộ tách đề/đáp án tự động:**
  - Giải quyết tình trạng sửa tay dễ lệch pha giữa `de-*.json` và `dap-an-*.md`: lưu đề, đáp án đúng, lời giải, nhãn lỗi sai từng phương án, mức Bloom và vị trí trang nguồn trong một tệp chuẩn `exam-master.json`; CLI tự sinh đồng bộ bộ đề phát thí sinh (đã lược bỏ sạch đáp án) và tệp đáp án Markdown/PDF.
- **Hỗ trợ `blueprint.json` & trộn nhiều mã đề đẳng cấu:**
  - Sinh đề điều kiện hóa theo ma trận đặc tả (*V-Math*); trộn thứ tự câu, hoán vị A/B/C/D hoặc sinh biến thể số học từ template (*GSM-Symbolic*) để xuất một lần bộ 4 mã đề (`0101`–`0104`) kèm bảng đáp án tổng hợp cho giáo viên.
- **Công cụ sinh hình vẽ & đồ thị `tools/render_figure.py`:**
  - Render đồ thị hàm số, bảng biến thiên, miền nghiệm, hình học phẳng/Oxyz và biểu đồ thống kê bằng Python (`matplotlib` / `numpy`) ở 300 DPI với font Times New Roman đồng bộ, lưu cạnh JSON và gắn trực tiếp qua trường `image`.

### Giai đoạn 3 — Dài hạn: Eval Harness 3 Nhánh & Phân phối Cộng đồng (`v0.4+`)

- **Bộ benchmark độc lập `evals/` (theo *SkillsBench*):**
  - Đánh giá 3 nhánh cô lập (`Arm 0: No Skill`, `Arm 1: Prompt/Pedagogy Only`, `Arm 2: Full Skill + verify_exam + export_exam`) trên tập tài liệu kiểm thử gồm giáo trình đại học (`MAI391`, Giải tích, Xác suất Thống kê, CSDL) và chuyên đề Toán THPT 2025.
  - Đo 4 chỉ số cốt lõi:
    1. *Mathematical Soundness Rate* (tỷ lệ câu đủ giả thiết & đáp án đúng qua kiểm chứng CAS/chuyên gia).
    2. *Misconception Distractor Ratio* (tỷ lệ phương án nhiễu gắn với lỗi sai thật thay vì nhiễu ngẫu nhiên).
    3. *Source Grounding & Separation* (không vượt phạm vi nguồn, không rò đáp án sang bản thí sinh).
    4. *Print Layout Pass Rate* (PDF A4 không mất công thức, không gãy bảng/câu).
- **Đóng gói & phát hành:** Tạo GitHub Releases kèm file ZIP đóng gói skill + hỗ trợ cài đặt qua `npx skills add Gokigenzo/build-math-test`.

---

## English Contributor Roadmap Summary

`build-math-test` sits at the intersection of **STEM Automatic Item Generation**, **source-grounded curriculum authoring** (Vietnam's 2025 MOET High School Graduation Math exam & university STEM courses), **deterministic OMML/A4 PDF publishing**, and **Agent Skills**.

Contributors looking to improve item quality and automation can pick from three priority tracks:

1. **Phase 1 — Reliability & Verification (`v0.2`):** Add a root `LICENSE`, `AGENTS.md`, `llms.txt`, `pyproject.toml`, and GitHub Actions CI; build `tools/verify_exam.py` (schema + strict LaTeX + sandboxed SymPy verification inspired by *SymCode* and *MathQ-Verify*); and enforce error-first distractor tagging (*DiVERT*, *Overgenerate-and-Rank*) plus Vietnam's 2025 convex Part II scoring rubric (*THPT-Ladder*) in `practice-exam-builder`.
2. **Phase 2 — Master Source, Blueprints, Multi-Code Shuffling & Figures (`v0.3`):** Introduce a unified `exam-master.json` that deterministically emits both student-only exam PDFs and separate solution/rubric keys; add `blueprint.json` specification-matrix conditioning (*V-Math*) and parametric multi-code shuffling (*GSM-Symbolic*); and add `tools/render_figure.py` (*DeTikZify*-style programmatic 300 DPI plots/geometry) feeding `image`.
3. **Phase 3 — 3-Arm Evaluation Harness & Distribution (`v0.4+`):** Build an isolated 3-arm benchmark in `evals/` (*SkillsBench*-style) measuring *Mathematical Soundness*, *Misconception Distractor Quality*, *Source Grounding*, and *Print Layout Pass Rate*, followed by packaged GitHub Releases.

Please open an issue on [GitHub Issues](https://github.com/Gokigenzo/build-math-test/issues) to coordinate before starting large features.
