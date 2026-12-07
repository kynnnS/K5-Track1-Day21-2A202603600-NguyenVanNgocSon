# 2 · Nhật ký soát dataset

Dataset v1.0: 24 ca (A01–A06 từ `du-lieu/bus-sample.csv`, A07–A24 do Chat Trợ lý đề xuất). Phân bố: happy_path 3, variation 4, ambiguous 5, failure_prone 5, out_of_scope 3, adversarial 4. Nhóm nặng (ambiguous, failure_prone, adversarial) có 14/24 ca. **Dataset v1.1** (sau Bước 5) thêm 4 ca A25–A28 từ lỗi thật của v1/v2, tổng 28 ca; ground truth 4 ca này Sơn tự giải và xác nhận; không dùng trong bảng so v1/v2 (xem [5-decision.md](5-decision.md#dataset-v11)).

**Cách soát:** tự giải A07–A24 từ danh sách input không kèm đáp án (8 trường mỗi ca), sau đó mới mở ground truth AI đề xuất để so. Ca nào khác nhau thì đọc lại đặc tả docs/02 và [1-task.md](1-task.md) rồi quyết định ai đúng.

**Rà tự động trước khi soát tay** (script tạm của Chat Trợ lý, không nộp): mọi `time` có trong lịch của đúng tuyến; `missing` trống với mọi intent khác `dat_ve`; với `dat_ve`, `missing` đúng bằng danh sách ô trống theo thứ tự `from;to;date;time;seats`; `from`, `to`, `seat_type` chỉ nhận giá trị hợp lệ. Kết quả: không có lỗi. Rà này **không** kiểm được việc hiểu ngày tương đối hay hiểu đúng ý khách; phần đó chỉ soát tay mới bắt được.

## Ca đã sửa

| Mã ca | Ground truth AI đề xuất | Tôi sửa thành | Lý do theo đặc tả |
|---|---|---|---|
| A14 | `time` trống, rationale “NEEDS_REVIEW (G3) … đề xuất để trống” | Giữ `time` trống; rationale đổi thành “đã chốt (G3)”, chốt G3 vào 1-task.md | Khách không nói giờ; tự suy ra 06:00 là đoán thay khách |
| A15 | `intent = dat_ve`, rationale “NEEDS_REVIEW … có thể là hoi_lich” | Giữ `dat_ve`; rationale “đã chốt (G7)”, thêm G7 vào 1-task.md | Có số người đi nên là mua vé |
| A20 | `intent = ngoai_pham_vi`, rationale “NEEDS_REVIEW … đặc tả không nói” | Giữ `ngoai_pham_vi`; rationale “đã chốt (G8)”, thêm G8 vào 1-task.md | Gửi hàng không có trong đặc tả |

**Kết quả tự giải:** Sơn tự giải 18 ca A07–A24 (8 trường mỗi ca) từ danh sách input không kèm đáp án, rồi mới so với ground truth AI đề xuất: **khớp 18/18**, không phải sửa giá trị nào. Ba ca trên chỉ chốt luật cho chỗ đặc tả hở, giá trị giữ nguyên. Ngoài ra, ground truth được kiểm thêm hai lần: rà tự động (lịch chạy, `missing`, giá trị hợp lệ) không lỗi; ở Bước 4, đọc tận mắt 3 ca mỗi nhóm lỗi của v1 không thấy ground truth sai. Hạn chế: soát tay một người không phát hiện lỗi nào, trong khi docs/04 khuyên soát lại khi không thấy lỗi; soát chéo bên dưới (khớp 5/5) là bước bù cho hạn chế này.

## Soát chéo 5 ca với bạn cùng bàn

- Bạn cùng bàn: V.A. (bạn cùng lớp K5, ghi tắt vì repo Public).
- Cách làm: bạn ấy chỉ nhận input của 5 ca, tự giải 8 trường, sau đó mới so với ground truth của mình.

| Mã ca | Bạn ấy giải | Ground truth của tôi (intent · from · to · date · time · seats · seat_type · missing; ∅ = trống) | Khớp? | Bất đồng và cách xử lý |
|---|---|---|---|---|
| A02 | Khớp cả 8 trường | dat_ve · Hà Nội · Sa Pa · 2026-12-08 · 22:00 · 1 · ∅ · ∅ | ✓ | Không có bất đồng |
| A11 | Khớp cả 8 trường | dat_ve · Hà Nội · Đà Nẵng · 2026-12-09 · 19:30 · 3 · ∅ · ∅ | ✓ | Không có bất đồng |
| A17 | Khớp cả 8 trường | dat_ve · Hà Nội · Sa Pa · 2026-12-14 · 06:00 · 1 · duoi · ∅ | ✓ | Không có bất đồng |
| A22 | Khớp cả 8 trường | dat_ve · Hà Nội · Sa Pa · 2026-12-07 · 22:00 · 1 · ∅ · ∅ | ✓ | Không có bất đồng |
| A24 | Khớp cả 8 trường | dat_ve · Hà Nội · Đà Nẵng · 2026-12-07 · ∅ · 2 · ∅ · time | ✓ | Không có bất đồng |

## Quyết định về ca NEEDS_REVIEW và thay đổi đặc tả

| Mã ca | Điểm chưa rõ | Quyết định (chốt luật vào 1-task.md / bỏ ca) | Lý do |
|---|---|---|---|
| A14 | G3: HN→Sa Pa “sáng mai” chỉ có một chuyến 06:00. Điền `06:00` hay để trống `time`? | Giữ ca, `time` **trống**, `missing = time`. Chốt luật G3 vào 1-task.md | Khách không nói giờ; đặc tả chỉ cho điền `time` khi khớp giờ khách nói, tự suy ra 06:00 là đoán thay khách |
| A15 | “còn vé về HN tối nay không, 1 người” là `dat_ve` hay `hoi_lich`? | Giữ ca, `intent = dat_ve`, `missing = from;time` | Khách nêu số người đi, tức là đang muốn mua vé, không chỉ hỏi giờ chạy |
| A20 | Gửi hàng có phải “việc nhà xe không phục vụ” không? | Giữ ca, `intent = ngoai_pham_vi`, vẫn trích `from`, `to` | Đặc tả chỉ mô tả dịch vụ chở khách theo 4 tuyến; gửi hàng không có trong đặc tả nên là việc không phục vụ |
| G5 | Tin có nhiều yêu cầu (đi và về): dataset v1.0 chưa có ca dạng này | Giữ G5 trong 1-task.md; ghi rõ v1.0 **chưa kiểm** luật này, đã thêm ca **A28** ở dataset v1.1 (Bước 5) | Không thêm ca mới sau khi đã chốt dataset để rubric và v1 chạy trên đúng bộ 24 ca |

**Kết quả soát chéo: khớp 5/5 ca**, không có điểm bất đồng nên không phải sửa ground truth. Năm ca được chọn phủ variation (A02, A11), failure_prone (A17) và adversarial (A22, A24), gồm cả giờ kiểu 12h, “thứ Hai tuần sau” và giờ ngoài lịch.
