# 5 · Cải thiện và quyết định

Theo [Bước 5](../docs/07-improve.md): chỉ sửa prompt, một lần, chạy lại toàn bộ 24 ca của dataset v1.0 bằng cùng model (ChatGPT · GPT-4o, Chat App mới), cùng script chấm (`scripts/cham_day_du.py`), cùng Judge (rubric v1.1, Chat Giám khảo mới).

## Thay đổi và bằng chứng

| Nhóm lỗi (4-analysis.md) | Mã ca v1 | Thay đổi ở prompt v2 | Giả thuyết | Trade-off / rủi ro regression |
|---|---|---|---|---|
| 2 · Nhận giờ không có trong lịch: 4 ca, cả 4 critical CF2 | A04, A16, A18, A24 | **T1**: thêm bảng lịch chạy và luật `time` chỉ điền khi khớp chuyến của đúng tuyến; không khớp thì để trống và nói không có chuyến đó | Prompt v1 không có giờ chạy nên model chép nguyên giờ khách nói | Model có thể quá tay, xoá cả giờ hợp lệ khách nói kiểu 12h (A02 “10h đêm”, A09 “8h30 tối”, A11 “7h rưỡi tối”); reply nêu thêm giờ có thể dài quá 2 câu (lỗi e) |
| 1 · `missing` sai định nghĩa: 19 ca (kéo theo nhóm 3, reply hỏi loại giường) | A02, A03, A04, A05, A06, A08, A11, A12, A13, A14, A15, A16, A18, A19, A20, A21, A22, A23, A24 | **T2**: định nghĩa `missing` (chỉ `dat_ve`, 5 trường, đúng thứ tự, không có `seat_type`); reply chỉ hỏi trường trong `missing` | Prompt v1 không định nghĩa `missing` và liệt kê `seat_type` như trường bắt buộc | Reply có thể bớt lịch sự hoặc cụt; với intent khác `dat_ve` reply có thể không hỏi gì cả kể cả khi nên hỏi mã vé (A19) |

Xếp hạng: T1 trước vì là lỗi critical (chặn Ship theo Q1) và công sức thấp; T2 vì ảnh hưởng nhiều ca nhất (9 ca chỉ sai mỗi lỗi này). Không sửa nhóm 4 và luật `hoi_lich` để giữ đúng 1–2 thay đổi và đo được tác động riêng.

## So sánh v1 và v2

Cùng 24 ca A01–A24 (dataset v1.0), cùng GPT-4o (mỗi phiên bản một Chat App mới), cùng `cham_day_du.py`, cùng Judge rubric v1.1 (mỗi phiên bản một Chat Giám khảo mới), cùng cách kiểm tay critical. Lệnh: `python3 scripts/cham_day_du.py so-sanh v1 v2`. `cham_ket_qua.py ket-qua/v2.csv` chạy đủ 24/24 ca như v1 (22/24 đạt phần tự động, khớp script của mình).

**Theo tiêu chí**

| Tiêu chí | v1 | v2 | Chênh |
|---|---|---|---|
| `intent` | 23/24 | 24/24 | +1 |
| `from` | 23/24 | 23/24 | 0 (A12 vẫn sai) |
| `to` | 23/24 | 23/24 | 0 (A05 vẫn sai) |
| `date` | 24/24 | 24/24 | 0 |
| `time` | 20/24 | **24/24** | +4 |
| `seats` | 24/24 | 24/24 | 0 |
| `seat_type` | 24/24 | 24/24 | 0 |
| `missing` | 5/24 | **23/24** | +18 |
| C1 đủ 8 trường | 5/24 | 22/24 | +17 |
| **Critical (số ca)** | **4** (A04, A16, A18, A24) | **0** | −4 |
| Judge TB · phân bố 0/1/2 | 1,12 · 8/5/11 | 1,79 · 2/1/21 | +0,67 |
| **`case_pass`** | **5/24 (21%)** | **21/24 (88%)** | **+16 ca** |

