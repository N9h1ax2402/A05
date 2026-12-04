# Báo cáo Phân tích Dữ liệu Đơn hàng — Bài 1 (A05)

## 1. Tóm tắt kết quả sau làm sạch

Sau khi xử lý [orders.csv](orders.csv) bằng [clean_orders.py](clean_orders.py) theo đúng thứ tự ưu tiên quy tắc của đề bài, kết quả thu được như sau:

| Chỉ tiêu | Báo cáo nháp (`report.txt`) | Sau làm sạch (`summary.json`) | Chênh lệch |
| --- | ---: | ---: | ---: |
| Tổng số dòng dữ liệu | 50 | 20 đơn hợp lệ + 30 đơn bị loại | -30 đơn hợp lệ |
| Tổng doanh thu (VND) | 24,470,150 | 9,582,500 | -14,887,650 |
| Khách hàng doanh thu cao nhất | C04 (theo tổng thô chưa lọc) | C02 (2,290,000 VND) | Đổi thứ hạng |

Chi tiết đầu ra được lưu tại [clean.csv](clean.csv), [excluded.csv](excluded.csv) và [summary.json](summary.json).

---

## 2. Giải thích các sai sót trong `report.txt`

Báo cáo nháp [report.txt](report.txt) ghi: *"số dòng = 50; doanh thu = 24,470,150 VND (cộng trực tiếp cột amount)"*. Cách tổng hợp này mắc 5 nhóm sai sót nghiêm trọng về chất lượng dữ liệu và nghiệp vụ kế toán:

1. **Cộng gộp cả 22 đơn chưa hoàn tất (`STATUS`)**:
   - Báo cáo nháp tính cả đơn ở trạng thái `CANCELLED` (7 đơn, tổng `5,450,000`), `PENDING` (8 đơn, tổng `4,560,000`) và `REFUNDED` (7 đơn, tổng `3,940,000`).
   - Theo quy tắc chỉ ghi nhận doanh thu với trạng thái `COMPLETED`, phần cộng thừa này lên tới `13,950,000 VND`.
2. **Không loại 5 dòng trùng lặp `order_id` (`DUPLICATE`)**:
   - Các mã đơn `O012` (dòng 30), `O030` (dòng 33), `O002` (dòng 38, `+620,000`), `O001` (dòng 39, `+930,000`) và `O006` (dòng 50, `+25`) bị đếm lặp 2 lần, làm thổi phồng thêm `1,550,025` vào tổng thô.
   - Lưu ý đặc biệt với `O012`: dòng 12 bị loại do `MISSING_AMOUNT`, nhưng vẫn được ghi nhận là đã xuất hiện nên dòng 30 bị loại với lý do `DUPLICATE` theo đúng ưu tiên quy tắc.
3. **Không loại đơn thiếu số tiền (`MISSING_AMOUNT`) và số tiền âm (`NEGATIVE_AMOUNT`)**:
   - Dòng 12 (`O012`) bị trống cột `amount` — tuy không làm tăng tổng cộng gộp nhưng vẫn bị báo cáo nháp đếm vào con số "50 dòng" thay vì loại bỏ.
   - Dòng 21 (`O018`) có `amount = -100` (vi phạm điều kiện số nguyên không âm) bị trừ trực tiếp `-100` vào tổng thô.
   - Ngược lại, dòng 25 (`O030`, `COMPLETED`, `0 VND`) là đơn hợp lệ với giá trị `0` và được giữ lại trong `clean.csv`.
4. **Không loại đơn sử dụng tiền tệ không hỗ trợ (`CURRENCY`)**:
   - Dòng 23 (`O024`) có `amount = 200`, `currency = EUR`. Hệ thống chỉ hỗ trợ `VND` và `USD`, nhưng báo cáo nháp cộng thẳng `200` vào tổng VND.
5. **Không quy đổi ngoại tệ `USD` sang `VND`**:
   - Dòng 43 (`O006`) có `amount = 25`, `currency = USD`. Với tỷ giá `1 USD = 24,500 VND`, doanh thu thực tế là `612,500 VND`, nhưng báo cáo nháp chỉ cộng `25` (thiếu `612,475 VND`).

### Bảng cầu nối đối chiếu (Reconciliation Bridge)

