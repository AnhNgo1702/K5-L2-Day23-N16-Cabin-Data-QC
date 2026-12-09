# Prompt AI: kiểm phiếu đồng ý (TODO-1)

## 1. Prompt

- **Dữ liệu vào**: `hoso/manifest.csv` (file, person_id, source, consent_id) và `hoso/phieu_dong_y.csv`
  (consent_id, person_id, 6 ô tick, nguoi_tick, trang_thai). Đã nạp sẵn thành `L["manifest"]` và `L["phieu"]`.
- **Quy tắc** (lấy từ đề lab):
  - chỉ clip `source=real` cần phiếu;
  - consent_id trống: `thieu_phieu`; mã không có trong bảng phiếu: `phieu_khong_ton_tai`; phiếu của người khác: `phieu_sai_nguoi`;
  - phiếu phải đủ 6 ô tick bằng "1", `nguoi_tick` = `nguoi_tham_gia`, `trang_thai` khác `da_rut`; nếu không: `phieu_khong_hop_le`.
- **Kết quả ra**: `flag("hoso", <tên file>, "consent_id", <mã quy tắc>, "cao", "Ô 2", <chi tiết>)`.
- **Ràng buộc**: chỉ thư viện chuẩn, không đọc ảnh hay video, không dán ảnh mặt vào AI.

## 2. Thử trước khi tin

Bộ thử: `tests/test_todo1.py` (chạy `python -m pytest tests -q`).

| Bộ thử | Các ca | Kết quả |
|---|---|---|
| 5 ca sai | mã trống, mã C999 không tồn tại, phiếu của người khác, phiếu `da_rut`, phiếu thiếu ô `lien_he` | ra đủ 5 cờ, đúng mã |
| 5 ca đúng | phiếu hợp lệ, synthetic không phiếu, synthetic mã lạ, phiếu có thêm cột, ghi chú bất kỳ | 0 cờ |

## 3. Kết quả

- Trên lô luyện, cả script đạt recall 100% và precision 92,9% (`cham_report.py`). Các lỗi phiếu trong đáp án đều trúng.
- Chỗ phải sửa: bản cơ bản cờ mọi dòng thiếu consent_id nên cờ nhầm 21 dòng synthetic. Đã lọc `source == "real"` và bỏ checker cũ khỏi `main()`.
