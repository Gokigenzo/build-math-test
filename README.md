# build-math-test

Khi yêu cầu AI Agent tạo đề thi hoặc đề ôn luyện cho các môn nặng về tính toán (Toán, Vật lí, Hóa học, Thống kê, Lập trình, Cơ sở dữ liệu…), kết quả mặc định thường rơi vào **lý thuyết thuần túy** — hỏi định nghĩa, phát biểu công thức hay nhận diện khái niệm suông — thay vì buộc người học **áp dụng trực tiếp các công thức toán học vào bài toán có số liệu thực tế**. **`build-math-test`** là bộ Agent Skill (`build-math-test` + `practice-exam-builder`) kết hợp công cụ Python cục bộ ([`tools/export_exam.py`](tools/export_exam.py), [`tools/math_typst.py`](tools/math_typst.py), [`tools/validate_blueprint.py`](tools/validate_blueprint.py)) giúp AI Agent đọc giáo trình/slide (PDF, DOCX, PPTX), lập ma trận đặc tả Bloom, ưu tiên sinh **80–90% câu hỏi tính toán có số liệu cụ thể**, giải độc lập để kiểm chứng đáp án, và biên dịch JSON UTF-8 trực tiếp thành **PDF A4 sẵn sàng in bằng Typst nhúng (`typst-py`)** (không cần Word hay LibreOffice) kèm tệp đáp án, lời giải và đối chiếu trang tài liệu tách riêng.

*Most AI agents default to pure theory and rote definitions when asked to generate math or STEM practice tests, instead of testing whether students can apply formulas to concrete numerical problems. **`build-math-test`** pairs structured Agent Skills with a deterministic offline Python + embedded Typst pipeline (`typst-py`) to turn textbooks and slides into Bloom-aligned blueprints, calculation-first exam JSON (80–90% applied numerical tasks), print-ready A4 PDFs, and separate answer keys with textbook page traceability.*