| Hạng mục điều chỉnh | Số dòng | Tác động (VND / đơn vị gốc) | Số dư lũy kế |
| --- | ---: | ---: | ---: |
| Tổng thô theo `report.txt` (cộng trực tiếp cột `amount`) | 50 | - | 24,470,150 |
| (-) Loại đơn sai trạng thái (`STATUS`: 7 CANCELLED, 8 PENDING, 7 REFUNDED) | -22 | -13,950,000 | 10,520,150 |
| (-) Loại dòng trùng `order_id` (`DUPLICATE`: O012, O030, O002, O001, O006) | -5 | -1,550,025 | 8,970,125 |
| (-) Loại dòng thiếu số tiền (`MISSING_AMOUNT`: O012 dòng 12) | -1 | 0 | 8,970,125 |
| (-) Loại dòng số âm (`NEGATIVE_AMOUNT`: O018 dòng 21, `amount = -100`) | -1 | +100 | 8,970,225 |
| (-) Loại dòng tiền tệ không hỗ trợ (`CURRENCY`: O024 dòng 23, `200 EUR`) | -1 | -200 | 8,970,025 |
| (+) Quy đổi `USD` sang `VND` (`O006` dòng 43: `25 * 24,500 - 25`) | (1 hợp lệ) | +612,475 | **9,582,500** |
| **Tổng kết sau làm sạch (`summary.json`)** | **20** | - | **9,582,500** |

---

## 3. Khách hàng có doanh thu cao nhất

Phân bổ doanh thu sạch theo từng khách hàng (chỉ tính các khách hàng có đơn hợp lệ):

| Khách hàng | Số đơn hợp lệ | Doanh thu sạch (VND) | Tỷ trọng doanh thu | Tổng thô chưa lọc (tham chiếu) |
| --- | ---: | ---: | ---: | ---: |
| **C02** | **4** | **2,290,000** | **23.90%** | 4,490,000 |
| C07 | 3 | 1,792,500 | 18.71% | 2,810,050 |
| C03 | 4 | 1,620,000 | 16.91% | 3,920,000 |
| C04 | 2 | 1,130,000 | 11.79% | 4,530,200 |
| C01 | 3 | 1,070,000 | 11.17% | 2,720,000 |
| C06 | 2 | 970,000 | 10.12% | 2,940,000 |
| C05 | 2 | 710,000 | 7.41% | 3,059,900 |
| **Tổng** | **20** | **9,582,500** | **100.00%** | **24,470,150** |

- **Khách hàng có doanh thu cao nhất sau làm sạch là `C02` với `2,290,000 VND`** (chiếm 23.90% tổng doanh thu sạch, gồm 4 đơn: `O043`, `O001`, `O036`, `O008`).
- Trong khi đó, nếu cộng thô chưa làm sạch, `C04` đứng đầu (`4,530,200`) vì gộp cả các đơn `CANCELLED`, `PENDING`, `REFUNDED` và `200 EUR`. Việc dùng dữ liệu thô sẽ dẫn đến chọn sai hoàn toàn đối tượng khách hàng dẫn đầu.

---

## 4. Khả năng xác định lợi nhuận và phân bổ ngân sách ưu đãi

Kết luận trong `report.txt` (*"khách hàng có doanh thu cao nhất là khách hàng có lợi nhuận cao nhất; nên cấp toàn bộ ngân sách ưu đãi cho khách hàng đó"*) là **sai về mặt phân tích kinh doanh**:

1. **Không thể xác định lợi nhuận từ bộ dữ liệu này**:
   - Tập dữ liệu chỉ ghi nhận doanh thu (`amount`, `currency`) và trạng thái đơn hàng, hoàn toàn thiếu thông tin chi phí.
   - Doanh thu cao không đồng nghĩa với lợi nhuận cao: một khách hàng có thể mua các sản phẩm biên lợi nhuận rất thấp, sử dụng nhiều mã giảm giá, phát sinh chi phí vận chuyển/xử lý đổi trả cao, hoặc có tỷ lệ hủy/hoàn đơn cao làm ăn mòn lợi nhuận thực tế.
2. **Không thể và không nên cấp toàn bộ ngân sách ưu đãi cho `C02`**:
   - **Thiếu căn cứ hiệu quả biên (incrementality / uplift)**: `C02` đang mua hàng đều đặn (4 đơn hợp lệ); dồn toàn bộ ưu đãi cho `C02` có nguy cơ trợ giá cho các đơn hàng mà họ vốn dĩ vẫn sẽ mua mà không cần khuyến mãi.
   - **Rủi ro tập trung quá mức**: `C02` chỉ chiếm 23.90% doanh thu; bỏ qua 76.10% doanh thu còn lại từ 6 khách hàng khác (`C07`, `C03`, `C04`, `C01`, `C06`, `C05`) sẽ làm mất cơ hội tăng tần suất mua hoặc giữ chân nhóm khách hàng tiềm năng (ví dụ `C07` có giá trị trung bình mỗi đơn khá cao: `597,500 VND/đơn`).
   - **Chưa tính chi phí cơ hội và mục tiêu chiến dịch**: Phân bổ ngân sách ưu đãi phải dựa trên biên lợi nhuận đóng góp (contribution margin), độ nhạy giá và mục tiêu tăng trưởng (giữ chân hay mở rộng), không dựa trên doanh thu gộp đơn thuần.

