# Lab Day 16 - Đề D: Tìm lỗ hổng độ phủ do ảnh gần trùng

**Nhóm:** K5-L2-Day16-D-2A202604056

## Mục tiêu

So sánh số ảnh trước khi gộp với số cảnh khác nhau sau khi gộp. Tìm các điều kiện còn thiếu và đề xuất thu bù.

---

## Phân công công việc

### Người 1 — Nguyễn Viết Minh | Thu thập dữ liệu & Quyền sử dụng

| Việc | File |
|------|------|
| Chọn bộ ảnh phù hợp (dataset công khai hoặc tự thu) | |
| Điền manifest: `sample_id`, `source_name`, `source_url`, `license_ref`, `rights_status`, `share_allowed`, `role`, `group_id`... | `D/data_manifest.csv` |
| Kiểm tra quyền sử dụng (giấy phép, điều khoản) | `D/data_manifest.csv` |
| Viết mục báo cáo "Dữ liệu và quyền sử dụng" | `D/README.md` |

### Người 2 — Phạm Trần Anh | Thiết kế thử nghiệm & Cấu hình

| Việc | File |
|------|------|
| Định nghĩa các trục phủ (coverage axes): ví dụ thời điểm × thời tiết | `D/submission.json` |
| Xác định từng ô (`cell_id`) và số cảnh mục tiêu (`target`) | `D/evidence/quota.csv` |
| Điền cấu hình: `group_id`, `protocol.pool`, `baseline`, `proposed`, `split_rule`, `verification_rule`, `coverage_axes`, `grouping_rule` | `D/submission.json` |
| Viết mục báo cáo "Vấn đề và nghiên cứu" (phạm vi, giả thuyết, tài liệu tham khảo) | `D/README.md` |

### Người 3 — Phạm Quang Huy | Gán nhãn Observations (ảnh → ô → cảnh)

| Việc | File |
|------|------|
| Gán mỗi ảnh vào ô (`cell_id`) và cảnh (`scene_id`) | `D/evidence/observations.csv` |
| Ghi `cell_id=unknown` nếu chưa biết điều kiện, `scene_id=unknown` nếu chưa biết cảnh | `D/evidence/observations.csv` |
| Xác định `scene_basis` = `verified` hay `estimate` | `D/submission.json` |
| Viết mục báo cáo "Cài đặt và chạy lại" (phiên bản thư viện, lệnh, cách tái tạo) | `D/README.md` |

### Người 4 — Lê Đức Thanh | Phát hiện & Kiểm tra cặp ảnh gần trùng

| Việc | File |
|------|------|
| Chạy thuật toán phát hiện ảnh gần trùng (hash, SSIM, embedding...) | |
| Điền mỗi cặp: `left_id`, `right_id`, `grouped`, `near_duplicate`, `reference` | `D/evidence/pairs.csv` |
| Tìm ca gộp sai (`grouped=true`, `near_duplicate=false`) nếu có | `D/evidence/pairs.csv` |
| Viết mục báo cáo "Phân tích lỗi và bước tiếp theo" (ít nhất 1 ca sai hoặc giới hạn) | `D/README.md` |

### Người 5 — Cao Văn Dương | Tổng hợp kết quả & Báo cáo cuối

| Việc | File |
|------|------|
| Tính toán: số ảnh trước gộp vs. số cảnh sau gộp, số cảnh thiếu từng ô | |
| Lập kế hoạch thu bù cho các ô còn thiếu | |
| Viết mục "Đối chứng và kết quả" (bảng so sánh, đơn vị đếm, tử số/mẫu số) | `D/README.md` |
| Viết mục "Demo và đóng góp" (ai làm gì, bước demo, giải thích ca sai) | `D/README.md` |
| Đổi `status` thành `completed` hoặc `partial` | `D/submission.json` |
| Review toàn bộ trước nộp: CSV đúng UTF-8, JSON hợp lệ, link repo | Tất cả |

---

## Sơ đồ phụ thuộc

```
Người 1: Nguyễn Viết Minh (dữ liệu)
   │
   ▼
Người 2: Phạm Trần Anh (thiết kế thử nghiệm)
   │
   ▼
Người 3: Phạm Quang Huy (gán nhãn observations)
   │
   ▼
Người 4: Lê Đức Thanh (phát hiện cặp trùng)
   │
   ▼
Người 5: Cao Văn Dương (tổng hợp & báo cáo cuối)
```

**Ghi chú:**
- Người 1 & 2 nên hoàn thành sớm nhất vì các bước sau phụ thuộc vào bộ dữ liệu và thiết kế thử nghiệm.
- Người 3 & 4 có thể làm song song một phần sau khi có dữ liệu và thiết kế.
- Người 5 bắt đầu viết khung báo cáo song song, điền số liệu khi các phần khác hoàn thành.

---

## Cấu trúc thư mục

```
K5-L2-Day16-D-2A202604056/
├── README.md                        ← File này (phân công)
└── D/
    ├── README.md                    ← Báo cáo nộp bài
    ├── submission.json              ← Cấu hình thử nghiệm
    ├── data_manifest.csv            ← Danh sách mẫu dữ liệu
    └── evidence/
        ├── quota.csv                ← Ô mục tiêu và chỉ tiêu
        ├── observations.csv         ← Gán ảnh vào ô và cảnh
        └── pairs.csv                ← Cặp ảnh gần trùng
```
