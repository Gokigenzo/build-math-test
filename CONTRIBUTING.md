# Đóng góp cho build-math-test / Contributing to build-math-test

Cảm ơn bạn đã quan tâm đóng góp cho **build-math-test**! / Thank you for your interest in contributing to **build-math-test**!

---

## Tiếng Việt

### 1. Báo lỗi & Đề xuất tính năng (Issue First)

- **Báo lỗi (Bug):** Mở Issue tại [GitHub Issues](https://github.com/Gokigenzo/build-math-test/issues) kèm tệp JSON tái hiện tối giản, lệnh CLI đã chạy và thông báo lỗi.
- **Tính năng mới / thay đổi schema hoặc skill:** Mở Issue thảo luận trước khi viết code lớn để đảm bảo đồng bộ với lộ trình tại [`contributor/ROADMAP.md`](contributor/ROADMAP.md).

### 2. Thiết lập môi trường phát triển

```bash
git clone https://github.com/<your-username>/build-math-test.git
cd build-math-test
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r tools/requirements.txt
python -B -m unittest discover -s tests -v
```

### 3. Quy chuẩn Pull Request

- Tạo nhánh mới từ `main` với tên rõ ràng (`feat/...`, `fix/...`, `docs/...`).
- Mỗi PR chỉ tập trung vào một vấn đề hoặc tính năng cụ thể và liên kết Issue (`Closes #<issue-number>`).
- Ưu tiên **squash commits** gọn gàng, mô tả rõ *thay đổi gì và vì sao*.
- Toàn bộ unit test trong `tests/` phải đạt (`python -B -m unittest discover -s tests -v`). Tính năng mới hoặc bản sửa lỗi trong `tools/` cần kèm unit test tự chứa (self-contained, không phụ thuộc mạng hay tệp đề mẫu ngoài).
- Giữ công cụ chạy **100% offline** và tương thích Windows / macOS / Linux.
- **Không** commit các tệp đề chạy thử, bản nháp PDF/MD cá nhân hoặc thư mục cache (`__pycache__/`, `.venv/`). Nếu đầu ra mẫu thực sự cần thiết cho repo, hãy đặt trong `output/` (hoặc `docs/images/` cho ảnh minh họa tài liệu).

---

## English

### 1. Open an Issue First

- **Bug reports:** Open an issue on [GitHub Issues](https://github.com/Gokigenzo/build-math-test/issues) with a minimal reproducible JSON, exact CLI command, and error output.
- **New features / schema or skill changes:** Discuss the design in an issue first to stay aligned with [`contributor/ROADMAP.md`](contributor/ROADMAP.md).

### 2. Development Setup

```bash
git clone https://github.com/<your-username>/build-math-test.git
cd build-math-test
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r tools/requirements.txt
python -B -m unittest discover -s tests -v
```

### 3. Pull Request Guidelines

- Branch from `main` using descriptive names (`feat/...`, `fix/...`, `docs/...`).
- Keep each PR focused on a single scope and reference the related issue (`Closes #<issue-number>`).
- Prefer **squashed commits** with clear commit messages explaining *what* changed and *why*.
- Ensure all unit tests pass (`python -B -m unittest discover -s tests -v`), and add self-contained offline tests for new features or bug fixes in `tools/`.
- Keep all CLI tools **100% offline** and cross-platform (Windows, macOS, Linux).
- Do **not** commit ad-hoc generated exams, trial PDFs/MDs, or caches (`__pycache__/`, `.venv/`). Place genuinely needed sample outputs in `output/` (or `docs/images/` for documentation visuals).
