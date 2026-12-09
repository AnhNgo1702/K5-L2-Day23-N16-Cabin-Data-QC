# Phân công công việc nhóm 5 người — Day 23 (Nhóm N16 · L2)

- **Fork public:** `https://github.com/AnhNgo1702/K5-L2-Day23-N16-Cabin-Data-QC`
- **Mục tiêu script trên `luyen/CAB-L01`:** Recall bắt buộc ≥ 85%, Precision bắt buộc ≥ 75% (tối thiểu đạt 80% / 70%).
- **Quy ước Git:** Mỗi thành viên làm trên nhánh riêng hoặc tách hàm phụ vào `src/`, gửi **Ngô Trí Anh (Lead)** kiểm tra và merge vào `main` để tránh xung đột `src/kiem_cabin.py`.

---

## 1. Bảng phân công tổng quan

| Thành viên                    | MSSV            | Nhánh Git gợi ý             | Việc trong 60' trên lớp                                                        | Việc chính Lab Assignment                                                                                                                                 | Kiểm chéo cho       |
| ------------------------------- | --------------- | ------------------------------ | --------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- |
| **Ngô Trí Anh (Lead)**  | `2A202604053` | `main` / `feat/bai3-todo5` | Chạy demo, mở 1 cờ DMS, hỗ trợ ghép **TODO-3/4**                      | Setup `TEAM.md`, code **TODO-5** (+ `tuychon_bai3_vi_tri`), tích hợp & chạy lại `report_CAB-B01.csv`, soát hồ sơ nộp                    | Nguyễn Thái Dương |
| **Nguyễn Thái Dương** | `2A202603207` | `feat/dms-todo3-4`           | Code **TODO-3 & TODO-4** trên `CAB-L01`, mở 2 cờ DMS trên `CAB-B01` | Hoàn thiện **TODO-3**, **TODO-4** (+ `tuychon_dms_mar_kich_ban`), kiểm **5–6 cờ DMS** trên `CAB-B01`                            | Vũ Văn Thắng       |
| **Vũ Văn Thắng**       | `2A202603239` | `feat/oms-todo6-7`           | Mở 2 cờ DMS trên `CAB-B01` cùng nhóm                                       | Code **TODO-6**, **TODO-7** (+ `tuychon_oms_nang_cao`), dùng `xem.py oms` kiểm **toàn bộ cờ OMS mức `cao`**                   | Nguyễn Quốc Vương |
| **Nguyễn Quốc Vương** | `2A202604052` | `feat/hoso-todo1-2`          | Soát bảng `hoso/` của `CAB-B01`                                            | Code **TODO-1**, **TODO-2** (+ `tuychon_danh_tinh_nang_cao`), kiểm **5–6 cờ `hoso`**, viết `report/team/group_report.md` (Ô 4) | Ngô Trí Anh         |
| **Nguyễn Tuấn Dũng**   | `2A202603345` | `feat/prompt-issue`          | Ghi 5 dòng đầu`issue_list.csv` trong lớp                                    | Viết `ket-qua/prompt_ai.md` (5 sai, 5 đúng), tổng hợp `ket-qua/issue_list.csv` (≥ 20 cờ), kiểm 3–5 mẫu ngoài cờ                             | Ngô Trí Anh         |

---

## 2. Chi tiết task từng thành viên

### 1) Ngô Trí Anh (`2A202604053`) — Lead: Setup, TODO-5 & Tích hợp

- [ ] Mời đủ 4 thành viên vào repo fork (đảm bảo fork đang **Public**).
- [ ] Code **`todo5_bai3_cau_truc(L)`** trong `src/kiem_cabin.py` (`phan="dms"`, gộp frame bằng `gop_frame()`):
  - `trung_point_id`: lặp `point_id` trong cùng `group`.
  - `thieu_skeleton`: skeleton trong `SKELETON` không có dòng nào ở frame đó.
  - `occ_va_out`: điểm có `occluded == "1"` và `outside == "1"`.
  - `dao_trai_phai`: trung bình `x` của `mattrai` (14–21) ≥ `matphai` (22–29) hoặc `longmaytrai` (0–4) ≥ `longmayphai` (5–9).
