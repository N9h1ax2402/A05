# Bài thực hành trực tuyến — A05

Bộ bài làm hoàn chỉnh cho đề bài A05, sử dụng Python 3 (thư viện chuẩn) và `pytest` cho kiểm thử tự động.

## 1. Cấu trúc thư mục

```text
A05/
├── orders.csv               # Bài 1: dữ liệu đơn hàng đầu vào
├── report.txt               # Bài 1: báo cáo nháp ban đầu cần kiểm tra
├── clean_orders.py          # Bài 1: làm sạch dữ liệu orders.csv và xuất báo cáo
├── clean.csv                # Bài 1: 20 đơn hàng hợp lệ
├── excluded.csv             # Bài 1: 30 dòng bị loại kèm số dòng và lý do
├── summary.json             # Bài 1: tổng hợp đơn hợp lệ và doanh thu theo khách hàng
├── REPORT.md                # Bài 1: giải thích sai sót report.txt, đối chiếu và phân tích kinh doanh
├── sample_v1.json           # Bài 2: dữ liệu mẫu đầu vào cho phiên bản v1
├── starter_v1.py            # Bài 2: chương trình tính thanh toán phiên bản v1 (độc lập)
├── sample_v2.json           # Bài 3: dữ liệu mẫu đầu vào cho phiên bản v2
├── starter_v2.py            # Bài 3: chương trình tính thanh toán phiên bản v2 có eligible (độc lập)
├── README.md                # Hướng dẫn chạy, kết quả thực tế, thay đổi v1->v2, giả định và AI usage
└── tests/
    ├── conftest.py          # Cấu hình sys.path cho pytest
    ├── test_clean_orders.py # Kiểm thử Bài 1 và thứ tự ưu tiên loại trừ
    ├── test_v1.py           # Kiểm thử Bài 2 (biên, lỗi, batch hỗn hợp, CLI file/stdin)
    └── test_v2.py           # Kiểm thử Bài 3 (eligible, tương thích ngược với v1, CLI file/stdin)
```

---

## 2. Yêu cầu môi trường

- Python 3.10 trở lên (đã kiểm tra thực tế trên Python 3.13.9; mã nguồn chạy chính chỉ dùng thư viện chuẩn `csv`, `json`, `pathlib`, `re`, `sys`, `collections`, `typing`).
- `pytest` (cài đặt bằng `pip install pytest`; đã kiểm tra trên `pytest 9.0.1`) để chạy bộ kiểm thử tự động.

---

## 3. Hướng dẫn chạy

### Bài 1 — Làm sạch dữ liệu đơn hàng

```bash
python clean_orders.py
```

Có thể truyền đường dẫn file đầu vào và thư mục đầu ra tùy chọn:

```bash
python clean_orders.py orders.csv .
```

### Bài 2 — Tính thanh toán `starter_v1.py`

Đọc từ đường dẫn file JSON:

```bash
python starter_v1.py sample_v1.json
```

Đọc từ `stdin` (PowerShell / Bash):

```powershell
Get-Content sample_v1.json | python starter_v1.py
```

```bash
python starter_v1.py < sample_v1.json
```

### Bài 3 — Tính thanh toán `starter_v2.py`

Đọc từ đường dẫn file JSON:

```bash
python starter_v2.py sample_v2.json
```

Đọc từ `stdin`:

```powershell
Get-Content sample_v2.json | python starter_v2.py
```

```bash
python starter_v2.py < sample_v2.json
```

### Chạy bộ kiểm thử tự động

```bash
pytest -v
```

---

## 4. Kết quả chạy thực tế

### Kết quả Bài 1 (`python clean_orders.py`)

```text
Processed orders.csv: valid_orders=20, excluded_orders=30, revenue_vnd=9582500
```

Tóm tắt trong [summary.json](summary.json):

```json
{
  "valid_orders": 20,
  "revenue_vnd": 9582500,
  "revenue_by_customer": {
    "C01": 1070000,
    "C02": 2290000,
    "C03": 1620000,
    "C04": 1130000,
    "C05": 710000,
    "C06": 970000,
    "C07": 1792500
  }
}
```

Chi tiết phân tích sai sót `report.txt`, bảng cầu nối số liệu từ `24,470,150 VND` về `9,582,500 VND`, đánh giá lợi nhuận/ngân sách và dữ liệu cần bổ sung được trình bày đầy đủ trong [REPORT.md](REPORT.md).

