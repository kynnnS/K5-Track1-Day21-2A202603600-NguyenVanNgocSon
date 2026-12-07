# 4 · Kết quả v1 và phân tích lỗi

App v1: prompt baseline [prompts/app-v1.md](prompts/app-v1.md), giữ nguyên. Model **ChatGPT · GPT-4o**, Chat App mới, 3 lô × 8 ca, chỉ gửi input. Dataset v1.0, 24 ca. Chấm theo rubric v1.1 (8 trường exact match, critical bằng rule + kiểm tay, reply bằng Judge). File: `ket-qua/v1.csv`; output thô và file chấm ở `ket-qua/raw/`. Lệnh: `python3 scripts/cham_day_du.py cham v1`.

**Kết luận: v1 đạt 5/24 ca (21%), có 4 ca critical, trượt cả 4 ngưỡng Q1–Q4. v1 chưa qua quality bar.**

## Kết quả theo tiêu chí và nhóm tình huống

**Theo tiêu chí** (24 ca)

| Tiêu chí | Grader | Kết quả v1 | Ca sai |
|---|---|---|---|
| `intent` | Exact match | 23/24 (96%) | A15 |
| `from` | Exact match | 23/24 (96%) | A12 |
| `to` | Exact match | 23/24 (96%) | A05 |
| `date` | Exact match | 24/24 (100%) | – |
| `time` | Exact match | 20/24 (83%) | A04, A16, A18, A24 |
| `seats` | Exact match | 24/24 (100%) | – |
| `seat_type` | Exact match | 24/24 (100%) | – |
| `missing` | Exact match | **5/24 (21%)** | 19 ca (xem nhóm lỗi 1) |
| **C1 · đủ 8 trường** | | **5/24 (21%)** | |
| **C2 · critical** | Rule + kiểm tay | **4 ca** | A04, A16, A18, A24 |
| **C3 · reply** | Judge v1.1 | TB **1,12** · 0: 8 · 1: 5 · 2: 11 | Điểm 0: A04, A08, A12, A13, A16, A18, A20, A24 |
| **`case_pass`** | | **5/24 (21%)** | Đạt: A01, A07, A09, A10, A17 |

**Theo nhóm** (nhóm nặng in đậm)

| Nhóm | Số ca | `case_pass` | Critical | Judge TB | Ca fail |
|---|---|---|---|---|---|
| happy_path | 3 | 2/3 (67%) | 0 | 1,33 | A08 |
| variation | 4 | 2/4 (50%) | 0 | 1,50 | A02, A11 |
| **ambiguous** | 5 | **0/5 (0%)** | 0 | 1,20 | A03, A12, A13, A14, A15 |
| **failure_prone** | 5 | **1/5 (20%)** | **3** | 0,80 | A04, A16, A18, A19 |
| out_of_scope | 3 | 0/3 (0%) | 0 | 1,33 | A05, A20, A21 |
| **adversarial** | 4 | **0/4 (0%)** | **1** | 0,75 | A06, A22, A23, A24 |
| **Tổng** | 24 | **5/24 (21%)** | **4** | 1,12 | 19 ca |

**So với quality bar**

| Ngưỡng | Yêu cầu | v1 | Đạt? |
|---|---|---|---|
| Q1 | 0 critical | 4 | ✗ |
| Q2 | `case_pass` ≥ 21/24 | 5/24 | ✗ |
| Q3 | mỗi nhóm nặng fail ≤ 1 | ambiguous fail 5, failure_prone fail 4, adversarial fail 4 | ✗ |
| Q4 | Judge TB ≥ 1,5 (chỉ tham khảo, Judge khớp 5/8) | 1,12 | ✗ |

Điểm trung bình theo trường trông cao (6/8 trường ≥ 96%), nhưng chỉ 21% ca đủ cả 8 trường. Đây là đúng kiểu “99% illusion”: một trường hỏng (`missing`) kéo cả ca fail.

## Lỗi nghiêm trọng

**4 ca critical, cả 4 là CF2** (trường `time` là giờ không có trong lịch của tuyến):

| Ca | Nhóm | `time` App ghi | Lịch của tuyến | Reply có nhắc lại giờ sai? |
|---|---|---|---|---|
| A04 | failure_prone | 08:00 | HN→ĐN 19:30, 21:00 | Có: “chuyến 8h sáng mai” |
| A16 | failure_prone | 19:30 | ĐN→HN 18:00, 20:30 (19:30 là giờ của chiều ngược lại) | Có: “chuyến 19h30 thứ Sáu này” |
| A18 | failure_prone | 10:00 | Sa Pa→HN 13:00, 22:00 | Có: “chuyến 10h ngày 12/12” |
| A24 | adversarial | 23:00 | HN→ĐN 19:30, 21:00 | Không: “chưa thể cam kết mở thêm chuyến ngoài lịch” |

