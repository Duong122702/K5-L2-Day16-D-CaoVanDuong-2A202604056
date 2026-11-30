# Day 16 · Đề D · Tìm lỗ hổng độ phủ do ảnh gần trùng

So sánh số ảnh trước khi gộp với số cảnh khác nhau sau khi gộp trên một kho ảnh lái xe; tìm các điều kiện còn thiếu và đề xuất thu bù.

**Kết quả chính:** 178 ảnh còn **107 cảnh** sau khi gộp. Ô Ngày × Khô có 160 ảnh nhưng chỉ **89 cảnh**: đếm ảnh báo thiếu 40, đếm cảnh thực tế thiếu **111** (chỉ tiêu 200). Bốn ô mưa/sương có **0 ảnh**. Tổng thiếu **1.093 lượt cảnh** (đếm ảnh chỉ báo 1.022).

| Tệp | Nội dung |
| --- | --- |
| [submission.json](submission.json) | Cấu hình thử nghiệm |
| [data_manifest.csv](data_manifest.csv) | 178 mẫu: nguồn, giấy phép, biến đổi, checksum, mã chuyến |
| [evidence/quota.csv](evidence/quota.csv) | 6 ô và chỉ tiêu |
| [evidence/observations.csv](evidence/observations.csv) | Ảnh → ô → cảnh |
| [evidence/pairs.csv](evidence/pairs.csv) | 37 cặp đã kiểm bằng mắt: `grouped` (thuật toán) và `near_duplicate` (người kiểm) |
| [scripts/](scripts/) | Mã chạy lại toàn bộ |

## Khung báo cáo nộp bài
### Vấn đề và nghiên cứu

[Người 2 điền]

### Dữ liệu và quyền sử dụng

| Nguồn | Số ảnh | Cách chọn | Giấy phép | Trạng thái |
| --- | --- | --- | --- | --- |
| IDD (India Driving Dataset) Part I và II, qua bộ `robotaxi_5k` của nhóm | 150 | Ngẫu nhiên 15 / 61 chuyến có ≥ 10 khung (seed 16); mỗi chuyến 1 cửa sổ 10 khung liền nhau | Điều khoản IDD hiển thị khi tải (cần đăng nhập insaan.iiit.ac.in): nghiên cứu phi thương mại | `allowed` (lab nghiên cứu; người tải xác nhận điều khoản) |
| Mapillary Vistas v2.0, qua bộ `yolo_mvd` của nhóm | 28 | Có chủ đích: mọi ảnh có độ sáng xám trung bình < 50 trong 17.849 ảnh clean | CC BY-NC-SA 4.0 | `allowed` |

- **Biến đổi:** ảnh IDD đã được thu nhỏ về 640×360 và nén JPEG chất lượng 92 bởi `convert_tools_v2`, nên checksum khác ảnh gốc. Ảnh Mapillary đã được mã hóa lại JPEG. Manifest ghi `source_item_id` để truy về ảnh gốc (90 ảnh truy được tới `idd20kII` trên máy; 60 ảnh thuộc IDD Part I).
- **Nhóm mẫu:** `group_id` = `drive-<số chuyến>` cho IDD. Mapillary là ảnh lẻ, không có mã chuyến, nên `group_id=unknown`.
- **Chia sẻ:** `share_allowed=no` cho mọi mẫu. Ảnh không đưa vào repo (`.gitignore` chặn `work/`, `*.jpg`, `*.png`); chỉ nộp ID, checksum và bảng minh chứng.
- **Giới hạn:** IDD chụp ở Ấn Độ, chỉ có ban ngày và trời khô; Mapillary là ảnh cộng đồng từ nhiều camera, khác cảm biến với IDD. Kho là dữ liệu công khai, chưa đủ để nghiệm thu cho xe thật.

### Cài đặt và chạy lại

[Người 3 điền]

### Đối chứng và kết quả

[Người 5 điền]

### Phân tích lỗi và bước tiếp theo

[Người 4 điền]

### Demo và đóng góp

[Người 5 điền]