### Kết quả `starter_v1.py` trên `sample_v1.json`

Lệnh `python starter_v1.py sample_v1.json` và `Get-Content sample_v1.json | python starter_v1.py` đều trả về:

```json
[{"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000}, {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001}, {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 529999}]
```

### Kết quả `starter_v2.py` trên `sample_v2.json`

Lệnh `python starter_v2.py sample_v2.json` và `Get-Content sample_v2.json | python starter_v2.py` đều trả về:

```json
[{"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000}, {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001}, {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 529999}]
```

### Kết quả `pytest -v`

```text
============================= 86 passed in 0.39s ==============================
```

Bao gồm:
- `tests/test_clean_orders.py`: 3 test cases (kiểm tra toàn bộ đầu ra thật trên `orders.csv`, thứ tự ưu tiên 5 lý do loại trừ, đơn giá trị `0` và bỏ qua khách không có đơn hợp lệ).
- `tests/test_v1.py`: 39 test cases (sample `sample_v1.json` qua file/`stdin`, 15 mốc biên tính giảm giá/làm tròn xuống/trần/miễn ship, 22 trường hợp đầu vào sai kiểu/giá trị, bỏ qua trường dư và mảng trộn hợp lệ + lỗi).
- `tests/test_v2.py`: 44 test cases (sample `sample_v2.json` qua file/`stdin`, 24 test đối chiếu tương thích ngược với `starter_v1.py` khi `eligible == subtotal`, 6 tình huống tách biệt `eligible < subtotal`, 12 trường hợp lỗi `eligible`/đầu vào sai, và mảng trộn).

---

## 5. Phần thay đổi từ `starter_v1.py` sang `starter_v2.py` và kiểm tra tương thích ngược

`starter_v1.py` và `starter_v2.py` được viết tách độc lập để giữ nguyên phiên bản `v1` không bị tác động và có thể so sánh trực tiếp thay đổi. Điểm khác biệt duy nhất giữa [starter_v1.py](starter_v1.py) và [starter_v2.py](starter_v2.py):

1. **Validate thêm trường bắt buộc `eligible`**:
   - Bắt buộc tồn tại khóa `"eligible"` trong mỗi phần tử.
   - Kiểm tra kiểu số nguyên thuần (`type(eligible) is int`, loại bỏ `bool`, `float`, `str`, `None`) và ràng buộc `0 <= eligible <= subtotal`. Nếu vi phạm, trả về `{"id": ..., "error": "INVALID_INPUT"}`.
2. **Chuyển điều kiện và công thức giảm giá tự động sang `eligible`**:
   - Ở `starter_v1.py`: xét `subtotal > 500_000` và tính `min((subtotal * 8) // 100, 90_000)`.
   - Ở `starter_v2.py`: xét `eligible > 500_000` và tính `min((eligible * 8) // 100, 90_000)`.
3. **Giữ nguyên phần dựa trên `subtotal` đầy đủ**:
   - Điều kiện miễn phí giao hàng (`subtotal >= 1_050_000`) và công thức `total = subtotal - automatic_discount - voucher_discount + shipping` vẫn dùng `subtotal` đầy đủ.
4. **Kiểm tra không làm hỏng hành vi cũ**:
   - Trong [tests/test_v2.py](tests/test_v2.py), hai nhóm test `test_v2_matches_v1_when_eligible_equals_subtotal` và `test_v2_invalid_matches_v1_when_eligible_equals_subtotal` đối chiếu trực tiếp `v2.evaluate_order` (khi gán `eligible = subtotal`) với `v1.evaluate_order` trên 16 mốc biên hợp lệ và 8 đầu vào lỗi, khẳng định đầu ra giống nhau tuyệt đối.

---

## 6. Cách kiểm tra và đối chiếu kết quả

- **Bài 1**:
  - Đối chiếu tổng số dòng: `20` dòng trong `clean.csv` + `30` dòng trong `excluded.csv` = `50` dòng dữ liệu trong `orders.csv`.
  - Đối chiếu chéo tổng doanh thu `clean.csv` với `summary.json["revenue_vnd"]` và tổng `revenue_by_customer` (`9,582,500 VND`).
  - Đối chiếu cầu nối toán học với `report.txt` (`24,470,150 -> 9,582,500 VND`) và kiểm tra các dòng biên `O012`, `O018`, `O024`, `O030`, `O006` trong [REPORT.md](REPORT.md).
