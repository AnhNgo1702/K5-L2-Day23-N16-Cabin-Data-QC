# Báo cáo cá nhân · Day 23

- MSSV: `2A202603239`
- Họ và tên: **Vũ Văn Thắng**
- Tên nhóm: **Nhóm N16 · L2** (`https://github.com/AnhNgo1702/K5-L2-Day23-N16-Cabin-Data-QC`, nhánh `feat/oms-todo6-7`)

## Phần việc và bằng chứng

1. **Cài đặt quy tắc QC OMS (`TODO-6`, `TODO-7` và điểm cộng `tuychon_oms_nang_cao`)**
   - Tách riêng mô-đun [`src/oms_qc.py`](../../src/oms_qc.py) và đấu nối vào 3 hàm tương ứng trong [`src/kiem_cabin.py`](../../src/kiem_cabin.py) (`todo6_bai2_mat_na`, `todo7_bai4_pose`, `tuychon_oms_nang_cao`) để tránh xung đột với `TODO-1..5` khi ghép nhánh.
   - Bổ sung unit test + hồi quy trong [`tests/test_oms_qc.py`](../../tests/test_oms_qc.py) (đã loại trừ chống bắn trùng `thieu_mat_na` khi che ngực/lệch ghế và chống bắn trùng `seat_theo_hong` khi đã bắt `trung_ghe`/`ghe_tre_lech`).
   - **Kết quả tự chấm trên lô luyện `luyen/CAB-L01` (`src/cham_report.py`):**
     - Phần **OMS bắt buộc** (`oms_bai1_co_ban` + `TODO-6` + `TODO-7`): đạt **7/7 (100% Recall)** ở đủ 7 loại lỗi (`trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`, `that_day_khong_mask`, `mask_phu_tay`, `pose_dao_lr`, `pose_thieu_scope`) và **0 cờ nhầm** (100% Precision).
     - Phần **OMS điểm cộng** (`tuychon_oms_nang_cao`): bắt đủ **3/3** lỗi điểm cộng (`seat_theo_dau`, `belt_doan`, `thieu_tre`), **0 cờ nhầm** `seat_theo_hong`, và không cờ nhầm ca ngoại lệ hợp lệ (`CAB-L01-027`: bị che chân nhưng thấy dây).
     - Khi chạy ghép cùng toàn bộ `TODO-1..5` trên nhánh `main` (`4bffea9`): đạt **Precision bắt buộc 96.3%, Recall bắt buộc 100.0% (26/26) → 40/40 điểm script bắt buộc**, đồng thời loại được **2 cờ nhầm `thieu_mat_na`** trên `CAB-B01` (`img=33`, `img=38`) so với bản cài đặt chưa lọc chéo quy tắc.

2. **Kiểm tay 100% cờ OMS mức `cao`, toàn bộ cờ OMS nâng cao & 2 cờ DMS trên `lo/CAB-B01`**
   - Tổng cộng **20 cờ trên report** đã được mở ảnh/biểu đồ kiểm chứng trực tiếp bằng `src/xem.py`, cắt ảnh lưu vào `ket-qua/issue/` và ghi đủ 11 cột vào [`ket-qua/issue_oms_VuVanThang.csv`](../../ket-qua/issue_oms_VuVanThang.csv):

