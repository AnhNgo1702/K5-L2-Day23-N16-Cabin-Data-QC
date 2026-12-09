# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nhóm N16 (Nguyễn Quốc Vương tổng hợp)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 29 | 29 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 25 | 14 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 18 | 10 |

## 2. Người xem gì
- Danh sách issue: 27 cờ trong `ket-qua/issue_list.csv` (cả 10 cờ OMS mức cao, 7 cờ DMS, 10 cờ hồ sơ).
  Cờ hồ sơ được đối chiếu thẳng với bảng (tên bảng, khóa dòng, cột). Cờ DMS/OMS xác nhận bằng ảnh hoặc dữ liệu gốc.
- Đã mở ảnh/frame/biểu đồ hoặc đọc dòng dữ liệu gốc cho cả 27 cờ: **27 lỗi thật, 0 cờ nhầm**. Mẫu này chọn theo mức cao nên không ngẫu nhiên,
  nên precision 100% chỉ áp cho nhóm cờ đã chọn. Trên lô luyện (có đáp án) precision bắt buộc là 100%, recall 100%.
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): 4 mục (oms_0002, oms_0014, oms_0025 và cab_1008 frame 40), thấy 0 lỗi
  -> ước lượng lỗi lọt thấp, nhưng mẫu nhỏ nên chưa kết luận chắc được.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: box lỏng, nhãn người thiếu hẳn (chỉ thấy gián tiếp qua ghế trẻ em "trống"),
  nhãn `belt` sai khi người bị che mà vẫn có mặt nạ, tên người hay biển số viết theo dạng chưa gặp.
- Quy tắc còn báo nhầm: `ghe_tre_khong_tre` (5 cờ mức thấp, ghế trẻ em trống hợp lệ cũng bị cờ; mở ảnh mới biết ghế nào thiếu nhãn trẻ),
  `lech_kich_ban` khi sự kiện đúng nhưng kịch bản ghi sai. Ca người bị che nhưng vẫn `belt=fastened` được tách sang `belt_khong_can_cu`.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Hold**
- Lý do (dẫn mã issue): vấn đề đồng ý và danh tính chặn việc giao lô: phiếu đã rút C021 (I-021), phiếu sai người (I-022),
  phiếu do nhân viên tick C045 (I-023), clip thật không phiếu (I-020), tên thật, toạ độ và biển số trong hồ sơ (I-018, I-019, I-027).
  Ngoài ra synthetic nằm ở test và P002 có clip ở cả hai tập (I-024, I-025) làm ảnh hưởng đánh giá mô hình.
- Việc phải xong trước khi gửi khách: loại hoặc xin lại phiếu cho clip của P021, P026, P045; xoá tên/toạ độ/biển số trong tên file và ghi chú;
  sửa chia tập; sửa các lỗi nhãn DMS/OMS đã xác nhận; thu thêm clip cho ô ma trận còn thiếu.
  Phần nhãn có thể xử lý theo hướng Rework sau khi hồ sơ đồng ý được giải quyết.
