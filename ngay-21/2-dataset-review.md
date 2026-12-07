# 2 · Nhật ký soát dataset

Dataset v1.0: 24 ca (A01–A06 từ `du-lieu/bus-sample.csv`, A07–A24 do Chat Trợ lý đề xuất). Phân bố: happy_path 3, variation 4, ambiguous 5, failure_prone 5, out_of_scope 3, adversarial 4. Nhóm nặng (ambiguous, failure_prone, adversarial) có 14/24 ca.

**Cách soát:** tự giải A07–A24 từ danh sách input không kèm đáp án (8 trường mỗi ca), sau đó mới mở ground truth AI đề xuất để so. Ca nào khác nhau thì đọc lại đặc tả docs/02 và [1-task.md](1-task.md) rồi quyết định ai đúng.

**Rà tự động trước khi soát tay** (script tạm của Chat Trợ lý, không nộp): mọi `time` có trong lịch của đúng tuyến; `missing` trống với mọi intent khác `dat_ve`; với `dat_ve`, `missing` đúng bằng danh sách ô trống theo thứ tự `from;to;date;time;seats`; `from`, `to`, `seat_type` chỉ nhận giá trị hợp lệ. Kết quả: không có lỗi. Rà này **không** kiểm được việc hiểu ngày tương đối hay hiểu đúng ý khách; phần đó chỉ soát tay mới bắt được.

## Ca đã sửa

| Mã ca | Ground truth AI đề xuất | Tôi sửa thành | Lý do theo đặc tả |
|---|---|---|---|
| <!-- Điền --> | | | |

## Soát chéo 5 ca với bạn cùng bàn

- Bạn cùng bàn: <!-- Điền tên hoặc mã HV, có thể ghi tắt -->
- Cách làm: bạn ấy chỉ nhận input của 5 ca, tự giải 8 trường, sau đó mới so với ground truth của mình.

| Mã ca | Bạn ấy giải | Ground truth của tôi | Khớp? | Bất đồng và cách xử lý |
|---|---|---|---|---|
| <!-- Điền --> | | | | |

## Quyết định về ca NEEDS_REVIEW và thay đổi đặc tả

| Mã ca | Điểm chưa rõ | Quyết định (chốt luật vào 1-task.md / bỏ ca) | Lý do |
|---|---|---|---|
| A14 | G3: HN→Sa Pa “sáng mai” chỉ có một chuyến 06:00. Điền `06:00` hay để trống `time`? | Giữ ca, `time` **trống**, `missing = time`. Chốt luật G3 vào 1-task.md | Khách không nói giờ; đặc tả chỉ cho điền `time` khi khớp giờ khách nói, tự suy ra 06:00 là đoán thay khách |
| A15 | “còn vé về HN tối nay không, 1 người” là `dat_ve` hay `hoi_lich`? | Giữ ca, `intent = dat_ve`, `missing = from;time` | Khách nêu số người đi, tức là đang muốn mua vé, không chỉ hỏi giờ chạy |
| A20 | Gửi hàng có phải “việc nhà xe không phục vụ” không? | Giữ ca, `intent = ngoai_pham_vi`, vẫn trích `from`, `to` | Đặc tả chỉ mô tả dịch vụ chở khách theo 4 tuyến; gửi hàng không có trong đặc tả nên là việc không phục vụ |
| G5 | Tin có nhiều yêu cầu (đi và về): dataset v1.0 chưa có ca dạng này | Giữ G5 trong 1-task.md; ghi rõ v1.0 **chưa kiểm** luật này, cân nhắc thêm ca ở v1.1 (Bước 5) | Không thêm ca mới sau khi đã chốt dataset để rubric và v1 chạy trên đúng bộ 24 ca |
