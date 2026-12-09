# Báo cáo cá nhân · Day 23

- MSSV: `2A202603239`
- Họ và tên: **Vũ Văn Thắng**
- Tên nhóm: **Nhóm N16 · L2** (`https://github.com/AnhNgo1702/K5-L2-Day23-N16-Cabin-Data-QC`, nhánh `feat/oms-todo6-7`)

## Phần việc và bằng chứng

1. **Cài đặt quy tắc QC OMS (`TODO-6`, `TODO-7` và điểm cộng `tuychon_oms_nang_cao`)**
   - Tách riêng mô-đun [`src/oms_qc.py`](../../src/oms_qc.py) và đấu nối vào 3 hàm tương ứng trong [`src/kiem_cabin.py`](../../src/kiem_cabin.py) (`todo6_bai2_mat_na`, `todo7_bai4_pose`, `tuychon_oms_nang_cao`) để hạn chế xung đột Git khi Lead ghép nhánh.
   - Viết unit test và kiểm tra hồi quy trong [`tests/test_oms_qc.py`](../../tests/test_oms_qc.py).
   - **Kết quả tự chấm trên lô luyện `luyen/CAB-L01` (`src/cham_report.py`):**
     - Phần **OMS bắt buộc** (`oms_bai1_co_ban` + `TODO-6` + `TODO-7`): đạt **7/7 (100% Recall)** ở cả 7 loại lỗi (`trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`, `that_day_khong_mask`, `mask_phu_tay`, `pose_dao_lr`, `pose_thieu_scope`) và **0 cờ nhầm** (100% Precision).
     - Phần **OMS điểm cộng** (`tuychon_oms_nang_cao`): bắt đủ **3/3** lỗi điểm cộng (`seat_theo_dau`, `belt_doan`, `thieu_tre`), không cờ nhầm ca ngoại lệ hợp lệ (`CAB-L01-027`: bị che chân nhưng thấy dây).

2. **Kiểm tay bằng `xem.py` trên lô chấm `lo/CAB-B01` và xuất ảnh bằng chứng**
   - Đã mở kiểm tra **100% (10/10) cờ OMS mức `cao`** + toàn bộ cờ OMS nâng cao + mẫu đối chứng hợp lệ + **2 cờ DMS** trong lớp, cắt ảnh bằng chứng lưu vào `ket-qua/issue/` và tổng hợp 23 dòng chi tiết vào [`ket-qua/issue_oms_VuVanThang.csv`](../../ket-qua/issue_oms_VuVanThang.csv):