---

## 5. Dữ liệu cần thu thập thêm

Để tính đúng lợi nhuận theo khách hàng và ra quyết định phân bổ ngân sách ưu đãi có cơ sở, cần bổ sung 3 nhóm dữ liệu:

1. **Dữ liệu chi phí & lợi nhuận theo đơn hàng**:
   - Giá vốn hàng bán (COGS) theo từng sản phẩm/đơn hàng.
   - Chi phí khuyến mãi/chiết khấu/voucher đã áp dụng trên từng đơn (xác định doanh thu thuần so với giá niêm yết).
   - Chi phí vận chuyển thực tế (phần doanh nghiệp bù ship), phí cổng thanh toán/sàn, chi phí đóng gói và chi phí xử lý hoàn/hủy.
2. **Dữ liệu hành vi & giá trị vòng đời khách hàng**:
   - Thời điểm giao dịch (`order_date`) để phân tích RFM (Recency, Frequency, Monetary) và xu hướng mua gần đây.
   - Danh mục sản phẩm/SKU đã mua để phân biệt khách mua hàng biên lợi nhuận cao hay hàng xả kho.
   - Lịch sử phản hồi với các chiến dịch ưu đãi trước đây (tỷ lệ quy đổi khi có/không có ưu đãi để đo incremental lift).
3. **Thông số ràng buộc chiến dịch**:
   - Tổng ngân sách ưu đãi khả dụng, tỷ suất hoàn vốn mục tiêu (ROI / ROAS tối thiểu), và mục tiêu ưu tiên (tăng tần suất mua, tăng giá trị đơn trung bình AOV, hay kích hoạt lại khách có nguy cơ rời bỏ).

---

## 6. Cách đối chiếu và kiểm tra kết quả

Quá trình đối chiếu được thực hiện qua 5 lớp kiểm tra độc lập:

1. **Kiểm tra bảo toàn số dòng**:
   - `orders.csv` có 51 dòng (1 header + 50 dòng dữ liệu).
   - `clean.csv` (20 dòng dữ liệu) + `excluded.csv` (30 dòng dữ liệu) = 50 dòng, không thất thoát hay trùng sót dòng nào.
2. **Đối chiếu chéo giữa `clean.csv` và `summary.json`**:
   - Cộng trực tiếp cột `revenue_vnd` trong `clean.csv` cho tổng `9,582,500`, khớp tuyệt đối với `summary.json["revenue_vnd"]`.
   - Tổng các giá trị trong `revenue_by_customer` (`1,070,000 + 2,290,000 + 1,620,000 + 1,130,000 + 710,000 + 970,000 + 1,792,500`) bằng đúng `9,582,500`.
3. **Đối chiếu cầu nối với `report.txt`**:
   - Xác minh bằng script độc lập: tổng thô `24,470,150` trừ các khoản bị loại và cộng chênh lệch tỷ giá `USD` cho ra đúng `9,582,500` (bảng mục 2).
4. **Kiểm tra thủ công các dòng biên đặc biệt**:
   - `O012`: dòng 12 -> `MISSING_AMOUNT`; dòng 30 -> `DUPLICATE`.
   - `O018`: dòng 21 (`-100`) -> `NEGATIVE_AMOUNT`.
   - `O024`: dòng 23 (`200 EUR`) -> `CURRENCY`.
   - `O030`: dòng 25 (`0 VND`) -> hợp lệ trong `clean.csv`; dòng 33 -> `DUPLICATE`.
   - `O006`: dòng 43 (`25 USD`) -> `612,500 VND` trong `clean.csv`; dòng 50 -> `DUPLICATE`.
5. **Kiểm thử tự động (`pytest`)**:
   - Bộ test [tests/test_clean_orders.py](tests/test_clean_orders.py) kiểm tra cả dữ liệu thực tế `orders.csv` lẫn thứ tự ưu tiên lý do loại trừ trên dữ liệu giả lập đa lỗi.