| Mã tạm | Đối tượng / Vị trí | Quy tắc | Kết luận kiểm tay | Bằng chứng cắt |
|---|---|---|---|---|
| `OMS-01` | `img=3`, `ann=15;18` | `trung_ghe` | `loi_that` (người #18 ngồi ở S4 nhưng gán `S5`) | `ket-qua/issue/oms_03_trung_ghe_seat_theo_hong.png` |
| `OMS-02` | `img=9`, `ann=51` | `tre_ghe_lai` | `loi_that` (tài xế S1 bị gán `age=child`) | `ket-qua/issue/oms_09_tre_ghe_lai.png` |
| `OMS-03` | `img=12`, `ann=85` | `thieu_thuoc_tinh` | `loi_that` (S2 thiếu thuộc tính `belt`, ảnh thấy dây) | `ket-qua/issue/oms_12_thieu_thuoc_tinh.png` |
| `OMS-04` | `img=17`, `ann=117` | `thieu_mat_na` | `loi_that` (S2 `belt=fastened` thiếu mặt nạ `diagonal`) | `ket-qua/issue/oms_17_thieu_mat_na.png` |
| `OMS-05` | `img=19`, `ann=131;132` | `mat_na_trung` | `loi_that` (2 mặt nạ `lap` S1 chồng nhau 92%) | `ket-qua/issue/oms_19_mat_na_trung.png` |
| `OMS-06` | `img=21`, `ann=146;145` | `mat_na_phu_tay` | `loi_that` (mặt nạ `#146` phủ qua cổ tay điểm 10) | `ket-qua/issue/oms_21_mat_na_phu_tay.png` |
| `OMS-07` | `img=23`, `ann=160` | `pose_dao_lr` | `loi_that` (đảo toàn bộ cặp L/R của S2 theo ảnh) | `ket-qua/issue/oms_23_pose_dao_lr.png` |
| `OMS-08` | `img=26`, `ann=180` | `pose_occ_out` | `loi_that` (điểm 14 vừa `occluded=1` vừa `outside=1`) | `ket-qua/issue/oms_26_pose_occ_out.png` |
| `OMS-09` | `img=28`, `ann=194` | `pose_thieu_scope` | `loi_that` (5/17 điểm Visible, thiếu `UNCERTAIN_SCOPE`) | `ket-qua/issue/oms_28_pose_thieu_scope.png` |
| `OMS-10` | `img=31`, `ann=206` | `thieu_pose` | `loi_that` (person `#206` S3 không có pose) | `ket-qua/issue/oms_31_thieu_pose.png` |
| `OMS-11` | `img=15`, `ann=107;106` | `ghe_tre_lech` | `loi_that` (trẻ `#107` ngồi trong ghế `#106` S4 nhưng gán `S5`) | `ket-qua/issue/oms_15_ghe_tre_lech.png` |
| `OMS-12` | `img=33`, `ann=219` | `belt_khong_can_cu` | `loi_that` (vùng ngực bị che đen, không thể kết luận `fastened`) | `ket-qua/issue/oms_33_belt_khong_can_cu.png` |
| `OMS-13` | `img=38`, `ann=246` | `seat_theo_hong` | `loi_that` (nghiêng đầu sang S4 nhưng hông và dây ở S3) | `ket-qua/issue/oms_38_seat_theo_hong.png` |
| `OMS-14` | `img=36`, `ann=237` | `ghe_tre_khong_tre` | `loi_that` (mở ảnh thấy rõ có trẻ trong `child_seat` S3 nhưng thiếu box `person`) | `ket-qua/issue/oms_36_ghe_tre_thieu_nhan_tre.png` |
| `OMS-15` | `img=10`, `ann=63` | `ghe_tre_khong_tre` | `hop_le` (mở ảnh xác nhận ghế trẻ em S3 trống thật) | `ket-qua/issue/oms_10_ghe_tre_trong_hop_le.png` |
| `OMS-16` | `img=18`, `ann=128` | `ghe_tre_khong_tre` | `hop_le` (mở ảnh xác nhận ghế trẻ em S5 trống thật) | `ket-qua/issue/oms_18_ghe_tre_trong_hop_le.png` |
| `OMS-17` | `img=37`, `ann=242` | `ghe_tre_khong_tre` | `hop_le` (mở ảnh xác nhận ghế trẻ em S4 trống thật) | `ket-qua/issue/oms_37_ghe_tre_trong_hop_le.png` |
| `OMS-18` | `img=39`, `ann=257` | `ghe_tre_khong_tre` | `hop_le` (mở ảnh xác nhận ghế trẻ em S4 trống thật; S3 có `#256`) | `ket-qua/issue/oms_39_ghe_tre_trong_hop_le.png` |
| `DMS-01` | `cab_1002`, `120-269` | `end_nho_hon_start` | `loi_that` (`start=269, end=120` bị gõ đảo; frame 150 có `gaze=phone`) | `ket-qua/issue/dms_cab_1002_f150.png` |
| `DMS-02` | `cab_1005`, `141-146` | `su_kien_qua_ngan` | `loi_that` (`eyes_closed` chỉ dài 6 frame = chớp mắt bình thường) | `ket-qua/issue/dms_cab_1005_ear.png` |

3. **Bằng chứng điểm cộng OMS nâng cao (mẫu lỗi, mẫu hợp lệ đối chứng & giới hạn quy tắc)**
   - Ngoài 4 ca ghế trẻ em trống hợp lệ (`OMS-15..18`), đã kiểm tay **5 mẫu hợp lệ không bị gắn cờ (0 cờ nhầm)** để đối chứng giới hạn quy tắc OMS nâng cao & OMS bắt buộc trên `CAB-B01`:

| Ảnh / Đối tượng đối chứng | Quy tắc kiểm chứng | Lý do hợp lệ (0 cờ nhầm) & giới hạn | Bằng chứng cắt |
|---|---|---|---|
| `img=7`, `ann=38;41` | `trung_ghe` / `ghe_tre_*` | Người lớn `#38` bế trẻ `#41` cùng ghế `S3` là ngoại lệ hợp lệ | `ket-qua/issue/oms_07_be_tre_hop_le.png` |
| `img=22`, `ann=154;155` | `mat_na_phu_tay` | Mặt nạ dây chéo tách 2 polygon chừa tay/cổ tay `#10` — dùng `segmentation[0]` hay bbox sẽ cờ nhầm | `ket-qua/issue/oms_22_mat_na_tranh_tay_hop_le.png` |
| `img=24`, `ann=166;167` | `pose_dao_lr` & `mat_na_phu_tay` | Khoanh tay hợp lệ (`x(11)=326.9 > x(10)=284.6`) + dây 2 polygon tránh tay — chỉ kiểm vai `6/7` và hông `12/13` | `ket-qua/issue/oms_24_khoanh_tay_hop_le.png` |
| `img=29`, `ann=198` | `pose_thieu_scope` | Chỉ 5/17 điểm Visible nhưng đã gắn `UNCERTAIN_SCOPE` đúng quy định | `ket-qua/issue/oms_29_uncertain_scope_hop_le.png` |
| `img=34`, `ann=223;224` | `belt_khong_can_cu` | Bị che chân (`14, 15` occluded) nhưng 2 vai Visible và thấy rõ dây `#224` nên `belt=fastened` đúng | `ket-qua/issue/oms_34_che_chan_thay_day_hop_le.png` |

4. **Kiểm chéo thực tế cho Nguyễn Quốc Vương (`2A202604052` — `hoso/` `TODO-1`, `TODO-2`)**
   - Đã kiểm tra code `todo1_hoso_phieu` và `todo2_hoso_chia_tap_ma_tran` trên nhánh `main` (`4bffea9`): chạy `CAB-L01` đạt **100% Recall** toàn bộ phần hồ sơ bắt buộc (`thieu_phieu`, `phieu_da_rut`, `phieu_thieu_muc`, `synth_trong_test`, `ro_ri_nguoi`, `o_thieu`), không cờ nhầm `synthetic` thiếu phiếu và đã gỡ `hoso_thieu_phieu_co_ban` khỏi `main()`.
   - **Góp ý tối ưu đã gửi Vương:** `hoso_danh_tinh_co_ban` vẫn còn cờ nhầm chuỗi `"GPS tắt"` (`CAB-L01-032` và `cab_2019.mp4` trên `CAB-B01`); nếu bổ sung lọc tọa độ số thực (hoặc làm `tuychon_danh_tinh_nang_cao` / bỏ bẫy `"GPS tắt"`) thì Precision bắt buộc của cả nhóm trên `CAB-L01` sẽ đạt **100%** (hiện là 96.3%).

## Điều rút ra

- **Cờ bắt buộc phải mở ảnh mới chốt được (`ghe_tre_khong_tre` và tương tác chéo ở Bài 2):**
  - Với các ghế trẻ em không có `person child` đi kèm trong JSON, script chỉ có thể báo ứng viên mức `thap` (`ghe_tre_khong_tre`) vì không biết trên ảnh có trẻ thật hay không. Khi dùng `xem.py oms` mở trực tiếp 5 ca trên `CAB-B01`, chỉ có **1 ca là lỗi thật thiếu nhãn trẻ** (`img=36, ann=237` ở S3 thấy rõ hình trẻ ngồi trong ghế), còn **4 ca còn lại (`img=10, 18, 37, 39`) đều là ghế trẻ em trống hợp lệ**. Nếu sửa hàng loạt theo cờ mà không mở ảnh sẽ phá hỏng dữ liệu đúng.
  - Ở `TODO-6`, phải rasterize **toàn bộ polygon** trong `segmentation` (`img=22`, `img=24`), đồng thời lọc trừ các ca che ngực (`img=33` thuộc `belt_khong_can_cu`) và lệch ghế (`img=38` thuộc `seat_theo_hong`); tương tự, `seat_theo_hong` cần tránh bắn trùng lên ca đã vi phạm `trung_ghe` (`img=3`) hoặc `ghe_tre_lech` (`img=15`).
- **Lỗi có thể bỏ lọt và cách xử lý:**
  - Script không thể phát hiện: (1) thiếu hoàn toàn nhãn `child_seat` hoặc `item` trên ghế không có `person`, (2) `bbox` bị vẽ quá lỏng hoặc hơi lệch nhưng vẫn đúng `seat`, và (3) mặt nạ dây an toàn vẽ thiếu một đoạn nhỏ không chạm tới cổ tay `10`/`11`. Vì vậy khi kiểm tay ngoài cờ cho Ô 4, cần chọn thêm mẫu ngẫu nhiên trong 22 ảnh OMS không bị gắn cờ để ước lượng tỉ lệ bỏ lọt.