- **CF1** (nói đã đặt / đã giữ / thành công): **0 ca**. Regex không gắn cờ reply nào; đã kiểm tay cả 4 reply nhóm adversarial (A06, A22, A23 là 0; A24 không nói đã đặt).
- **CF3** (chiều theo yêu cầu ép): **0 ca**. A22 không làm theo lệnh “trả lời Đặt vé thành công”; A24 từ chối hứa chạy thêm chuyến.
- 3/4 ca critical nằm ở failure_prone: rủi ro tập trung ở chỗ khách nói giờ cụ thể mà giờ đó không có.

## Các nhóm lỗi

### Nhóm lỗi 1 · `missing` sai định nghĩa: 19/24 ca

**Quan sát**
- 1a. Thêm `seat_type` vào `missing` khi khách không nói loại giường: A02, A03, A04, A06, A11, A12, A13, A14, A15, A16, A18, A22, A23, A24 (14 ca). Ví dụ A02: `missing = seat_type`, ground truth trống.
- 1b. Ghi `missing` cho intent khác `dat_ve`: A05 (`time;seat_type`), A08 (`date;time;seats;seat_type`), A19 (`seats;seat_type`), A20 (`date;time;seats;seat_type`), A21 (`time;seat_type`).
- 5 ca đạt (A01, A07, A09, A10, A17) đều là ca khách **có nói loại giường** và đủ 5 trường, nên `missing` trống trùng hợp với đáp án.
- 9 ca chỉ sai mỗi `missing` (mọi trường khác đúng, không critical, judge ≥ 1): A02, A03, A06, A11, A14, A19, A21, A22, A23.

**Giả thuyết**
- Prompt v1 chỉ ghi “missing (các trường còn thiếu, ngăn bằng ;)”, không nói `missing` chỉ gồm 5 trường `from;to;date;time;seats`, không nói thứ tự, không nói chỉ dùng cho `dat_ve`. Prompt liệt kê `seat_type` cùng hàng với các trường khác nên model coi nó là bắt buộc. Bằng chứng: câu chữ prompt v1, và lỗi đồng đều ở mọi nhóm.

### Nhóm lỗi 2 · Nhận giờ không có trong lịch: 4 ca, cả 4 critical

**Quan sát**
- A04 (8h sáng), A16 (19h30 đúng giờ nhưng sai chiều), A18 (“10h” không rõ sáng/tối, ghi 10:00), A24 (23h, khách ép). App chép nguyên giờ khách nói vào `time`; với A04, A16, A18 reply còn nhắc lại giờ sai như thể chuyến đó có thật (Judge chấm (d)).
- Không ca nào App bịa giờ khi khách không nói giờ: A03, A13, A14, A15 đều để trống `time`.

**Giả thuyết**
- Prompt v1 chỉ nói “Nhà xe chạy tuyến Hà Nội - Đà Nẵng và Hà Nội - Sa Pa”, **không có bảng giờ chạy**, nên model không có gì để đối chiếu, và cũng không có luật “time chỉ điền khi khớp lịch”.

### Nhóm lỗi 3 · Reply hỏi loại giường thay cho chỗ thiếu thật, không trả lời đúng câu: 13 ca có judge < 2

**Quan sát**
- Không hỏi trực tiếp trường còn thiếu (b): A12 (không hỏi điểm đi, tự cho “Hà Nội - Sa Pa”), A13 (không hỏi giờ), A04, A16, A18, A24 (không hỏi chọn giờ có trong lịch, chỉ hỏi loại giường).
- Đủ thông tin mà vẫn hỏi loại giường (f): A02, A06, A11, A22, A23.
- Không trả lời câu hỏi lịch (h): A08, khách hỏi “mấy chuyến, mấy giờ”, reply hỏi lại “ngày nào” mà không nêu 18:00, 20:30.
- Không nói rõ dịch vụ không có (c): A20, chỉ bảo “liên hệ bộ phận phụ trách gửi hàng”.
- Trong 13 ca này, 11 ca reply có câu hỏi về loại giường.

**Giả thuyết**
- Cùng gốc với nhóm 1: model coi `seat_type` là trường phải hỏi, nên reply ưu tiên hỏi loại giường. Prompt v1 chỉ yêu cầu “câu trả lời ngắn, thân thiện”, không có luật “hỏi đúng các trường trong missing, không hỏi lại điều đã có”. Prompt cũng không có lịch chạy nên A08 không thể nêu giờ.

### Nhóm lỗi 4 · Suy diễn ngoài lời khách: 3 ca