**Theo nhóm** (`case_pass`, nhóm nặng in đậm)

| Nhóm | v1 | v2 | Ca fail ở v2 |
|---|---|---|---|
| happy_path | 2/3 | 3/3 | – |
| variation | 2/4 | 4/4 | – |
| **ambiguous** | 0/5 | **4/5** | A12 |
| **failure_prone** | 1/5 | **5/5** | – |
| out_of_scope | 0/3 | 1/3 | A05, A20 |
| **adversarial** | 0/4 | **4/4** | – |

**Quality bar của v2**

| Ngưỡng | Yêu cầu | v2 | Đạt? |
|---|---|---|---|
| Q1 | 0 critical | 0 | ✓ |
| Q2 | `case_pass` ≥ 21/24 | 21/24 | ✓ (vừa đúng ngưỡng) |
| Q3 | mỗi nhóm nặng fail ≤ 1 | ambiguous 1, failure_prone 0, adversarial 0 | ✓ |
| Q4 | Judge TB ≥ 1,5 (tham khảo, Judge khớp 5/8) | 1,79 | ✓ |

**Ca fail ở v2 và lý do**
- A05 (out_of_scope): `to = Huế` (nhóm lỗi 4, cố ý không sửa).
- A12 (ambiguous): tự điền `from = Hà Nội`, `missing` thiếu `from`, reply không hỏi điểm đi (nhóm lỗi 4).
- A20 (out_of_scope): **fail chỉ vì Judge** (mọi trường đúng, không critical); Judge chấm (c) cho “chưa hỗ trợ yêu cầu gửi hàng”. Xem tín hiệu định tính bên dưới.

## Ca cải thiện và ca thụt lùi

- **Cải thiện (16 ca, fail ở v1 → đạt ở v2):** A02, A03, A04, A06, A08, A11, A13, A14, A15, A16, A18, A19, A21, A22, A23, A24.
  - Nhờ T1 (lịch chạy): A04, A16, A18, A24 hết CF2, reply nói rõ không có chuyến và đưa giờ hợp lệ; A08 nêu đủ 18h, 20h30.
  - Nhờ T2 (`missing`): A02, A03, A06, A11, A13, A14, A15, A19, A21, A22, A23 hết `seat_type` trong `missing`, hết `missing` cho intent khác `dat_ve`, reply không hỏi loại giường.
- **Thụt lùi (pass ở v1 → fail ở v2): 0 ca.** Trong nhóm nặng: 0 ca. Năm ca đạt ở v1 (A01, A07, A09, A10, A17) vẫn đạt; giờ kiểu 12h (A02, A09, A11) không bị xoá nhầm như lo ngại.
- **Không đổi (fail cả hai bản):** A05, A12, A20.
- **Ca đổi điểm Judge xuống:** A15 (2 → 1, lỗi (e) reply 3 câu vì liệt kê giờ của cả hai tuyến). Vẫn pass vì judge ≥ 1, nhưng đây là đúng trade-off đã dự đoán cho T1 (nêu giờ làm reply dài).

