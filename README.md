# build-math-test

Khi yêu cầu các công cụ AI thông thường soạn đề ôn luyện hoặc đề thi Toán từ giáo trình, kết quả rất dễ rơi vào những lỗi phổ biến: giữ nguyên chuỗi LaTeX thô (`$...$`) khi đưa sang Word, gộp đáp án ngay dưới đề phát thí sinh, sinh phương án nhiễu ngẫu nhiên không phản ánh lỗi tính toán có thật, bịa nội dung ngoài phạm vi tài liệu, hoặc dàn trang PDF A4 gãy câu hỏi, lệch cột phương án và sai cấu trúc đề thi tốt nghiệp THPT từ năm 2025 của Bộ GD&ĐT. **`build-math-test`** là bộ Agent Skill (`build-math-test` + `practice-exam-builder`) kết hợp cùng công cụ Python cục bộ (`tools/export_exam.py`, `tools/math_omml.py`) giúp AI soạn đề bám chặt tài liệu nguồn, giải độc lập trước khi xuất bản, biên dịch JSON UTF-8 sang file Word OMML bản địa và kết xuất PDF A4 sẵn sàng in kèm tệp đáp án, hướng dẫn chấm và đối chiếu trang riêng.

*Out of the box, unguided AI chatbots produce math practice tests with raw or mangled LaTeX (`$...$`) inside Word documents, answer keys leaked onto student sheets, arbitrary distractors disconnected from real student mistakes, ungrounded off-syllabus questions, broken A4 pagination, and formats misaligned with Vietnam's 2025 MOET High School Graduation Math exam structure. `build-math-test` pairs structured authoring Agent Skills (`build-math-test` and `practice-exam-builder`) with a deterministic local Python pipeline (`tools/export_exam.py`, `tools/math_omml.py`) to turn course materials into source-grounded UTF-8 exam JSON, compile LaTeX formulas into native Word OMML equations, and export print-ready A4 PDF/DOCX papers with separate answer keys, grading rubrics, and source-page traceability.*