- **Bài 2 & Bài 3**:
  - Tính toán bằng số nguyên thuần (`(x * 8) // 100`) để phép làm tròn xuống chính xác tuyệt đối, không bị sai số dấu phẩy động (ví dụ `500_001 * 8 // 100 = 40_000`).
  - Kiểm thử tự động toàn diện qua `pytest -v`, bao gồm kiểm tra chạy thật qua subprocess với cả tham số file lẫn `stdin`.

---

## 7. Giả định và giới hạn

1. **Validate `id` và phần tử trong `starter_v1.py` / `starter_v2.py` (validate phòng thủ)**:
   - Nếu một phần tử trong mảng JSON không phải object (`dict`), chương trình trả về `{"id": null, "error": "INVALID_INPUT"}` để không làm sập cả batch.
   - `id` bắt buộc là chuỗi không rỗng (`isinstance(id, str)` và `id.strip() != ""`); nếu sai trả về `{"id": raw_id_or_none, "error": "INVALID_INPUT"}`.
   - `starter_v1.py` và `starter_v2.py` không tự kiểm tra trùng lặp `id` trong cùng mảng đầu vào vì đề bài giả định `id` là chuỗi duy nhất.
2. **Định dạng JSON gốc trong `starter_v1.py` / `starter_v2.py`**:
   - Chương trình kỳ vọng đầu vào JSON gốc là một mảng (`list`). Nếu file/stdin không phải JSON hợp lệ hoặc không phải mảng, chương trình in thông báo lỗi ra `stderr` và thoát với mã lỗi `1`.
3. **Định dạng cột `amount` trong `clean_orders.py`**:
   - Với các dòng không trống và đạt bước kiểm tra `STATUS`, `clean_orders.py` parse `amount` dưới dạng số nguyên chặt (`-?\d+`) theo 5 mã lỗi đề bài quy định; nếu gặp chuỗi không phải số nguyên (trường hợp ngoài dữ liệu mẫu), hàm sẽ ném `ValueError` thay vì tự suy đoán hoặc sửa dữ liệu.
4. **Quy mô & ngữ cảnh dữ liệu**:
   - Đọc toàn bộ file vào bộ nhớ phù hợp với dữ liệu quy mô nhỏ/trung bình; chưa tối ưu streaming cho tệp hàng triệu dòng.

---

## 8. Cách sử dụng AI

### 1. Công cụ & Model đã dùng
- **Google Antigravity** với model **Gemini Hydrogen** và **Claude Opus 5.5** để hỗ trợ trong quá trình xây dựng mã nguồn, viết kiểm thử và hoàn thiện tài liệu.

### 2. Phạm vi sử dụng 
- **Bóc tách yêu cầu**: Tóm tắt các quy tắc và điều kiện biên từ `DE_BAI.md` thành checklist đối chiếu để tránh sót ràng buộc.
- **Tạo boilerplate & khung CLI**: Hỗ trợ sinh khung đọc/ghi CSV, JSON (`csv.DictReader`/`DictWriter`, đọc đầu vào qua tham số file hoặc `stdin`, xuất JSON chuẩn UTF-8).
- **Gợi ý & viết bộ kiểm thử tự động**: Hỗ trợ tạo nhanh các bộ test `@pytest.mark.parametrize` trong [tests/test_clean_orders.py](tests/test_clean_orders.py), [tests/test_v1.py](tests/test_v1.py), [tests/test_v2.py](tests/test_v2.py) (phủ mốc biên, lỗi kiểu dữ liệu và chạy thật qua `subprocess`).
- **Soạn nháp tài liệu**: Phác thảo bố cục trình bày và bảng biểu cho [REPORT.md](REPORT.md) và [README.md](README.md).