[![Tests](https://img.shields.io/badge/tests-18%2F18%20unittest%20passing-brightgreen)](#cài-đặt--môi-trường-phát-triển-cho-người-đóng-góp)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](tools/requirements.txt)
[![Platforms](https://img.shields.io/badge/platforms-Windows%20%7C%20macOS%20%7C%20Linux-informational)](#cài-đặt--hướng-dẫn-sử-dụng-cho-người-dùng-cuối)
[![Profiles](https://img.shields.io/badge/profiles-practice%20%7C%20thpt--math-6f42c1)](#các-profile-và-định-dạng-câu-hỏi)
[![PDF Engine](https://img.shields.io/badge/PDF%20engine-Typst%20(typst--py)-239dad.svg)](tools/math_typst.py)
[![AI Agents](https://img.shields.io/badge/agents-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Gemini%20CLI-6f42c1)](#tích-hợp-với-ai-agent)

**Ngôn ngữ / Language:** [Tiếng Việt](#tiếng-việt) | [English](#english)

---

# Tiếng Việt

## Kiến trúc & Luồng hoạt động

`build-math-test` đóng vai trò lớp điều phối sư phạm và biên dịch in ấn nằm giữa **tài liệu nguồn + AI Agent** với **đề thi A4 hoàn chỉnh**:

```mermaid
flowchart LR
    A["Tài liệu nguồn (PDF / DOCX / PPTX)"] --> B["AI Agent + Skill build-math-test"]
    B --> C["1. Lập ma trận Bloom (blueprint.json)"]
    C --> D["validate_blueprint.py (Kiểm tra tỉ lệ tính toán)"]
    B --> E["2. Soạn đề tính toán 80-90% (exam.json)"]
    D --> E
    E --> F["math_typst.py + export_exam.py (Typst nhúng)"]
    F --> G["Đề thi PDF A4 chuẩn in + Ảnh PNG hậu kiểm"]
    B --> H["Đáp án, lời giải & đối chiếu trang (.md)"]
```

- **Lớp 1 — Soạn đề bám nguồn & ưu tiên tính toán:** [`SKILL.md`](SKILL.md), [`practice-exam-builder/SKILL.md`](practice-exam-builder/SKILL.md), [`bloom-taxonomy.md`](practice-exam-builder/references/bloom-taxonomy.md), [`domain-design.md`](practice-exam-builder/references/domain-design.md) và [`question-standard.md`](practice-exam-builder/references/question-standard.md) ép AI đọc đúng phạm vi chương/trang, xây bài toán có dữ kiện số liệu cụ thể, tạo phương án nhiễu từ lỗi tính toán thật và tách biệt hoàn toàn đề thi với đáp án.
- **Lớp 2 — Xác thực & Biên dịch PDF cục bộ:** [`validate_blueprint.py`](tools/validate_blueprint.py), [`math_typst.py`](tools/math_typst.py) và [`export_exam.py`](tools/export_exam.py) kiểm tra schema JSON, đối chiếu ma trận Bloom, chuyển công thức LaTeX sang Typst, biên dịch PDF A4 offline, chạy `inspect_pdf` hậu kiểm toàn văn và xuất ảnh PNG từng trang để rà soát trực quan.

---

## Đối chiếu: Không dùng vs. Dùng `build-math-test`

### Cùng một đầu vào (Input)

- **Tài liệu nguồn:** Giáo trình *Mathematics for Machine Learning* (M. P. Deisenroth, A. A. Faisal, C. S. Ong) — **Chương 6: Probability and Distributions (trang 172–224)**.
- **Yêu cầu chung:** Tạo đề ôn tập **50 câu trắc nghiệm** (4 lựa chọn, 1 đáp án đúng), thời gian **90 phút**, bám sát toàn bộ Chương 6.

### So sánh trực quan Trang 1 của 2 bản PDF đầu ra

| Output A — Không dùng `build-math-test` (AI mặc định, 10 trang) | Output B — Có dùng `build-math-test` (Mã đề `601`, 6 trang) |
| :---: | :---: |
| ![Không dùng build-math-test — Trang 1](docs/images/compare-without-skill-p1.png) | ![Có dùng build-math-test — Trang 1](docs/images/compare-with-skill-p1.png) |
| **Trang 1 chỉ chứa 5 câu, trong đó 4/5 câu đầu (Câu 1–4) là lý thuyết thuần túy** (hệ tiên đề Kolmogorov, định nghĩa biến ngẫu nhiên, Bayesian vs Frequentist, Xác suất vs Thống kê). Phương án xếp dọc 1 cột, thiếu thông tin thí sinh/mã đề, và **đáp án bị gộp chung vào trang 9–10 cùng file PDF**. | **Trang 1 chứa gọn 8 câu, trong đó 7/8 câu là bài toán tính toán có số liệu cụ thể** (tung 3 đồng xu, gieo 2 xúc xắc, tìm hằng số $k$ của PDF, tích phân mật độ, CDF $1 - e^{-2x}$, bảng phân phối đồng thời $3 \times 3$). Phương án tự chia 4 cột hoặc lưới 2×2, đủ khung `Mã đề: 601`, dòng Họ tên/SBD và **tách riêng hoàn toàn tệp đáp án**. |

### Đối chiếu chi tiết trên trọn bộ 50 câu

| Tiêu chí | Output A — Không dùng `build-math-test` | Output B — Có dùng `build-math-test` |
| --- | --- | --- |
| **Tỉ lệ câu tính toán số liệu vs. lý thuyết** | Chỉ **14/50 câu (28%)** có tính toán số liệu; **36/50 câu (72%)** là hỏi định nghĩa, phát biểu định lý hoặc nhớ lại công thức tổng quát. | **42/50 câu (84%)** là bài toán áp dụng công thức vào số liệu cụ thể; chỉ **8/50 câu (16%)** kiểm tra khái niệm cốt lõi dễ nhầm lẫn. |
| **Ví dụ 1 — Phân tích Cholesky (mục 6.5.4)** | *Câu 37:* Chỉ hỏi thuộc lòng quy trình *"Tính phân tích Cholesky $\Sigma = AA^\top$ rồi đặt $y = Ax + \mu$"*. | *Câu 35:* Cho ma trận cụ thể $\Sigma = \begin{bmatrix} 4 & 2 \\ 2 & 5 \end{bmatrix}$ và yêu cầu tìm đúng ma trận tam giác dưới $L$. |
| **Ví dụ 2 — Họ phân phối mũ (mục 6.6)** | *Câu 44–45:* Chép lại công thức tham số tự nhiên tổng quát từ Ví dụ 6.13–6.14 trong sách. | *Câu 41–43:* Cho số liệu cụ thể $\mathcal{N}(\mu=6, \sigma^2=2)$ để tính $\theta$, kèm **bài toán ngược** từ $\theta = \begin{bmatrix} 4 \\ -1/2 \end{bmatrix}$ tìm lại $(\mu, \sigma^2)$. |
| **Ví dụ 3 — Hậu nghiệm Beta–Bernoulli** | *Câu 40:* Chỉ kiểm tra 1 chiều thay số thẳng vào công thức thuận. | *Câu 38–39:* Kết hợp cả bài toán thuận lẫn **bài toán ngược** (biết kỳ vọng hậu nghiệm bằng $\frac{7}{10}$, suy ngược số lần thành công $h$). |
| **Tách biệt Đề thi & Đáp án** | Gộp bảng đáp án và giải thích vào **trang 9–10 của cùng file PDF** — không thể in phát thẳng cho thí sinh. | File PDF **6 trang sạch 100%** chỉ gồm đề thi (đủ `Họ và tên`, `Số báo danh`, `Mã đề: 601`, `—— HẾT ——`, chân trang `Trang X/6 – Mã đề 601`); đáp án và đối chiếu trang sách tách sang tệp `.md` riêng. |
| **Độ gọn & chuẩn in ấn A4** | **10 trang** (8 trang đề + 2 trang đáp án), toàn bộ A/B/C/D xếp dọc 1 cột lãng phí giấy. | **6 trang** cho đủ 50 câu nhờ lưới phương án 4 cột / 2×2 tự động theo độ dài công thức, biên dịch Typst nhúng sắc nét. |

---

## Cài đặt & Hướng dẫn sử dụng (Cho người dùng cuối)

Phần này dành cho giáo viên, sinh viên hoặc người dùng AI Agent muốn sử dụng ngay `build-math-test` để tạo đề ôn luyện và xuất PDF.

### Yêu cầu hệ thống

- **Python `3.10+`** (Windows, macOS hoặc Linux).
- 2 thư viện trong [`tools/requirements.txt`](tools/requirements.txt): `typst` (`typst-py`) và `PyMuPDF`.
- **Không cần cài Microsoft Word, GenOffice hay LibreOffice.** Toàn bộ script chạy 100% offline, không cần API key.

### Cài đặt nhanh

```bash
git clone https://github.com/Gokigenzo/build-math-test.git
cd build-math-test
python -m pip install -r tools/requirements.txt
# Trên Linux / macOS nếu mặc định dùng python3:
# python3 -m pip install -r tools/requirements.txt
```

### Tích hợp với AI Agent

| AI Agent / IDE | Tệp nạp vào Agent | Cách dùng nhanh |
| --- | --- | --- |
| **Antigravity** | [`SKILL.md`](SKILL.md), [`practice-exam-builder/SKILL.md`](practice-exam-builder/SKILL.md) | Mở repo làm workspace hoặc cài vào thư mục skills của người dùng |
| **Claude Code** | [`SKILL.md`](SKILL.md), [`practice-exam-builder/SKILL.md`](practice-exam-builder/SKILL.md) | Đặt bản sao repo (kèm `tools/` và `references/`) vào `~/.claude/skills/` hoặc `.claude/skills/` |
| **OpenAI Codex** | [`SKILL.md`](SKILL.md), [`practice-exam-builder/agents/openai.yaml`](practice-exam-builder/agents/openai.yaml) | Mở repo làm workspace hoặc trỏ skill vào `practice-exam-builder` |
| **Cursor / Gemini CLI** | [`SKILL.md`](SKILL.md), [`references/pdf-export.md`](references/pdf-export.md) | Gắn `SKILL.md` và `references/pdf-export.md` vào ngữ cảnh khi soạn đề |

### Prompt mẫu gửi AI Agent

- **Ôn tập theo chương có số liệu tính toán:**
  > `Đọc Chương 3 trong tài liệu PDF đính kèm, tạo một đề luyện 35 phút gồm trắc nghiệm, đúng/sai và trả lời ngắn theo chuẩn build-math-test; ưu tiên bài toán áp dụng công thức có số liệu cụ thể, xuất PDF kèm ảnh kiểm tra và tách riêng đáp án đối chiếu số trang.`
- **Thi thử Toán THPT 2025 (Bộ GD&ĐT):**
  > `Dựa trên các chuyên đề Hàm số, Nguyên hàm – Tích phân và Oxyz trong tài liệu nguồn, soạn đề mô phỏng 90 phút theo profile thpt-math (12-4-6) và xuất PDF A4 để in.`
- **Các môn STEM khác (Vật lí, Hóa học, Lập trình, Thống kê, CSDL):**
  > `Từ slide bài giảng tuần 4–6, tạo đề luyện thực hành Cơ sở dữ liệu gồm câu đọc lược đồ và viết truy vấn có dữ liệu bảng cụ thể, xuất PDF và tệp đáp án riêng.`

### Chạy công cụ CLI trực tiếp

```bash
# 1. Xuất PDF A4 + ảnh PNG xem trước từng trang từ tệp JSON đề thi
python -B tools/export_exam.py exam.json output/exam.pdf --preview output/preview

# 2. Lưu kèm mã nguồn Typst trung gian (.typ) để tùy biến khi cần
python -B tools/export_exam.py exam.json output/exam.pdf --emit-typ output/exam.typ

# 3. Xác thực ma trận đặc tả Bloom, đối chiếu chéo exam.json và xuất bảng Markdown
python -B tools/validate_blueprint.py blueprint.json --exam exam.json --report output/bloom-matrix.md

# 4. Kiểm tra nhanh bộ biên dịch công thức LaTeX -> Typst
python -B tools/math_typst.py --check "\int_{-1}^{1} (1+t)(t+t^2)\,dt = \frac{4}{3}"
```

### Các profile và định dạng câu hỏi

| Cấu hình (`profile`) | Mục đích sử dụng | Quy cách cấu trúc |
| --- | --- | --- |
| `practice` | Đề luyện theo chương, bài học hoặc chủ đề (hỗ trợ `"masthead": true` cho tiêu đề kiểu kỳ thi THPT các môn Lí/Hóa…) | `1–4` phần linh hoạt, `minutes >= 1`, tiêu đề mặc định `ĐỀ LUYỆN TẬP` |
| `thpt-math` | Đề mô phỏng Toán tốt nghiệp THPT theo mẫu Bộ GD&ĐT từ năm 2025 | Cố định `90` phút, đúng 3 phần: `12` câu `choice` → `4` câu `true_false` → `6` câu `short` |

- **Loại phần (`type`):** `choice` (4 phương án A/B/C/D tự chia lưới 4 cột / 2×2 / 1 cột), `true_false` (4 ý a/b/c/d), `short` (trả lời ngắn), `written` (tự luận).
- Xem đặc tả chi tiết tại [`references/exam.schema.json`](references/exam.schema.json), [`references/blueprint.schema.json`](references/blueprint.schema.json) và [`references/pdf-export.md`](references/pdf-export.md).

---

## Cài đặt & Môi trường phát triển (Cho người đóng góp)

Phần này dành cho lập trình viên muốn cải thiện mã nguồn, mở rộng bộ biên dịch toán học, thêm kiểm chứng đại số hoặc hoàn thiện các skill.

### 1. Thiết lập môi trường phát triển

```bash
# Fork repo trên GitHub, sau đó clone bản fork của bạn
git clone https://github.com/<your-username>/build-math-test.git
cd build-math-test

# Tạo và kích hoạt môi trường ảo Python 3.10+
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1

# Cài đặt phụ thuộc runtime
python -m pip install --upgrade pip
python -m pip install -r tools/requirements.txt
```

### 2. Chạy bộ kiểm thử tự động

```bash
# Chạy toàn bộ 18 unit & integration tests (không sinh tệp .pyc)
python -B -m unittest discover -s tests -v

# Hoặc chạy riêng từng mô-đun khi phát triển
python -B -m unittest tests.test_math_typst -v
python -B -m unittest tests.test_export_exam -v
python -B -m unittest tests.test_bloom_blueprint -v
```

### 3. Cấu trúc mã nguồn

```text
build-math-test/
├── LICENSE                                    # Giấy phép mã nguồn mở MIT
├── README.md                                  # Tài liệu chính
├── SKILL.md                                   # Điểm vào skill `build-math-test`
├── contributor/
│   └── ROADMAP.md                             # Phân tích nghiên cứu & lộ trình đóng góp 3 giai đoạn
├── docs/
│   └── images/
│       ├── compare-without-skill-p1.png       # Ảnh đối chiếu Trang 1 khi không dùng skill
│       └── compare-with-skill-p1.png          # Ảnh đối chiếu Trang 1 khi dùng build-math-test
├── practice-exam-builder/
│   ├── SKILL.md                               # Quy trình đọc nguồn, soạn đề tính toán, giải độc lập
│   ├── agents/
│   │   └── openai.yaml                        # Metadata hiển thị cho Codex/OpenAI Agents
│   └── references/
│       ├── bloom-taxonomy.md                  # Khung Bloom & tỉ lệ mức độ nhận thức
│       ├── domain-design.md                   # Hướng dẫn theo môn (Toán, Lập trình, Thống kê, CSDL)
│       └── question-standard.md               # Chuẩn câu hỏi tính toán & tạo phương án nhiễu
├── references/
│   ├── blueprint.schema.json                  # JSON Schema cho ma trận đặc tả Bloom
│   ├── exam.schema.json                       # JSON Schema Draft 2020-12 cho đầu vào đề thi
│   └── pdf-export.md                          # Đặc tả xuất PDF, profile và CLI
├── tests/
│   ├── __init__.py
│   ├── test_bloom_blueprint.py                # Kiểm thử Bloom taxonomy & validate_blueprint
│   ├── test_export_exam.py                    # Kiểm thử validation, dựng Typst & xuất PDF end-to-end
│   └── test_math_typst.py                     # Kiểm thử chuyển đổi LaTeX -> Typst và CLI
└── tools/
    ├── bloom_taxonomy.py                      # Logic ánh xạ & kiểm tra mức độ nhận thức Bloom
    ├── export_exam.py                         # CLI xuất PDF bằng Typst, inspect_pdf & --preview
    ├── math_typst.py                          # Bộ biên dịch KaTeX/LaTeX sang Typst math
    ├── requirements.txt                       # Phụ thuộc runtime (typst, PyMuPDF)
    └── validate_blueprint.py                  # CLI xác thực blueprint.json & đối chiếu exam.json
```

Xem các hạng mục đang cần đóng góp (như kiểm chứng toán học SymPy, sinh hình vẽ/đồ thị tự động, trộn đa mã đề đẳng cấu, GitHub Actions CI) tại [`contributor/ROADMAP.md`](contributor/ROADMAP.md).

---

## Quy ước & Kỳ vọng đối với người đóng góp (Contributor Expectations)

Để quá trình phối hợp rõ ràng và mượt mà, vui lòng tuân theo các nguyên tắc sau khi đóng góp vào dự án:

1. **Tạo Issue trước khi viết PR lớn:**
   - Với lỗi (bug), hãy mở Issue tại [GitHub Issues](https://github.com/Gokigenzo/build-math-test/issues) kèm tệp JSON tái hiện tối giản, lệnh đã chạy và thông báo lỗi.
   - Với tính năng mới hoặc thay đổi schema/skill, hãy mở Issue thảo luận hướng thiết kế trước khi bắt tay code để tránh lệch định hướng với [`contributor/ROADMAP.md`](contributor/ROADMAP.md).
2. **Quy trình Branch & Pull Request:**
   - Tạo nhánh riêng từ `main` với tên rõ ràng (ví dụ `feat/sympy-verifier`, `fix/typst-matrix-align`, `docs/update-schema`).
   - Giữ mỗi PR tập trung vào **một vấn đề/tính năng duy nhất**, liên kết rõ tới Issue liên quan (`Closes #<issue-number>`).
   - Ưu tiên lịch sử commit gọn gàng (**squash commits** trước khi merge được khuyến khích) với thông điệp commit mô tả rõ *thay đổi gì và vì sao*.
3. **Tiêu chuẩn kiểm thử & chất lượng mã:**
   - Toàn bộ bộ test phải đạt (`python -B -m unittest discover -s tests -v`) trước khi gửi PR.
   - Mọi tính năng mới hoặc bản sửa lỗi trong `tools/` cần đi kèm unit test tương ứng trong `tests/` và phải **tự chứa (self-contained)**, không phụ thuộc vào tệp đề mẫu ngoài hay kết nối mạng.
   - Giữ các công cụ trong `tools/` chạy **100% offline**, đa nền tảng (Windows / macOS / Linux) và không đòi hỏi cài phần mềm văn phòng ngoài.
4. **Giữ sạch repository (Không commit tệp chạy thử):**
   - **Không** stage hay commit các tệp đề thi sinh thử nghiệm, bản nháp PDF/MD cá nhân hoặc thư mục cache (`__pycache__/`, `.venv/`).
   - Nếu một tệp đầu ra mẫu thực sự cần thiết cho repo, hãy đặt gọn vào thư mục `output/` (hoặc `docs/images/` đối với ảnh minh họa tài liệu) và giải thích lý do trong mô tả PR.

---

## Credits, Lời cảm ơn & Giấy phép

- **Tác giả:** Phung Xuan Bach ([Gokigenzo](https://github.com/Gokigenzo)) · [build-math-test](https://github.com/Gokigenzo/build-math-test).
- **Lời cảm ơn:** Trân trọng cảm ơn tác giả **Bùi Gia Huy** ([bGiaHuy](https://github.com/bGiaHuy)) với dự án [vietnamese-docs-style](https://github.com/bGiaHuy/vietnamese-docs-style) — nguồn cảm hứng và nền tảng quan trọng về quy chuẩn trình bày tài liệu tiếng Việt và xử lý công thức KaTeX/LaTeX ở các phiên bản đầu của dự án.
- **Chuẩn tham chiếu & thư viện:** Cấu trúc đề mô phỏng tham chiếu theo công bố cấu trúc định dạng môn Toán kỳ thi tốt nghiệp THPT từ năm 2025 của Bộ GD&ĐT (10/2024); chuẩn câu hỏi đại học tham chiếu từ học phần `MAI391`; công cụ xây dựng trên `typst` (`typst-py`) và `PyMuPDF`.
- **Giấy phép:** Dự án được phát hành theo giấy phép [MIT](LICENSE).

---

# English

## Architecture & Workflow

`build-math-test` acts as a pedagogical authoring and print-compilation layer between **source course materials + AI Agent** and a **print-ready A4 exam**:

```mermaid
flowchart LR
    A["Source Materials (PDF / DOCX / PPTX)"] --> B["AI Agent + build-math-test Skill"]
    B --> C["1. Bloom Blueprint (blueprint.json)"]
    C --> D["validate_blueprint.py (Check Calculation Ratio)"]
    B --> E["2. Author 80-90% Applied Problems (exam.json)"]
    D --> E
    E --> F["math_typst.py + export_exam.py (Embedded Typst)"]
    F --> G["Print-Ready A4 PDF + 144 DPI PNG Previews"]
    B --> H["Separate Answer Key & Page Traceability (.md)"]
```

- **Layer 1 — Source-Grounded, Calculation-First Authoring:** [`SKILL.md`](SKILL.md), [`practice-exam-builder/SKILL.md`](practice-exam-builder/SKILL.md), [`bloom-taxonomy.md`](practice-exam-builder/references/bloom-taxonomy.md), [`domain-design.md`](practice-exam-builder/references/domain-design.md), and [`question-standard.md`](practice-exam-builder/references/question-standard.md) enforce strict chapter/page grounding, 80–90% applied numerical tasks, misconception-based distractors, independent solving, and complete separation of student exams from answer keys.
- **Layer 2 — Offline Validation & Typst PDF Compilation:** [`validate_blueprint.py`](tools/validate_blueprint.py), [`math_typst.py`](tools/math_typst.py), and [`export_exam.py`](tools/export_exam.py) validate JSON schemas and Bloom matrices, compile LaTeX math to Typst in pure Python, render A4 PDFs offline via `typst-py`, inspect the output text/layout with `inspect_pdf`, and export per-page PNG previews.

---

## Before vs. After Comparison (Same Input, Two Real Outputs)

### Shared Input

- **Source textbook:** *Mathematics for Machine Learning* (M. P. Deisenroth, A. A. Faisal, C. S. Ong) — **Chapter 6: Probability and Distributions (pp. 172–224)**.
- **Shared prompt:** Generate a **50-question multiple-choice practice exam** (4 options, 1 correct answer), **90 minutes**, covering the entire Chapter 6.

### Visual Comparison — Page 1 Side-by-Side

| Output A — Without `build-math-test` (Default AI, 10 pages) | Output B — With `build-math-test` (Paper Code `601`, 6 pages) |
| :---: | :---: |
| ![Without build-math-test — Page 1](docs/images/compare-without-skill-p1.png) | ![With build-math-test — Page 1](docs/images/compare-with-skill-p1.png) |
| **Page 1 fits only 5 questions, and 4 of the first 5 (Q1–Q4) are pure theory/definition recall** (Kolmogorov axioms, random variable definition, Bayesian vs. Frequentist, Probability vs. Statistics). All options are stacked in a single vertical column, student/code headers are missing, and **answers are leaked on pages 9–10 of the same PDF**. | **Page 1 cleanly fits 8 questions, 7 of which are concrete numerical calculation problems** (3 fair coins, 2 dice, PDF normalization constant $k$, density integration, CDF $1 - e^{-2x}$, $3 \times 3$ joint probability table). Adaptive 4-column / 2×2 option grids, proper Name/ID/Paper Code header, and a **completely separate answer key**. |

### Detailed Breakdown Across All 50 Questions

| Dimension | Output A — Without `build-math-test` | Output B — With `build-math-test` |
| --- | --- | --- |
| **Applied Calculation vs. Pure Theory** | Only **14/50 (28%)** require numerical calculation; **36/50 (72%)** ask for definitions, theorem statements, or generic formula recall. | **42/50 (84%)** apply formulas to concrete numerical data; only **8/50 (16%)** test high-value conceptual pitfalls. |
| **Example 1 — Cholesky Sampling (§6.5.4)** | *Q37:* Rote recall of the procedure (*"Compute Cholesky $\Sigma = AA^\top$ and set $y = Ax + \mu$"*). | *Q35:* Given a concrete matrix $\Sigma = \begin{bmatrix} 4 & 2 \\ 2 & 5 \end{bmatrix}$, compute the lower-triangular matrix $L$. |
| **Example 2 — Exponential Family (§6.6)** | *Q44–45:* Copies generic natural-parameter formulas directly from Examples 6.13–6.14. | *Q41–43:* Concrete calculation for $\mathcal{N}(\mu=6, \sigma^2=2)$, plus an **inverse problem** recovering $(\mu, \sigma^2)$ from $\theta = \begin{bmatrix} 4 \\ -1/2 \end{bmatrix}$. |
| **Example 3 — Beta–Bernoulli Posterior** | *Q40:* Single forward plug-in calculation only. | *Q38–39:* Both a forward posterior update and an **inverse problem** (given posterior mean $\frac{7}{10}$, find the observed success count $h$). |
| **Exam vs. Answer Key Isolation** | Embeds the full answer table and explanations on **pages 9–10 of the same PDF** — cannot be handed directly to students. | **6-page clean student PDF** (`Name`, `ID`, `Paper Code: 601`, `—— HẾT ——`, `Trang X/6 – Mã đề 601` footer); worked solutions and textbook page references are isolated in a separate `.md` file. |
| **A4 Print Efficiency** | **10 pages** (8 exam + 2 answer pages), single-column options wasting paper. | **6 pages** for all 50 questions with adaptive 4-column / 2×2 grids and crisp Typst math typesetting. |

---

## Installation & Usage (For End-Users)

This section is for educators, students, and AI Agent users who want to generate exams and export print-ready PDFs.

### Prerequisites

- **Python `3.10+`** (Windows, macOS, or Linux).
- Two runtime packages from [`tools/requirements.txt`](tools/requirements.txt): `typst` (`typst-py`) and `PyMuPDF`.
- **No Microsoft Word, GenOffice, or LibreOffice required.** All scripts run 100% offline with zero external API keys.

### Quick Install

```bash
git clone https://github.com/Gokigenzo/build-math-test.git
cd build-math-test
python -m pip install -r tools/requirements.txt
# On Linux / macOS if python3 is default:
# python3 -m pip install -r tools/requirements.txt
```

### AI Agent Integration

| AI Agent / IDE | Entry Files | Setup |
| --- | --- | --- |
| **Antigravity** | [`SKILL.md`](SKILL.md), [`practice-exam-builder/SKILL.md`](practice-exam-builder/SKILL.md) | Open the repo as a workspace or install into your user skills directory |
| **Claude Code** | [`SKILL.md`](SKILL.md), [`practice-exam-builder/SKILL.md`](practice-exam-builder/SKILL.md) | Place the repo copy (with `tools/` and `references/`) in `~/.claude/skills/` or `.claude/skills/` |
| **OpenAI Codex** | [`SKILL.md`](SKILL.md), [`practice-exam-builder/agents/openai.yaml`](practice-exam-builder/agents/openai.yaml) | Open as a workspace or point the skill to `practice-exam-builder` |
| **Cursor / Gemini CLI** | [`SKILL.md`](SKILL.md), [`references/pdf-export.md`](references/pdf-export.md) | Attach `SKILL.md` and `references/pdf-export.md` to context when authoring exams |

### CLI Usage

```bash
# 1. Export printable A4 PDF + per-page 144 DPI PNG previews
python -B tools/export_exam.py exam.json output/exam.pdf --preview output/preview

# 2. Also emit the intermediate Typst source (.typ)
python -B tools/export_exam.py exam.json output/exam.pdf --emit-typ output/exam.typ

# 3. Validate a Bloom blueprint, cross-check exam.json, and generate a Markdown matrix
python -B tools/validate_blueprint.py blueprint.json --exam exam.json --report output/bloom-matrix.md

# 4. Test LaTeX-to-Typst math conversion directly
python -B tools/math_typst.py --check "\int_{-1}^{1} (1+t)(t+t^2)\,dt = \frac{4}{3}"
```

- **Profiles:** `practice` (flexible 1–4 parts, optional `"masthead": true` for MOET-style headers) and `thpt-math` (official 2025 Vietnam MOET High School Graduation Math structure: 90 min, 12 `choice` + 4 `true_false` + 6 `short`).
- Full specifications: [`references/exam.schema.json`](references/exam.schema.json), [`references/blueprint.schema.json`](references/blueprint.schema.json), and [`references/pdf-export.md`](references/pdf-export.md).

---

## Development Setup (For Contributors)

This section is for developers looking to improve the compiler, add verification tooling, or expand skill capabilities.

```bash
# Fork the repo on GitHub, then clone your fork
git clone https://github.com/<your-username>/build-math-test.git
cd build-math-test

# Create and activate a Python 3.10+ virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r tools/requirements.txt

# Run the full 18-test suite (without generating .pyc files)
python -B -m unittest discover -s tests -v
```

See open contributor tracks (SymPy verification, programmatic figure rendering, parametric multi-code shuffling, GitHub Actions CI) in [`contributor/ROADMAP.md`](contributor/ROADMAP.md).

---

## Contributor Expectations

1. **Open an Issue First:** For bugs, open an issue on [GitHub Issues](https://github.com/Gokigenzo/build-math-test/issues) with a minimal reproducible JSON, command, and error log. For new features or schema/skill changes, discuss the design in an issue first to stay aligned with [`contributor/ROADMAP.md`](contributor/ROADMAP.md).
2. **Branching & Pull Requests:** Branch from `main` using descriptive names (e.g., `feat/sympy-verifier`, `fix/typst-matrix-align`). Keep each PR focused on a single scope, link the related issue (`Closes #<issue-number>`), and prefer **squashed commits** with clear commit messages.
3. **Testing & Offline Compatibility:** All tests in `tests/` must pass (`python -B -m unittest discover -s tests -v`). New features or bug fixes in `tools/` must include self-contained unit tests (no external sample file dependencies or network access) and stay 100% offline across Windows, macOS, and Linux.
4. **Repository Hygiene:** Do **not** commit ad-hoc generated exams, trial PDFs/MDs, or cache directories (`__pycache__/`, `.venv/`). If a generated artifact is genuinely needed in the repository, place it inside `output/` (or `docs/images/` for documentation visuals) and explain why in the PR description.

---

## Credits, Acknowledgments & License

- **Author:** Phung Xuan Bach ([Gokigenzo](https://github.com/Gokigenzo)) · [build-math-test](https://github.com/Gokigenzo/build-math-test).
- **Acknowledgments:** Special thanks to **Bùi Gia Huy** ([bGiaHuy](https://github.com/bGiaHuy)), author of [vietnamese-docs-style](https://github.com/bGiaHuy/vietnamese-docs-style), for the inspiration and foundational work on Vietnamese academic document styling and KaTeX/LaTeX math processing in earlier versions of this project.
- **References & Libraries:** Mock exam structure follows Vietnam MOET's 2025 High School Graduation Math reference format (Oct 2024); university problem standards draw from `MAI391`; powered by `typst` (`typst-py`) and `PyMuPDF`.
- **License:** Released under the [MIT License](LICENSE).