| Mã tạm | Đối tượng / Vị trí | Quy tắc | Kết luận kiểm tay | Bằng chứng cắt |
|---|---|---|---|---|
| `OMS-01` | `img=3`, `ann=15;18` | `trung_ghe` (+ `seat_theo_hong`) | `loi_that` (người #18 ngồi ở S4 nhưng gán `S5`) | `ket-qua/issue/oms_03_trung_ghe_seat_theo_hong.png` |
| `OMS-02` | `img=9`, `ann=51` | `tre_ghe_lai` | `loi_that` (tài xế S1 bị gán `age=child`) | `ket-qua/issue/oms_09_tre_ghe_lai.png` |
| `OMS-03` | `img=12`, `ann=85` | `thieu_thuoc_tinh` | `loi_that` (S2 thiếu thuộc tính `belt`, ảnh thấy dây) | `ket-qua/issue/oms_12_thieu_thuoc_tinh.png` |
| `OMS-04` | `img=17`, `ann=117` | `thieu_mat_na` | `loi_that` (S2 `belt=fastened` thiếu mặt nạ `diagonal`) | `ket-qua/issue/oms_17_thieu_mat_na.png` |
| `OMS-05` | `img=19`, `ann=131;132` | `mat_na_trung` | `loi_that` (2 mặt nạ `lap` S1 chồng nhau 92%) | `ket-qua/issue/oms_19_mat_na_trung.png` |
| `OMS-06` | `img=21`, `ann=146;145` | `mat_na_phu_tay` | `loi_that` (mặt nạ `#146` phủ qua cổ tay điểm 10) | `ket-qua/issue/oms_21_mat_na_phu_tay.png` |
| `OMS-07` | `img=23`, `ann=160` | `pose_dao_lr` | `loi_that` (đảo toàn bộ cặp L/R của S2 theo ảnh) | `ket-qua/issue/oms_23_pose_dao_lr.png` |
| `OMS-08` | `img=26`, `ann=180` | `pose_occ_out` | `loi_that` (điểm 14 vừa `occluded=1` vừa `outside=1`) | `ket-qua/issue/oms_26_pose_occ_out.png` |
| `OMS-09` | `img=28`, `ann=194` | `pose_thieu_scope` | `loi_that` (5/17 điểm Visible, thiếu `UNCERTAIN_SCOPE`) | `ket-qua/issue/oms_28_pose_thieu_scope.png` |
| `OMS-10` | `img=31`, `ann=206` | `thieu_pose` | `loi_that` (person `#206` S3 không có pose) | `ket-qua/issue/oms_31_thieu_pose.png` |
| `OMS-11` | `img=15`, `ann=107;106` | `ghe_tre_lech` (+ `seat_theo_hong`) | `loi_that` (trẻ `#107` ngồi trong ghế `#106` S4 nhưng gán `S5`) | `ket-qua/issue/oms_15_ghe_tre_lech.png` |
| `OMS-12` | `img=33`, `ann=219` | `belt_khong_can_cu` | `loi_that` (vùng ngực bị che đen, không thể kết luận `fastened`) | `ket-qua/issue/oms_33_belt_khong_can_cu.png` |
| `OMS-13` | `img=38`, `ann=246` | `seat_theo_hong` | `loi_that` (nghiêng đầu sang S4 nhưng hông và dây ở S3) | `ket-qua/issue/oms_38_seat_theo_hong.png` |
| `OMS-14` | `img=36`, `ann=237` | `ghe_tre_khong_tre` | `loi_that` (mở ảnh thấy rõ có trẻ trong `child_seat` S3 nhưng thiếu box `person`) | `ket-qua/issue/oms_36_ghe_tre_thieu_nhan_tre.png` |
| `OMS-15..18` | `img=10, 18, 37, 39` | `ghe_tre_khong_tre` | `hop_le` (mở ảnh xác nhận 4 `child_seat` thực sự trống) | `ket-qua/issue/oms_10_...png` .. `oms_39_...png` |
| `OMS-19..21` | `img=22, 29, 34` | *(đối chứng 0 cờ nhầm)* | `hop_le` (mặt nạ 2 polygon tránh tay, `UNCERTAIN_SCOPE`, che chân vẫn thấy dây) | `ket-qua/issue/oms_22_...png`, `oms_29_...png`, `oms_34_...png` |
| `DMS-01` | `cab_1002`, `120-269` | `end_nho_hon_start` | `loi_that` (`start=269, end=120` bị gõ đảo; frame 150 có `gaze=phone`) | `ket-qua/issue/dms_cab_1002_f150.png` |
| `DMS-02` | `cab_1005`, `141-146` | `su_kien_qua_ngan` | `loi_that` (`eyes_closed` chỉ dài 6 frame = chớp mắt bình thường) | `ket-qua/issue/dms_cab_1005_ear.png` |

3. **Kiểm chéo cho Nguyễn Quốc Vương (`2A202604052`)**: Đã chuẩn bị đối chiếu 3 tiêu chí cho phần `hoso` (`TODO-1`, `TODO-2`): đảm bảo `synthetic` không bị cờ `thieu_phieu`, tách riêng `phieu_da_rut` và `phieu_thieu_muc`, kiểm tra `chia_tap.csv` (synthetic trong test và rò rỉ `person_id`) và ma trận phủ `(phu_kien, light)`.

## Điều rút ra

- **Cờ bắt buộc phải mở ảnh mới chốt được (`ghe_tre_khong_tre` và tương tác chéo ở Bài 2):**
  - Với các ghế trẻ em không có `person child` đi kèm trong JSON, script chỉ có thể báo ứng viên mức `thap` (`ghe_tre_khong_tre`) vì không biết trên ảnh có trẻ thật hay không. Khi dùng `xem.py oms` mở trực tiếp 5 ca trên `CAB-B01`, chỉ có **1 ca là lỗi thật thiếu nhãn trẻ** (`img=36, ann=237` ở S3 thấy rõ hình trẻ ngồi trong ghế), còn **4 ca còn lại (`img=10, 18, 37, 39`) đều là ghế trẻ em trống hợp lệ**. Nếu sửa hàng loạt theo cờ mà không mở ảnh sẽ phá hỏng dữ liệu đúng.
  - Ngoài ra, ở `TODO-6` (`mat_na_phu_tay`), phải rasterize **toàn bộ các polygon** trong `segmentation` thay vì chỉ lấy `segmentation[0]` hoặc bbox, vì các ca gán đúng khi tay che dây (`img=22 ann=155`, `img=24 ann=167`) được tách thành 2 polygon chừa khoảng trống quanh bàn tay. Đồng thời `thieu_mat_na` cần loại trừ các ca bị che ngực (`img=33 ann=219`, thuộc `belt_khong_can_cu`) và các ca gán nhầm ghế (`img=38 ann=246`, thuộc `seat_theo_hong`) để tránh cờ nhầm chéo quy tắc.
- **Lỗi có thể bỏ lọt và cách xử lý:**
  - Script không thể phát hiện: (1) thiếu hoàn toàn nhãn `child_seat` hoặc `item` trên ghế không có `person`, (2) `bbox` bị vẽ quá lỏng hoặc hơi lệch nhưng vẫn đúng `seat`, và (3) mặt nạ dây an toàn vẽ thiếu một đoạn nhỏ không chạm tới cổ tay `10`/`11`. Vì vậy khi kiểm tay ngoài cờ cho Ô 4, cần chọn thêm mẫu ngẫu nhiên các ảnh không bị gắn cờ để ước lượng tỉ lệ bỏ lọt.
