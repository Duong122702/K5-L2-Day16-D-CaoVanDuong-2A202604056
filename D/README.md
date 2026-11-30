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

**Phạm vi.** Kho ảnh camera trước của xe (dự án RoboTaxi của nhóm) được lấy từ các chuyến lái xe IDD, mỗi chuyến có nhiều khung hình. Nhóm thu thập báo "đủ ảnh", nhưng ảnh của cùng một chuyến có thể là cùng một cảnh.

**Giả thuyết.** (1) Đếm theo số ảnh làm độ phủ trông cao hơn thực tế, vì nhiều khung cùng chuyến là cùng một cảnh. (2) Kho chủ yếu là ảnh ban ngày, trời khô; các điều kiện đêm, mưa và sương bị thiếu.

**Tài liệu đã đọc.**
- Slide Day 16, trang 24 và 45: trùng chính xác dùng SHA-256; gần trùng dùng pHash hoặc embedding rồi kiểm cặp bằng mắt; dùng `drive_id` để nhận biết ảnh cùng nhóm; không gọi số cụm là số cảnh độc lập khi chưa có bằng chứng.
- Thư viện ImageHash (https://github.com/JohannesBuchner/imagehash): pHash lấy DCT của ảnh xám thu nhỏ, so khoảng cách Hamming giữa hai mã 64 bit.

**Lý do chọn phương pháp.** SHA-256 loại trùng tuyệt đối. Nguồn IDD có mã chuyến và số khung nên gộp theo metadata (cùng chuyến, khung liền nhau cách ≤ 300 frame) là cách rẻ nhất, không cần GPU. pHash được dùng thêm để bắt ảnh trùng gần như y hệt giữa các chuyến (≤ 10) và làm phương pháp so sánh. Kết quả cho thấy pHash đơn thuần tách kém trên ảnh đường phố (xem mục kết quả).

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

Python 3.12.10; numpy 2.5.5, Pillow 13.0.0, ImageHash 4.3.2 (không cần GPU, không cần pandas).

```powershell
$env:PYTHONIOENCODING="utf-8"
pip install numpy pillow imagehash
# 0. (một lần) quét độ sáng yolo_mvd -> work/mvd_brightness.csv
# 1. dựng kho 178 ảnh và tính SHA-256 + pHash mọi cặp
python scripts/build_pool.py --src "D:/datasets/robotaxi_5k/images/train" --mvd-root "D:/datasets/yolo_mvd" --mvd-brightness work/mvd_brightness.csv
# 2. tạo ảnh ghép cho người kiểm (cặp gần trùng / ảnh đêm / thời tiết theo cảnh)
python scripts/make_review.py
python scripts/make_night_check.py
python scripts/analyze.py
python scripts/make_weather_check.py
# 3. sau khi người kiểm điền work/review_sheet.csv, night_check.csv, weather_check.csv
python scripts/analyze.py
python scripts/check_submission.py
```

Tham số chốt trước khi đo nằm ở đầu [scripts/analyze.py](scripts/analyze.py): `MAX_GAP=300`, `CROSS_PHASH=10`, `NIGHT_BRIGHTNESS=50`, `TARGET_PER_CELL=200`. Bước demo có thể chạy lại: `python scripts/analyze.py` in lại ma trận và bảng so sánh trong vài giây.

**Giới hạn của `scene_basis=estimate`.** `scene_id` trong [evidence/observations.csv](evidence/observations.csv) là cụm do quy tắc gộp tạo ra, chưa được xác minh là cảnh độc lập: hai khung cùng chuyến, liền nhau trong kho và cách nhau ≤ 300 frame, hoặc hai ảnh bất kỳ có pHash ≤ 10, thì chung một cụm. Vì vậy 107 cảnh và số cảnh thiếu từng ô (ví dụ `ngay_kho`: 89 cảnh, thiếu 111) chỉ là ước lượng.

- Có thể gộp sai: khoảng cách frame không cho biết xe đã đi bao xa, và việc nối chuỗi các khung liền nhau có thể đưa hai khung ở xa nhau vào cùng một cụm.
- Có thể bỏ sót: cùng một đoạn đường nhưng cách nhau hơn 300 frame (ví dụ khi xe dừng) và pHash > 10 sẽ bị đếm thành nhiều cảnh.
- 28 ảnh Mapillary không có mã chuyến nên chỉ gộp được bằng pHash; hiện mỗi ảnh được tính là một cảnh.

### Đối chứng và kết quả

[Người 5 điền]

### Phân tích lỗi và bước tiếp theo

[Người 4 điền]

### Demo và đóng góp

[Người 5 điền]