[![Tests](https://img.shields.io/badge/tests-14%2F14%20unittest%20passing-brightgreen)](#thông-tin-cho-người-đóng-góp)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](tools/requirements.txt)
[![Platforms](https://img.shields.io/badge/platforms-Windows%20%7C%20macOS%20%7C%20Linux-informational)](#cách-bắt-đầu)
[![Profiles](https://img.shields.io/badge/profiles-practice%20%7C%20thpt--math-6f42c1)](#các-profile-và-định-dạng-câu-hỏi)
[![Math Engine](https://img.shields.io/badge/OMML%20module-MIT-blue.svg)](tools/LICENSE.math-omml)
[![AI Agents](https://img.shields.io/badge/agents-Claude%20Code%20%7C%20Codex%20%7C%20Antigravity%20%7C%20Cursor%20%7C%20Gemini%20CLI-6f42c1)](#tương-thích-ai-agent)

**Trạng thái:** Đang phát triển từ mã nguồn (`14/14` automated tests pass trên Python `3.12`) · **Phát hành:** Chưa có bản Release — cài đặt trực tiếp từ source code · **Giấy phép:** Mô-đun `tools/math_omml.py` dùng giấy phép [MIT](tools/LICENSE.math-omml); gốc repository chưa khai báo tệp `LICENSE` riêng.

**Ngôn ngữ / Language:** [Tiếng Việt](#tiếng-việt) | [English](#english)

---

# Tiếng Việt

## Ví dụ

### Đề luyện mẫu xuất từ JSON sang PDF A4 (`test-chuong-3`)

Hai ảnh dưới được kết xuất trực tiếp ở 144 DPI từ file PDF thực tế [`test-chuong-3/de-chuong-3.pdf`](test-chuong-3/de-chuong-3.pdf) (đề luyện Chương 3 – Hình học giải tích môn `MAI391`, 35 phút, Mã đề `0301`), dựng tự động từ [`test-chuong-3/de-chuong-3.json`](test-chuong-3/de-chuong-3.json):

| Trang 1 — Tiêu đề, Mã đề, Phần I (6 câu), Phần II (1 câu) & Phần III (Câu 1–2) | Trang 2 — Phần III (Câu 3), dòng kết thúc & chân trang |
| :---: | :---: |
| ![Đề luyện Chương 3 — Trang 1](docs/images/de-chuong-3-p1.png) | ![Đề luyện Chương 3 — Trang 2](docs/images/de-chuong-3-p2.png) |
| **Trang 1:** Khổ A4 dọc, font Times New Roman 12 pt, khung `Mã đề: 0301` căn phải, phương án A/B/C/D tự chia 4 cột hoặc lưới 2×2 (Câu 4 có phân số), công thức ma trận, chuẩn vectơ và tích phân biên dịch sang Word OMML bản địa. | **Trang 2:** Ma trận đối xứng 2×2 ở Câu 3 Phần III, dấu kết thúc `—— HẾT ——` căn giữa và chân trang `Trang 2/2 – Mã đề 0301` khớp toàn bộ mã đề. |

- **Tệp nguồn & đầu ra mẫu thực tế:** [`de-chuong-3.json`](test-chuong-3/de-chuong-3.json) (JSON đầu vào) · [`de-chuong-3.docx`](test-chuong-3/de-chuong-3.docx) (bản Word OMML có thể chỉnh sửa) · [`de-chuong-3.pdf`](test-chuong-3/de-chuong-3.pdf) (bản PDF để in) · [`dap-an-chuong-3.md`](test-chuong-3/dap-an-chuong-3.md) (đáp án, cách giải & đối chiếu mục/trang giáo trình tách riêng).

<details>
<summary>Xem cấu trúc tách biệt giữa JSON phát thí sinh và tệp đáp án đối chiếu nguồn</summary>

1. **JSON đầu vào chỉ chứa nội dung cho thí sinh** ([`test-chuong-3/de-chuong-3.json`](test-chuong-3/de-chuong-3.json)):
   - Khai báo `profile: "practice"`, `title`, `subject: "MAI391"`, `minutes: 35`, `code: "0301"` và 3 phần (`choice`, `true_false`, `short`).
   - Toàn bộ công thức dùng LaTeX (`$...$`), không chứa đáp án hay lời giải.
2. **Tệp đáp án và hướng dẫn chấm tách riêng** ([`test-chuong-3/dap-an-chuong-3.md`](test-chuong-3/dap-an-chuong-3.md)):
   - Ghi rõ thang điểm từng phần (Phần I `0,5 đ/câu`, Phần II `0,25 đ/ý`, Phần III `2 đ/câu`), lời giải từng câu và cột **Mục trong giáo trình** (ví dụ `§3.1, tr. 71–72` đến `§3.9, tr. 91–93`, kèm lưu ý lệch số trang in so với trang file PDF).

</details>

## Giới thiệu ngắn

Soạn một đề ôn tập Toán hay STEM chất lượng không chỉ là viết ra vài câu hỏi rồi xuất PDF. Người dạy hoặc người tự học cần hai yếu tố đi cùng nhau: **(1) chất lượng sư phạm bám nguồn** — đúng phạm vi chương/slide, ưu tiên tính toán cụ thể với dữ kiện kiểm chứng được, phương án nhiễu bắt nguồn từ lỗi sai có thật, tách biệt đề và đáp án; và **(2) chất lượng trình bày in ấn** — công thức không vỡ ký hiệu, phương án A/B/C/D thẳng hàng bằng tab stops, bảng biểu không bị xé ngang qua trang và cấu trúc đúng mẫu Bộ GD&ĐT khi cần thi thử.

`build-math-test` giải quyết bài toán này bằng kiến trúc hai lớp tách bạch rõ trách nhiệm:

- **Lớp 1 — Soạn đề bám nguồn & kiểm chứng lời giải:** [SKILL.md](SKILL.md), [practice-exam-builder/SKILL.md](practice-exam-builder/SKILL.md), [domain-design.md](practice-exam-builder/references/domain-design.md) và [question-standard.md](practice-exam-builder/references/question-standard.md) hướng dẫn AI lập bản đồ tài liệu (PDF/DOCX/PPTX), phân bổ câu theo thao tác tính toán (mặc định 80–90% khi nguồn hỗ trợ), giải độc lập và xuất tệp đáp án riêng.
- **Lớp 2 — Xác thực lược đồ, biên dịch OMML & xuất PDF chuẩn in:** [exam.schema.json](references/exam.schema.json), [pdf-export.md](references/pdf-export.md), [export_exam.py](tools/export_exam.py) và [math_omml.py](tools/math_omml.py) kiểm tra cấu trúc JSON, dựng file `.docx` khổ A4 với công thức OMML bản địa, tự gọi GenOffice hoặc LibreOffice xuất PDF, chạy `inspect_pdf` hậu kiểm toàn văn và tạo ảnh PNG từng trang để rà soát trực quan.

## Tính năng chính

- **Soạn đề bám tài liệu nguồn và đa môn STEM:** Hỗ trợ đọc phạm vi từ PDF (đối chiếu số trang in và số trang file), DOCX, PPTX; có hướng dẫn thiết kế và chấm riêng cho **Toán**, **Lập trình**, **Phân tích thống kê dữ liệu** và **Cơ sở dữ liệu** ([domain-design.md](practice-exam-builder/references/domain-design.md)) cùng kỹ thuật tạo biến thể & phương án nhiễu từ lỗi làm bài ([question-standard.md](practice-exam-builder/references/question-standard.md)).
- **Hỗ trợ 2 cấu hình đề thi (`practice` và `thpt-math`):** Cho phép ra đề luyện linh hoạt 1–4 phần theo chương/mục hoặc mô phỏng trọn vẹn đề Toán tốt nghiệp THPT từ năm 2025 của Bộ GD&ĐT (90 phút, 12 câu nhiều lựa chọn + 4 câu đúng/sai + 6 câu trả lời ngắn).
- **Biên dịch KaTeX/LaTeX sang Word OMML thuần Python:** Mô-đun [`tools/math_omml.py`](tools/math_omml.py) hỗ trợ công thức inline (`$...$`, `\(...\)`) và display (`$$...$$`, `\[...\]`), phân số, ma trận, tích phân, căn thức, ký hiệu Hy Lạp, `\cancel`/`\bcancel`/`\xcancel` (`<m:borderBox>`) và giữ nguyên dấu phẩy thập phân chuẩn văn bản tiếng Việt.
- **Dàn trang A4 thông minh chống gãy bố cục:** Tự động chọn bố cục 4 cột, lưới 2×2 hoặc 1 cột cho 4 phương án trắc nghiệm dựa trên độ dài trực quan và sự xuất hiện của phân số; khóa `cantSplit` + `tblHeader` cho bảng dữ liệu; hỗ trợ nhúng ảnh minh họa (`image`, `image_width_mm` 10–170 mm, `image_caption`), khối `after_table`, khung `Mã đề` và chân trang `Trang X/Y`.
- **Hậu kiểm PDF tự động & xem trước từng trang:** `inspect_pdf` trong [`tools/export_exam.py`](tools/export_exam.py) tự xác minh khổ giấy A4 dọc, sự tồn tại của lớp văn bản, đủ số phần `PHẦN I.`–`IV.`, đủ số `Câu N.`, mã đề, nội dung các ô bảng, dòng kết thúc `—— HẾT ——`, và xuất PNG 144 DPI qua `--preview` để kiểm tra bằng mắt.

### Các profile và định dạng câu hỏi

| Cấu hình (`profile`) | Mục đích sử dụng | Quy cách cấu trúc |
| --- | --- | --- |
| `practice` | Đề luyện theo chương, bài học hoặc chủ đề tùy chọn | `1–4` phần linh hoạt, thời lượng `minutes >= 1`, tiêu đề mặc định `ĐỀ LUYỆN TẬP` |
| `thpt-math` | Đề mô phỏng Toán tốt nghiệp THPT theo mẫu Bộ GD&ĐT từ 2025 | Cố định `90` phút, đúng 3 phần: `12` câu `choice` -> `4` câu `true_false` -> `6` câu `short`, tiêu đề `ĐỀ MÔ PHỎNG` |

| Loại phần (`type`) | Nhãn hiển thị | Quy ước `options` & dàn trang |
| --- | --- | --- |
| `choice` | Trắc nghiệm nhiều lựa chọn | Bắt buộc đúng `4` phương án (`A.`, `B.`, `C.`, `D.`); tự động xếp `4` cột, `2×2` hoặc `1` cột theo độ dài công thức |
| `true_false` | Trắc nghiệm đúng/sai | Bắt buộc đúng `4` ý (`a)`, `b)`, `c)`, `d)`); luôn xếp `1` ý/dòng dễ đối chiếu |
| `short` | Trắc nghiệm trả lời ngắn | Không nhận `options`; thí sinh tự ghi kết quả |
| `written` | Tự luận | Không nhận `options`; hỗ trợ bài trình bày tự luận kèm bảng/hình nếu có |

## Cách bắt đầu

**Yêu cầu hệ thống:** Python `3.10+`, các thư viện runtime trong [`tools/requirements.txt`](tools/requirements.txt) (`python-docx>=1.1.2,<2`, `PyMuPDF>=1.24,<2`, `lxml>=4.9,<7`), và một trình kết xuất PDF cục bộ (**GenOffice** hoặc **LibreOffice** — chỉ cần khi xuất `.pdf`, không bắt buộc nếu chỉ xuất `.docx`).

### Cài đặt từ mã nguồn

```bash
git clone https://github.com/Gokigenzo/build-math-test.git
cd build-math-test
python -m pip install -r tools/requirements.txt
# Trên Linux / macOS nếu mặc định dùng python3:
# python3 -m pip install -r tools/requirements.txt
```

Kiểm tra nhanh công cụ hoạt động bằng bộ kiểm thử đi kèm:

```bash
python -B -m unittest discover -s tests -v
```

### Tương thích AI Agent

| AI Agent / IDE | Tệp cấu hình trong repo | Cách tích hợp |
| --- | --- | --- |
| **Antigravity** | [SKILL.md](SKILL.md), [practice-exam-builder/SKILL.md](practice-exam-builder/SKILL.md) | Mở repo làm workspace hoặc nạp trực tiếp `SKILL.md` vào thư mục skills của người dùng |
| **Claude Code** | [SKILL.md](SKILL.md), [practice-exam-builder/SKILL.md](practice-exam-builder/SKILL.md) | Đặt bản sao repo (hoặc skill `practice-exam-builder` kèm `tools/` và `references/pdf-export.md`) vào `~/.claude/skills/` hoặc `.claude/skills/` |
| **OpenAI Codex** | [SKILL.md](SKILL.md), [practice-exam-builder/agents/openai.yaml](practice-exam-builder/agents/openai.yaml) | Mở repo làm workspace hoặc cấu hình skill trỏ tới `practice-exam-builder` |
| **Cursor / Gemini CLI** | [SKILL.md](SKILL.md), [practice-exam-builder/SKILL.md](practice-exam-builder/SKILL.md) | Mở workspace và gắn `SKILL.md` + [references/pdf-export.md](references/pdf-export.md) vào ngữ cảnh khi soạn đề |

## Cách sử dụng

### Chạy công cụ xuất đề từ CLI

- **Xuất PDF + ảnh PNG xem trước từng trang từ file mẫu có sẵn:**
  ```bash
  python -B tools/export_exam.py test-chuong-3/de-chuong-3.json out/de-chuong-3.pdf --preview out/preview
  ```
- **Xuất file Word `.docx` để chỉnh sửa thủ công:**
  ```bash
  python -B tools/export_exam.py test-chuong-3/de-chuong-3.json out/de-chuong-3.docx
  ```
- **Chỉ định trình kết xuất PDF cụ thể (`genoffice`, `libreoffice`, hoặc đường dẫn tới binary):**
  ```bash
  python -B tools/export_exam.py exam.json exam.pdf --renderer genoffice --preview preview
  python -B tools/export_exam.py exam.json exam.pdf --renderer libreoffice --preview preview
  ```
- **Kiểm tra nhanh bộ chuyển đổi công thức LaTeX sang Word OMML:**
  ```bash
  python -B tools/math_omml.py --check "\int_{-1}^{1} (1+t)(t+t^2)\,dt = \frac{4}{3}"
  ```

### Prompt mẫu gửi AI Agent

- *Ôn tập theo chương từ giáo trình:* `Đọc Chương 3 trong tài liệu PDF đính kèm, tạo một đề luyện 35 phút gồm trắc nghiệm, đúng/sai và trả lời ngắn theo chuẩn build-math-test; xuất file PDF kèm ảnh kiểm tra và tách riêng đáp án đối chiếu số trang.`
- *Thi thử Toán THPT 2025:* `Dựa trên các chuyên đề Hàm số, Nguyên hàm – Tích phân và Oxyz trong tài liệu nguồn, hãy soạn một đề mô phỏng 90 phút theo cấu hình thpt-math (12-4-6) và xuất PDF để in.`
- *Môn STEM khác (Lập trình / Thống kê / CSDL):* `Từ slide bài giảng tuần 4–6, tạo đề luyện thực hành Cơ sở dữ liệu gồm câu đọc lược đồ và viết truy vấn có ca biên, xuất PDF và file đáp án riêng.`

Thông số schema JSON chi tiết xem tại [references/exam.schema.json](references/exam.schema.json) và hướng dẫn đầy đủ tại [references/pdf-export.md](references/pdf-export.md).

## Giới hạn và tích hợp

- **Trình kết xuất PDF (chọn GenOffice hoặc LibreOffice):**
  - `tools/export_exam.py` tự động ưu tiên tìm **GenOffice** (trong `PATH` hoặc đường dẫn cài mặc định như `%LOCALAPPDATA%\Programs\GenOffice\resources\cli\genoffice.cmd` trên Windows, `/opt/GenOffice/resources/cli/genoffice` trên Linux) rồi mới tới **LibreOffice** (`soffice` / `libreoffice`).
  - Cài nhanh LibreOffice nếu máy chưa có trình kết xuất:
    - Windows: `winget install TheDocumentFoundation.LibreOffice`
    - macOS: `brew install --cask libreoffice`
    - Ubuntu / Debian: `sudo apt-get update && sudo apt-get install -y libreoffice-writer fonts-liberation`
- **Tài khoản và quota:** Toàn bộ script trong `tools/` chạy 100% offline trên máy, không cần API key hay tài khoản ngoài. Chi phí token chỉ phát sinh từ AI Agent bạn dùng để đọc giáo trình và soạn nội dung đề.
- **Giới hạn hiện tại của công cụ:**
  - `validate_exam` và `inspect_pdf` kiểm tra tính hợp lệ của JSON, khổ A4, văn bản PDF, số phần, số câu, mã đề và ô bảng — **chưa có bộ giải đại số ký hiệu tự động (SymPy)** để chứng minh tính đúng toán học hoặc kiểm tra tính duy nhất của đáp án. Người soạn hoặc AI vẫn cần giải độc lập và rà soát kỹ trước khi sử dụng.
  - Trên **GenOffice 0.11.0**, lệnh `\cancel`, `\bcancel`, `\xcancel` được biên dịch đúng thành `<m:borderBox>` trong `.docx` nhưng engine PDF của GenOffice hiện bỏ qua nét gạch chéo khi xuất PDF; đồng thời công cụ tự động chuyển công thức trong ô bảng sang định dạng run (`table_math_mode="runs"`) khi chạy với GenOffice để đảm bảo hiển thị ổn định.
  - Trên Linux, font `Times New Roman` thường được ánh xạ sang `Liberation Serif` nếu chưa cài gói font Microsoft tương thích.
  - Chưa tự động vẽ đồ thị hàm số hoặc hình học không gian từ mô tả; nếu đề cần hình minh họa, cần chuẩn bị sẵn tệp ảnh nằm trong thư mục chứa file JSON (hoặc thư mục con) và khai báo qua trường `image`.
  - Chưa hỗ trợ trộn nhiều mã đề đẳng cấu từ một bộ câu hỏi gốc hoặc sinh tự động rubric chấm thang điểm lồi cho nhiều mã đề.

## Dữ liệu và quyền riêng tư

- `tools/export_exam.py` và `tools/math_omml.py` chạy hoàn toàn cục bộ, không thu thập telemetry và không gửi dữ liệu ra mạng. Quá trình dựng `.docx` trung gian khi xuất PDF diễn ra trong thư mục tạm cô lập (`TemporaryDirectory`) và chỉ ghi tệp kết quả tới đường dẫn đầu ra người dùng chỉ định.
- Khi sử dụng skill thông qua AI Agent đám mây, nội dung giáo trình, đề cương hoặc bài giảng bạn đính kèm chịu sự điều chỉnh của chính sách dữ liệu từ nhà cung cấp AI đó — không đưa đề thi bảo mật hoặc tài liệu nội bộ chưa được phép chia sẻ lên dịch vụ ngoài.

## Thông tin cho người đóng góp

- **Công nghệ chính:** Python `3.10+`, `python-docx`, `PyMuPDF`, `lxml`, `unittest`, GenOffice / LibreOffice.
- **Chạy kiểm thử tự động:**
  ```bash
  python -B -m unittest discover -s tests -v
  ```
  *(Bộ test hiện gồm `14` test case trong `tests/test_export_exam.py` và `tests/test_math_omml.py`, bao gồm kiểm tra schema, OMML XML, dàn trang DOCX và tích hợp xuất PDF thật).*
- **Báo lỗi và đóng góp:** Mở issue hoặc gửi Pull Request tại [Gokigenzo/build-math-test](https://github.com/Gokigenzo/build-math-test/issues).
- **Hướng nghiên cứu & lộ trình đóng góp ([contributor/ROADMAP.md](contributor/ROADMAP.md)):** Tổng hợp 14 bài báo nghiên cứu (2023–2026) và 3 giai đoạn phát triển mở cho cộng đồng:
  - *Giai đoạn 1 (`v0.2` — Độ tin cậy & CI):* Thêm `LICENSE` gốc, GitHub Actions CI, `tools/verify_exam.py` kiểm chứng toán học bằng SymPy (*SymCode* / *MathQ-Verify*), tạo phương án nhiễu Error-First (*DiVERT* / *Overgenerate-and-Rank*) và rubric thang điểm lồi Phần II THPT 2025 (*THPT-Ladder*).
  - *Giai đoạn 2 (`v0.3` — Master JSON, Ma trận & Hình vẽ):* Hợp nhất đề–đáp án trong `exam-master.json`, ma trận đặc tả `blueprint.json` (*V-Math*), trộn đa mã đề đẳng cấu `0101`–`0104` (*GSM-Symbolic*) và `tools/render_figure.py` vẽ đồ thị/hình học (*DeTikZify*).
  - *Giai đoạn 3 (`v0.4+` — Benchmark & Phát hành):* Bộ đánh giá 3 nhánh độc lập trong `evals/` (*SkillsBench*) và đóng gói Release ZIP.

<details>
<summary>Cấu trúc thư mục hiện tại của repository</summary>

```text
build-math-test/
├── README.md                                  # Tài liệu chính (Tiếng Việt / English)
├── SKILL.md                                   # Điểm vào skill `build-math-test`
├── contributor/
│   └── ROADMAP.md                             # Phân tích Domain/Aim, 14 bài báo & lộ trình 3 giai đoạn
├── docs/
│   └── images/
│       ├── de-chuong-3-p1.png                 # Ảnh xem trước trang 1 đề mẫu Chương 3
│       └── de-chuong-3-p2.png                 # Ảnh xem trước trang 2 đề mẫu Chương 3
├── practice-exam-builder/
│   ├── SKILL.md                               # Quy trình đọc nguồn, soạn đề, giải độc lập và giao đề
│   ├── agents/
│   │   └── openai.yaml                        # Metadata hiển thị cho Codex/OpenAI Agents
│   └── references/
│       ├── domain-design.md                   # Hướng dẫn thiết kế & chấm theo môn (Toán, Lập trình, Thống kê, CSDL)
│       └── question-standard.md               # Chuẩn câu hỏi & kỹ thuật tạo phương án nhiễu từ đề mẫu MAI391
├── references/
│   ├── exam.schema.json                       # JSON Schema Draft 2020-12 cho đầu vào đề thi
│   └── pdf-export.md                          # Hướng dẫn JSON, cấu hình `practice`/`thpt-math` và lệnh CLI
├── test-chuong-3/
│   ├── de-chuong-3.json                       # Dữ liệu JSON mẫu môn MAI391 Chương 3
│   ├── de-chuong-3.docx                       # File Word OMML mẫu
│   ├── de-chuong-3.pdf                        # File PDF A4 mẫu
│   └── dap-an-chuong-3.md                     # Đáp án, lời giải và bảng đối chiếu giáo trình tách riêng
├── tests/
│   ├── __init__.py
│   ├── test_export_exam.py                    # Kiểm thử validation, DOCX layout và tích hợp PDF
│   └── test_math_omml.py                      # Kiểm thử biên dịch LaTeX -> Word OMML và CLI
└── tools/
    ├── export_exam.py                         # CLI tạo DOCX/PDF, hậu kiểm PDF và xuất PNG xem trước
    ├── math_omml.py                           # Bộ biên dịch KaTeX/LaTeX sang WordprocessingML OMML
    ├── requirements.txt                       # Phụ thuộc runtime (python-docx, PyMuPDF, lxml)
    └── LICENSE.math-omml                      # Giấy phép MIT cho mô-đun math_omml.py
```

</details>

## Credits và giấy phép

- **Tác giả:** Phung Xuan Bach ([Gokigenzo](https://github.com/Gokigenzo)) · [build-math-test](https://github.com/Gokigenzo/build-math-test).
- **Mô-đun tái sử dụng:** Công cụ chuyển đổi công thức toán học LaTeX/KaTeX sang Word OMML ([`tools/math_omml.py`](tools/math_omml.py)) của tác giả Bùi Gia Huy ([bGiaHuy](https://github.com/bGiaHuy) / [vietnamese-docs-style](https://github.com/bGiaHuy/vietnamese-docs-style)), phát hành theo giấy phép **MIT** ([tools/LICENSE.math-omml](tools/LICENSE.math-omml)).
- **Chuẩn tham chiếu & thư viện:** Cấu trúc đề mô phỏng tham chiếu theo công bố cấu trúc định dạng và đề tham khảo môn Toán kỳ thi tốt nghiệp THPT từ năm 2025 của Bộ GD&ĐT (10/2024); chuẩn câu hỏi đại học tham chiếu từ đề ôn tập môn `MAI391`; công cụ xây dựng trên `python-docx`, `PyMuPDF`, `lxml`, `GenOffice` và `LibreOffice`.
- **Giấy phép:** `tools/math_omml.py` áp dụng giấy phép **MIT** ([tools/LICENSE.math-omml](tools/LICENSE.math-omml)). Phần mã nguồn và tài liệu còn lại ở thư mục gốc hiện chưa có tệp `LICENSE` riêng.

---

# English

## Example

### Sample A4 Printable Exam Export (`test-chuong-3`)

The screenshots below are rendered at 144 DPI directly from [`test-chuong-3/de-chuong-3.pdf`](test-chuong-3/de-chuong-3.pdf) (a 35-minute Chapter 3 Analytic Geometry practice test for `MAI391`, Paper Code `0301`), compiled from [`test-chuong-3/de-chuong-3.json`](test-chuong-3/de-chuong-3.json):

| Page 1 — Header, Paper Code, Part I (6 MCQs), Part II (1 True/False) & Part III (Q1–Q2) | Page 2 — Part III (Q3), End Marker & Footer |
| :---: | :---: |
| ![Chapter 3 Sample Exam — Page 1](docs/images/de-chuong-3-p1.png) | ![Chapter 3 Sample Exam — Page 2](docs/images/de-chuong-3-p2.png) |
| **Page 1:** Portrait A4, 12 pt Times New Roman, right-aligned `Mã đề: 0301` box, adaptive 4-column or 2×2 option grids (Q4 with fractions), native Word OMML matrices, vector norms, and definite integrals. | **Page 2:** Symmetric 2×2 matrix in Part III Q3, centered `—— HẾT ——` end marker, and synchronized `Trang 2/2 – Mã đề 0301` footer. |

- **Sample artifacts:** [`de-chuong-3.json`](test-chuong-3/de-chuong-3.json) (student-facing JSON) · [`de-chuong-3.docx`](test-chuong-3/de-chuong-3.docx) (editable Word OMML) · [`de-chuong-3.pdf`](test-chuong-3/de-chuong-3.pdf) (printable A4 PDF) · [`dap-an-chuong-3.md`](test-chuong-3/dap-an-chuong-3.md) (separate answer key, worked steps, and textbook section/page traceability).

## Overview

Authoring reliable math and STEM practice tests from source materials requires two distinct layers: **(1) source-grounded pedagogy** — adhering strictly to the chosen chapter or slide scope, favoring concrete computational tasks (80–90% where the source permits), deriving distractors from realistic mistakes, and isolating student papers from solutions; and **(2) deterministic print formatting** — compiling formulas without raw syntax leaks, aligning MCQ options cleanly via tab stops, keeping tables intact across page breaks, and enforcing Vietnam's 2025 MOET exam structure when running full mock exams.

`build-math-test` implements both layers cleanly:

- **Layer 1 — Pedagogical Authoring & Verification:** [SKILL.md](SKILL.md), [practice-exam-builder/SKILL.md](practice-exam-builder/SKILL.md), [domain-design.md](practice-exam-builder/references/domain-design.md), and [question-standard.md](practice-exam-builder/references/question-standard.md).
- **Layer 2 — Schema Validation, OMML Compilation & PDF Export:** [exam.schema.json](references/exam.schema.json), [pdf-export.md](references/pdf-export.md), [export_exam.py](tools/export_exam.py), and [math_omml.py](tools/math_omml.py).

## Key Features

- **Source-mapped multi-STEM authoring:** Maps chapters, headings, tables, and formulas across PDF (reconciling printed vs. file page numbers), DOCX, and PPTX inputs, with subject-specific guides for Mathematics, Programming, Statistical Data Analysis, and Databases.
- **Two built-in exam profiles (`practice` and `thpt-math`):** Supports flexible 1–4 part chapter drills (`practice`) and the official 2025 MOET High School Graduation Math mock format (`thpt-math`: 90 minutes, 12 `choice` + 4 `true_false` + 6 `short` questions).
- **Pure-Python KaTeX/LaTeX to Word OMML compiler:** [`tools/math_omml.py`](tools/math_omml.py) converts inline (`$...$`, `\(...\)`) and display (`$$...$$`, `\[...\]`) math—including fractions, matrices, integrals, roots, Greek symbols, and `\cancel` borders—into editable Word equations while keeping decimal commas as clean text runs.
- **Print-ready A4 layout engine:** Automatically selects 4-column, 2×2, or 1-column MCQ layouts based on visual formula width; locks table rows (`cantSplit` + repeating `tblHeader`); supports embedded figures (`image`, `image_width_mm`, `image_caption`), `after_table` prompts, framed paper codes, and `Trang X/Y` footers.
- **Post-export PDF inspection & per-page PNG previews:** `inspect_pdf` verifies portrait A4 dimensions, extractable text, all expected section headers, question counts, paper codes, table tokens, and end marker, while `--preview` outputs 144 DPI PNGs for visual sign-off.

## Getting Started & Agent Support

Requires Python `3.10+`, runtime packages in [`tools/requirements.txt`](tools/requirements.txt) (`python-docx`, `PyMuPDF`, `lxml`), and a local PDF renderer (**GenOffice** or **LibreOffice**, optional if exporting `.docx` only).

```bash
git clone https://github.com/Gokigenzo/build-math-test.git
cd build-math-test
python -m pip install -r tools/requirements.txt
python -B -m unittest discover -s tests -v
```

| AI Agent / IDE | Entry files | Integration |
| --- | --- | --- |
| **Antigravity / Claude Code** | [SKILL.md](SKILL.md), [practice-exam-builder/SKILL.md](practice-exam-builder/SKILL.md) | Open the repo as workspace or place the skill bundle in your global/project skills directory |
| **OpenAI Codex** | [SKILL.md](SKILL.md), [practice-exam-builder/agents/openai.yaml](practice-exam-builder/agents/openai.yaml) | Load as workspace skill pointing to `practice-exam-builder` |
| **Cursor / Gemini CLI** | [SKILL.md](SKILL.md), [references/pdf-export.md](references/pdf-export.md) | Reference `SKILL.md` and `references/pdf-export.md` in context when generating exams |

## Usage

```bash
# Export printable A4 PDF + per-page PNG previews
python -B tools/export_exam.py test-chuong-3/de-chuong-3.json out/de-chuong-3.pdf --preview out/preview

# Export editable Word (.docx) with native OMML equations
python -B tools/export_exam.py test-chuong-3/de-chuong-3.json out/de-chuong-3.docx

# Select a specific PDF renderer
python -B tools/export_exam.py exam.json exam.pdf --renderer libreoffice --preview preview

# Verify LaTeX-to-OMML parsing directly
python -B tools/math_omml.py --check "\int_{-1}^{1} (1+t)(t+t^2)\,dt = \frac{4}{3}"
```

See [references/exam.schema.json](references/exam.schema.json) and [references/pdf-export.md](references/pdf-export.md) for the full JSON specification.

## Limitations & Integrations

- **PDF Renderers:** `tools/export_exam.py` auto-detects **GenOffice** first, then **LibreOffice** (`soffice`/`libreoffice`). Install LibreOffice on Windows (`winget install TheDocumentFoundation.LibreOffice`), macOS (`brew install --cask libreoffice`), or Ubuntu/Debian (`sudo apt-get install -y libreoffice-writer fonts-liberation`).
- **Accounts & Quotas:** All Python tools run offline with zero API keys; token usage depends solely on the AI agent client used to author questions.
- **Current scope limits:**
  - `validate_exam` and `inspect_pdf` verify schema compliance and PDF integrity, not mathematical soundness or unique-solution proofs (no symbolic SymPy verifier yet); human/independent checking remains essential.
  - GenOffice `0.11.0` ignores diagonal strike lines on `<m:borderBox>` (`\cancel`, `\bcancel`, `\xcancel`) during PDF export and falls back to styled runs inside table cells (`table_math_mode="runs"`).
  - Linux systems without Microsoft core fonts typically substitute `Liberation Serif` for `Times New Roman`.
  - Automated diagram/plot generation, multi-code variant shuffling, and convex THPT 2025 rubric generators are not yet included.

## Data & Privacy

- All scripts in `tools/` execute locally with zero telemetry and stage temporary `.docx` builds inside isolated `TemporaryDirectory` folders.
- When authoring tests via cloud-hosted AI agents, attached textbooks or lecture slides are subject to your model provider's privacy terms — avoid uploading confidential or unreleased official exam papers.

## Contributing

- **Stack:** Python `3.10+`, `python-docx`, `PyMuPDF`, `lxml`, `unittest`, GenOffice / LibreOffice.
- **Run tests:** `python -B -m unittest discover -s tests -v` (`14/14` tests passing).
- **Research & Contributor Roadmap ([contributor/ROADMAP.md](contributor/ROADMAP.md)):** Synthesizes 14 peer-reviewed / arXiv papers (2023–2026) into three open contributor tracks:
  - *Phase 1 (`v0.2`):* Root `LICENSE`, GitHub Actions CI, sandboxed SymPy math verifier (`tools/verify_exam.py` via *SymCode* / *MathQ-Verify*), Error-First misconception distractors (*DiVERT*), and 2025 MOET convex Part II scoring rubrics (*THPT-Ladder*).
  - *Phase 2 (`v0.3`):* Unified `exam-master.json` splitter, `blueprint.json` specification matrix (*V-Math*), parametric multi-code shuffling (*GSM-Symbolic*), and programmatic figure rendering (`tools/render_figure.py`).
  - *Phase 3 (`v0.4+`):* 3-arm isolated evaluation harness in `evals/` (*SkillsBench*) and packaged skill releases.
- Report issues or open pull requests via [GitHub Issues](https://github.com/Gokigenzo/build-math-test/issues).

## Credits & License

- **Author:** Phung Xuan Bach ([Gokigenzo](https://github.com/Gokigenzo)) · [build-math-test](https://github.com/Gokigenzo/build-math-test).
- **Reused OMML Module:** [`tools/math_omml.py`](tools/math_omml.py) by Bùi Gia Huy ([bGiaHuy](https://github.com/bGiaHuy) / [vietnamese-docs-style](https://github.com/bGiaHuy/vietnamese-docs-style)), licensed under the **MIT License** ([tools/LICENSE.math-omml](tools/LICENSE.math-omml)).
- **References & Libraries:** Layout and exam format conventions follow Vietnam MOET's 2025 High School Graduation Math reference exam (Oct 2024) and `MAI391` course problem standards; built with `python-docx`, `PyMuPDF`, `lxml`, `GenOffice`, and `LibreOffice`.
- **License:** `tools/math_omml.py` is MIT-licensed ([tools/LICENSE.math-omml](tools/LICENSE.math-omml)); no root repository `LICENSE` file is currently declared.