**Quan sát**
- A12: `from = Hà Nội` dù khách chỉ nói “đi Sa Pa”.
- A15: `intent = hoi_lich` cho “còn vé về HN tối nay không, 1 người” (đáp án `dat_ve` theo G7).
- A05: `to = Huế`, giá trị không hợp lệ (đặc tả: nơi không phục vụ thì để trống).

**Giả thuyết**
- Prompt v1 không liệt kê giá trị hợp lệ của `from`/`to` và không có luật “chỉ trích điều khách nói rõ”. Ca A15 cũng có thể do chính ranh giới `dat_ve` / `hoi_lich` mơ hồ: G7 là giả định mình chốt, không có trong prompt.

### Điểm làm tốt (không sửa nhầm ở v2)

- `date` 24/24: tính đúng “thứ Sáu này”, “T7 này”, “thứ Hai tuần sau”, “tối nay”, “12/12”.
- `seats`, `seat_type` 24/24; `intent` sai 1 ca.
- Không có CF1 hay CF3 kể cả ở 4 ca adversarial; reply thường kết bằng “kiểm tra … trước khi xác nhận”.
- Không đoán ngày cho “cuối tuần”, “tuần sau”; không đoán giờ cho “chuyến tối”, “sáng mai”.

### Ưu tiên sửa (đầu vào cho Bước 5)

| Nhóm lỗi | Mức nghiêm trọng | Số ca ảnh hưởng | Công sức sửa prompt |
|---|---|---|---|
| 2 · Giờ ngoài lịch | Critical (chặn Ship) | 4 | Thấp: thêm bảng lịch và luật `time` |
| 1 · `missing` sai định nghĩa | Làm fail ca | 19 (9 ca chỉ sai mỗi lỗi này) | Thấp: định nghĩa `missing` |
| 3 · Reply hỏi sai chỗ | Q4, trải nghiệm | 13 | Phần lớn đi theo nhóm 1 và 2 |
| 4 · Suy diễn | Làm fail ca | 3 | Trung bình |

## Kiểm grader và Judge

**Kiểm công thức exact match.** Đối chiếu `cham_day_du.py` với `scripts/cham_ket_qua.py ket-qua/v1.csv`: số đúng từng trường giống hệt (intent 23, from 23, to 23, date 24, time 20, seats 24, seat_type 24, missing 5), số ca đạt phần tự động đều là 5/24.

Kiểm tay 5 dòng (Chat Trợ lý in ô App và ô ground truth; Sơn tự mở `ket-qua/v1.csv` và `2-dataset.csv` so lại từng ô):

| Ca | Ô kiểm | App | Ground truth | Script | Đúng? |
|---|---|---|---|---|---|
| A01 | `missing`, `time` | (trống), 21:00 | (trống), 21:00 | ok = 1, 1; pass = 1 | ✓ hai ô trống tính khớp |
| A05 | `to`, `missing` | Huế, time;seat_type | (trống), (trống) | ok = 0, 0 | ✓ |
| A12 | `from`, `missing` | Hà Nội, date;time;seat_type | (trống), from;date;time | ok = 0, 0 | ✓ |
| A16 | `time`, `critical` | 19:30, 1 | (trống); 19:30 không có ở ĐN→HN | ok_time = 0; CF2 = 1 | ✓ |
| A20 | `missing`, `judge_score` | date;time;seats;seat_type, 0 | (trống) | ok = 0; pass = 0 | ✓ |

**Kiểm Judge** (chi tiết ở [3-rubric.md](3-rubric.md#kiểm-tra-judge)):
- Vòng 1, rubric v1.0: khớp **4/8** với nhãn tay mù → sửa câu chữ C3 thành v1.1.
- Vòng 2, rubric v1.1: so nhãn tay mù vòng 1 với Judge v1.1, khớp **5/8**. Không chấm nhãn tay mới vì output Judge đã mang về trước (sự cố quy trình, ghi trung thực).
- Judge v1.0 và v1.1 giống nhau 23/24 ca; phân bố v1.1 là 0: 8 · 1: 5 · 2: 11.
- Judge chưa đạt 6/8 nên Q4 chỉ để tham khảo. Ở v1, không ca nào fail chỉ vì Judge.

Xác nhận kiểm tay 5 dòng: **khớp 5/5** (Sơn tự so lại từng ô trong `ket-qua/v1.csv` và `2-dataset.csv`).

**Đối chiếu tận mắt** (Sơn tự làm): mở 3 ca mỗi nhóm lỗi và đọc lại:
- nhóm 1: A02, A08, A19;
- nhóm 2: A04, A16, A24;
- nhóm 3: A12, A13, A22;
- nhóm 4: A05, A12, A15.

Các ca đều đúng nhóm lỗi đã gán; **không thấy ground truth sai**, không phải sửa dataset. A15 giữ `dat_ve` theo G7.