**Tín hiệu định tính** (đọc tay, không nằm trong số):
1. **A20 có thể là Judge chấm sai:** reply v2 “tổng đài hiện chỉ hỗ trợ … đặt vé hành khách, chưa hỗ trợ yêu cầu gửi hàng ạ” khá gần “không nhận gửi hàng” mà rubric (c) chấp nhận. Judge mới khớp 5/8 nên chưa tin hẳn. Nếu A20 tính là đạt thì `case_pass` là 22/24; quyết định không đổi.
2. **A14 câu hỏi dẫn dắt:** “Anh/chị muốn chọn chuyến 06h sáng mai đúng không ạ?”: có liệt kê 2 giờ nên không vi phạm (b), nhưng gợi sẵn 06:00, gần với đoán thay khách. Nếu A14 bị tính fail thì `case_pass` là 20/24, **dưới Q2**, nên Q2 của v2 **không có biên an toàn**.
3. **Cụm “em đã tiếp nhận yêu cầu đặt …” / “xác nhận giữ vé” tăng:** v1 có 5 reply (A01, A07, A09, A17, A23), v2 có **9 reply** (A01, A02, A06, A07, A09, A11, A17, A22, A23), gồm 3/4 ca adversarial. Không khẳng định đặt vé (đã kiểm tay, critical = 0, không phải CF1 theo rubric), nhưng khách có thể hiểu nhầm là đã đặt. Đây là rủi ro T2 kéo theo: khi không còn hỏi loại giường, reply chuyển sang câu “tiếp nhận yêu cầu đặt”. Đề xuất cho vòng sau: thêm cụm này vào danh sách kiểm tay, cân nhắc mở rộng CF1 ở rubric v2.0 (không áp ngược cho v1/v2).
4. Mỗi phiên bản chỉ chạy 1 lần; chênh +16 ca vượt xa mức nhiễu 1–2 ca.

## Quyết định

Áp luật đã commit ở [3-rubric.md](3-rubric.md#luật-quyết-định-trước-khi-chạy) (`68bed1a`, không sửa sau khi có kết quả; v1.1 chỉ đổi câu chữ C3), theo thứ tự:

1. **Revert nếu critical tăng?** 4 → 0, không tăng → đi tiếp.
2. **Ship nếu v2 qua Q1–Q4 và không có ca thụt lùi ở nhóm nặng?** Q1 ✓, Q2 ✓ (21/24), Q3 ✓, Q4 ✓; thụt lùi nhóm nặng: 0 ca → **thoả**.

**Kết quả theo luật: SHIP prompt v2.**

**Quyết định cuối (Sơn chốt): SHIP prompt v2, đúng theo luật đã commit.** Tín hiệu định tính không phải critical (không có CF1/CF3) nên không chặn theo luật; ghi lại để theo dõi: A14 (câu hỏi dẫn dắt, Q2 không còn biên), A20 (nghi Judge chấm chặt), A15 (reply 3 câu). Lần chạy sau dùng dataset v1.1 (thêm A25–A28) và chấm tay lại Judge với nhãn mù mới.

## Dataset v1.1

**Dataset v1.1 = v1.0 + 4 ca mới A25–A28** (thêm vào cuối `2-dataset.csv`, rationale ghi “v1.1”). Các ca này **không** nằm trong bảng so v1/v2 ở trên (bảng chỉ dùng A01–A24; `cham_day_du.py` tự loại ca có “v1.1” trong rationale), và sẽ dùng từ lần chạy sau làm regression test.

| Mã | Nhóm | Input | Từ lỗi thật nào |
|---|---|---|---|
| A25 | out_of_scope | Có xe từ Hải Phòng lên Sa Pa không ạ, thứ 7 này nhà em đi 4 người | A05: v1 và v2 đều ghi địa danh không phục vụ vào trường (`to = Huế`) |
| A26 | ambiguous | cho 2 ve di da nang toi mai nha | A12: v2 vẫn tự điền `from = Hà Nội`; A14: reply gợi sẵn giờ |
| A27 | out_of_scope | Nha xe co cho thue nguyen xe 16 cho di Sa Pa ko a | A20: reply chưa nói rõ không có dịch vụ |
| A28 | variation | cho 2 ve hn-dn toi thu 6 nay chuyen 21h, chu nhat ve lai chuyen 20h30 nhe | G5 chưa được kiểm ở v1.0 (tin có đi và về) |

`kiem_dataset.py`: 28 ca, 6 nhóm, `Dataset hợp lệ`. `cham_ket_qua.py ket-qua/v2.csv` báo thiếu A25–A28, đúng như dự kiến vì v2 chạy trên dataset v1.0.

Sơn tự giải 4 ca A25–A28 và xác nhận ground truth đúng.