### 3. Phần tự chủ hoàn toàn 
- **Thiết kế kiến trúc & trade-offs**: Quyết định tách độc lập [starter_v1.py](starter_v1.py) và [starter_v2.py](starter_v2.py) thay vì gộp chung qua cờ cấu hình để giữ nguyên phiên bản `v1`, dễ đối chiếu diff và kiểm chứng tương thích ngược trực tiếp; lựa chọn chỉ dùng thư viện chuẩn Python cho phần chạy chính để tránh phụ thuộc môi trường ngoài.
- **Business logic cốt lõi**: Chốt thứ tự ưu tiên loại trừ `DUPLICATE -> STATUS -> MISSING_AMOUNT -> NEGATIVE_AMOUNT -> CURRENCY`, quy tắc giữ đơn giá trị `0` (`O030`) và quy đổi tỷ giá `1 USD = 24,500 VND` (`O006`) trong [clean_orders.py](clean_orders.py); chốt ranh giới chỉ áp dụng `eligible` cho giảm giá tự động trong khi miễn phí vận chuyển và tổng thanh toán vẫn dùng `subtotal` đầy đủ ở `v2`.
- **Xử lý edge cases & validate phòng thủ**: Tự quyết định cách xử lý an toàn khi phần tử mảng JSON không phải `dict` hoặc `id` rỗng/sai kiểu (trả `INVALID_INPUT` thay vì dừng cả batch), cũng như parse số nguyên chặt ở Bài 1 thay vì tự suy đoán dữ liệu lỗi.
- **Phân tích nghiệp vụ & phản biện báo cáo**: Tự xây dựng bảng cầu nối đối chiếu (Reconciliation Bridge) từ `24,470,150 VND` về `9,582,500 VND`, lập luận bác bỏ kết luận sai về lợi nhuận/ngân sách ưu đãi trong `report.txt` và đề xuất 3 nhóm dữ liệu cần thu thập thêm trong [REPORT.md](REPORT.md).

### 4. Kiểm chứng & Chỉnh sửa (Verification & Refinement)
- **Quy trình review**: Rà soát từng hàm và từng điều kiện rẽ nhánh so với đặc tả trong `DE_BAI.md`; chạy kiểm chứng trực tiếp trên dữ liệu thật (`orders.csv`, `sample_v1.json`, `sample_v2.json`), kiểm tra bảo toàn số dòng (`20 + 30 = 50`), đối chiếu chéo `clean.csv` với `summary.json`, lập bảng cầu nối với `report.txt`, và chạy toàn bộ `pytest -v` (86/86 tests đạt).
- **Các điểm cụ thể đã phát hiện và tự chỉnh sửa trong quá trình review**:
  1. **Loại bỏ sai số dấu phẩy động khi tính giảm giá 8% (`starter_v1.py`, `starter_v2.py`)**: Thay vì dùng phép nhân số thực như `int(subtotal * 0.08)` hoặc `math.floor(subtotal * 0.08)` (dễ gặp sai số IEEE 754 làm hụt `1 VND` ở một số mốc biên), đã chuyển sang số học nguyên thuần `(subtotal * 8) // 100` (và `(eligible * 8) // 100` ở `v2`), đồng thời bổ sung test ở các mốc biên `500_001`, `500_012`, `500_013`, `1_124_999`, `1_125_000`.
  2. **Chặn bẫy kiểu `bool` là lớp con của `int` trong Python (`starter_v1.py`, `starter_v2.py`)**: Cách kiểm tra thông thường `isinstance(value, int)` sẽ vô tình chấp nhận `True`/`False`, trái với yêu cầu loại bỏ boolean. Đã siết chặt bằng `type(value) is int` trong `_is_valid_int()` và thêm test kiểm chứng với `True`/`False` trên cả `subtotal`, `shipping` và `eligible`.
  3. **Khóa đúng thứ tự ghi nhận `seen_order_ids` trước các bước lọc khác (`clean_orders.py`)**: Nếu chỉ thêm `order_id` vào tập đã thấy sau khi dòng hợp lệ, các mã đơn bị loại ở lần đầu rồi lặp lại (như `O012`: dòng 12 bị `MISSING_AMOUNT`, dòng 30 lặp lại) sẽ bị gán sai lý do ở lần xuất hiện thứ hai thay vì `DUPLICATE`. Đã đặt bước kiểm tra và cập nhật `seen_order_ids` ngay đầu vòng lặp và khóa hành vi bằng `test_exclusion_reason_priority_order` trong [tests/test_clean_orders.py](tests/test_clean_orders.py).