- [ ] *(Điểm cộng)* Code `tuychon_bai3_vi_tri(L)` (`diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc`).
- [ ] Merge code từ Dương, Thắng, Vương; **nhớ bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`** sau khi ghép `TODO-1`.
- [ ] Cùng Vương chốt quyết định lô (`Release` / `Hold` / `Rework`) và chạy kiểm tra cuối trên commit nộp (xem Mục 4).

### 2) Nguyễn Thái Dương (`2A202603207`) — DMS: TODO-3 & TODO-4

- [ ] Code **`todo3_dms_su_kien_vs_frame(L)`** (`phan="dms"`):
  - `su_kien_vs_frame`: sự kiện `eyes_closed` có frame `eye == "open"`; `yawn`/`phone` có < 50% frame khớp nhãn.
  - `frame_thieu_su_kien`: dùng `runs()` tìm đoạn `eye=closed` ≥ 16, `mouth=yawn` ≥ 30, `gaze=phone` ≥ 30 mà không có sự kiện cùng loại phủ ≥ 50%.
  - `gia_tri_khong_hop_le`: nhãn ngoài `GIA_TRI` (gộp bằng `gop_frame()`).
  - `chong_lan`: 2 sự kiện cùng loại giao nhau.
- [ ] Code **`todo4_dms_ear(L)`** (`phan="dms"`):
  - Tính trung vị EAR khi `eye == "open"` cho **từng clip, từng mắt** (`ear_mat`).
  - Cờ đoạn ≥ 5 frame `eye == "open"` mà `ear < 0.45 * median_open` -> `ear_vs_nhan`.
- [ ] *(Điểm cộng)* Code `tuychon_dms_mar_kich_ban(L)` (`mar_vs_nhan`, `lech_kich_ban`).
- [ ] Mở **5–6 cờ DMS** trên `lo/CAB-B01` bằng `python src/xem.py dms ...` và `xem.py ear ...`, lưu ảnh cắt (nếu cần) vào `ket-qua/issue/` và gửi kết quả cho Dũng đưa vào `issue_list.csv`.

### 3) Vũ Văn Thắng (`2A202603239`) — OMS: TODO-6 & TODO-7

- [ ] Code **`todo6_bai2_mat_na(L)`** (`phan="oms"`, `doi_tuong=img_id`):
  - `thieu_mat_na`: `person` `belt=fastened` nhưng không có `seatbelt` `part=diagonal` cùng `seat`.
  - `mat_na_phu_tay`: cổ tay (`10`, `11`) Visible nằm trong polygon `seatbelt` `part=diagonal` (`vi_tri=f"ann={belt_id};{person_id}"`).
  - `mat_na_trung`: 2 mặt nạ `seatbelt` giao nhau > 30% diện tích mặt nạ nhỏ hơn.
- [ ] Code **`todo7_bai4_pose(L)`** (`phan="oms"`, `doi_tuong=img_id`, `vi_tri=f"ann={person_id}"`):
  - `thieu_pose`: `person` không có pose trong `pose_points.csv`.
  - `pose_occ_out`: điểm có `occluded == "1"` và `outside == "1"`.
  - `pose_thieu_scope`: < 6 điểm Visible (khi còn mốc đầu 1–5) mà `scope != "UNCERTAIN_SCOPE"`.
  - `pose_dao_lr`: `x(7) >= x(6)` hoặc `x(13) >= x(12)` (**không** kiểm cổ tay 10, 11).
- [ ] *(Điểm cộng)* Code `tuychon_oms_nang_cao(L)` (`seat_theo_hong`, `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`).
- [ ] Chạy `python src/xem.py oms lo/CAB-B01 <image_id>` để kiểm **100% cờ OMS mức `cao`** từ script của nhóm, cắt ảnh lỗi vào `ket-qua/issue/` và gửi cho Dũng đưa vào `issue_list.csv`.

### 4) Nguyễn Quốc Vương (`2A202604052`) — Hồ sơ: TODO-1, TODO-2 & Ô 4

- [ ] Code **`todo1_hoso_phieu(L)`** (`phan="hoso"`, `doi_tuong=r["file"]`, `vi_tri="consent_id"`):
  - Chỉ kiểm `source == "real"` (không cờ `synthetic`).
  - `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` (đủ 6 ô tick = `"1"`, `nguoi_tick == "nguoi_tham_gia"`, `trang_thai != "da_rut"`).
- [ ] Code **`todo2_hoso_chia_tap_ma_tran(L)`** (`phan="hoso"`):
  - `synth_trong_test` (`vi_tri="split"`): `source == "synthetic"` nhưng ở `test`.
  - `ro_ri_nguoi` (`doi_tuong=person_id`, `vi_tri="split"`): xuất hiện ở cả `train` và `test`.
  - `o_thieu` (`doi_tuong="ma_tran"`, `vi_tri=f"{phu_kien}|{light}"`): đếm clip **thật** < `muc_tieu_moi_o`.
- [ ] *(Điểm cộng)* Code `tuychon_danh_tinh_nang_cao(L)` (`danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so`).
- [ ] Kiểm tra tay **5–6 cờ `hoso`** trên `lo/CAB-B01` (ghi rõ tên bảng, khóa dòng, tên cột) gửi cho Dũng đưa vào `issue_list.csv`.
- [ ] Hoàn thiện **`report/team/group_report.md` (Ô 4)**: khớp số liệu từ `ket-qua/report_CAB-B01.csv`, ghi phần còn lọt/báo nhầm và quyết định lô kèm mã issue.

### 5) Nguyễn Tuấn Dũng (`2A202603345`) — Prompt AI & Tổng hợp Issue List *(phần nhẹ nhất)*

- [ ] Hoàn thiện **`ket-qua/prompt_ai.md`** theo `mau/prompt_ai.md`:
  - Viết prompt đủ 4 phần (ví dụ dựa trên quy tắc EAR hoặc một quy tắc `TODO`).
  - Thử trên 5 ca sai cố ý (ra đủ 5 cờ) và 5 ca đúng (ra 0 cờ), ghi lại kết quả.
- [ ] Tổng hợp **`ket-qua/issue_list.csv`** từ `mau/issue_list.csv` dựa trên kết quả kiểm của Anh, Dương, Thắng, Vương:
  - Đủ **≥ 20 cờ**, gồm toàn bộ cờ OMS mức `cao`.
  - **Xóa 2 dòng ví dụ `I-001`, `I-002`** trước khi nộp.
  - Kiểm tra đủ các cột: `anh_cat_hoac_toa_do`, `bai_phien_ban_dieu_khoan`, `quyet_dinh`, `viec_can_lam`, `nguoi_xu_ly`, `quy_tac_script`.
- [ ] Chọn **3–5 ảnh/clip không bị cờ** trong `lo/CAB-B01` để kiểm tay nhanh, gửi số liệu cho Vương điền Mục 2 của `group_report.md`.

---

## 3. Việc bắt buộc CẢ 5 THÀNH VIÊN tự làm riêng

- [ ] Tạo báo cáo cá nhân trong `report/team/` (theo `mau/bao_cao_ca_nhan.md`) và commit lên fork:
  - `report/team/2A202604053_NgoTriAnh.md`
  - `report/team/2A202603207_NguyenThaiDuong.md`
  - `report/team/2A202603239_VuVanThang.md`
  - `report/team/2A202604052_NguyenQuocVuong.md`
  - `report/team/2A202603345_NguyenTuanDung.md`
- [ ] Điền Ô 5 tự chấm vào `local/tu_cham_<MSSV>.csv` (theo `mau/tu_cham.csv`) — **giữ ở máy local, không push lên Git**, nộp riêng lên LMS.
- [ ] Tự nộp **URL fork public** của nhóm trên LMS bằng tài khoản cá nhân trước hạn Day 24.

---

## 4. Checklist nghiệm thu cuối của Lead trước khi chốt nộp

```powershell
# 1. Chấm thử trên lô luyện (mục tiêu Recall >= 85%, Precision >= 75%)
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv

# 2. Chạy unit test
python -m unittest discover -s tests

# 3. Sinh report chính thức trên đúng commit cuối
python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv

# 4. Kiểm tra các file cần nộp
git status --short
```

- [ ] Có đủ: `TEAM.md`, `src/kiem_cabin.py`, `ket-qua/report_CAB-B01.csv`, `ket-qua/issue_list.csv`, `ket-qua/prompt_ai.md`, `report/team/group_report.md`, và **5 file** `report/team/<MSSV>_<HoTen>.md`.
- [ ] Không sửa bất kỳ file dữ liệu đầu vào nào trong `lo/` và `luyen/`.
- [ ] Push toàn bộ lên `origin/main`.
