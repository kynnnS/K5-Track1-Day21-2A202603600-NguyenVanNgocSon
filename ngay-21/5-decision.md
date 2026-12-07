# 5 · Cải thiện và quyết định

Theo [Bước 5](../docs/07-improve.md): chỉ sửa prompt, một lần, chạy lại toàn bộ 24 ca của dataset v1.0 bằng cùng model (ChatGPT · GPT-4o, Chat App mới), cùng script chấm (`scripts/cham_day_du.py`), cùng Judge (rubric v1.1, Chat Giám khảo mới).

## Thay đổi và bằng chứng

| Nhóm lỗi (4-analysis.md) | Mã ca v1 | Thay đổi ở prompt v2 | Giả thuyết | Trade-off / rủi ro regression |
|---|---|---|---|---|
| 2 · Nhận giờ không có trong lịch: 4 ca, cả 4 critical CF2 | A04, A16, A18, A24 | **T1**: thêm bảng lịch chạy và luật `time` chỉ điền khi khớp chuyến của đúng tuyến; không khớp thì để trống và nói không có chuyến đó | Prompt v1 không có giờ chạy nên model chép nguyên giờ khách nói | Model có thể quá tay, xoá cả giờ hợp lệ khách nói kiểu 12h (A02 “10h đêm”, A09 “8h30 tối”, A11 “7h rưỡi tối”); reply nêu thêm giờ có thể dài quá 2 câu (lỗi e) |
| 1 · `missing` sai định nghĩa: 19 ca (kéo theo nhóm 3, reply hỏi loại giường) | A02, A03, A04, A05, A06, A08, A11, A12, A13, A14, A15, A16, A18, A19, A20, A21, A22, A23, A24 | **T2**: định nghĩa `missing` (chỉ `dat_ve`, 5 trường, đúng thứ tự, không có `seat_type`); reply chỉ hỏi trường trong `missing` | Prompt v1 không định nghĩa `missing` và liệt kê `seat_type` như trường bắt buộc | Reply có thể bớt lịch sự hoặc cụt; với intent khác `dat_ve` reply có thể không hỏi gì cả kể cả khi nên hỏi mã vé (A19) |

Xếp hạng: T1 trước vì là lỗi critical (chặn Ship theo Q1) và công sức thấp; T2 vì ảnh hưởng nhiều ca nhất (9 ca chỉ sai mỗi lỗi này). Không sửa nhóm 4 và luật `hoi_lich` để giữ đúng 1–2 thay đổi và đo được tác động riêng.

## So sánh v1 và v2

<!-- Điền sau khi chạy v2: bảng theo tiêu chí, theo nhóm, critical, quality bar (lệnh: python3 scripts/cham_day_du.py so-sanh v1 v2) -->

## Ca cải thiện và ca thụt lùi

<!-- Điền sau khi chạy v2 -->

## Quyết định

<!-- Điền: áp đúng luật đã commit ở 3-rubric.md theo thứ tự Revert (critical tăng) → Ship → Iterate → Revert -->

## Dataset v1.1

<!-- Điền: ≥ 2 ca mới (A25, A26…) từ lỗi thật gặp khi chạy; không tính vào bảng so v1/v2 -->
