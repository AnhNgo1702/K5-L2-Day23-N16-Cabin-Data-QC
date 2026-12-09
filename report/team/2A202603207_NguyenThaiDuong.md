# Báo cáo cá nhân · Day 23

- MSSV: 2A202603207
- Họ và tên: Nguyễn Thái Dương
- Tên nhóm: N16 (L2)

## Phần việc và bằng chứng

DMS: TODO-3 (sự kiện ↔ nhãn frame), TODO-4 (EAR theo từng clip), tuỳ chọn `tuychon_dms_mar_kich_ban`, kiểm 5–6 cờ DMS trên CAB-B01.

Bằng chứng: Quy tắc `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan`, `ear_vs_nhan`, `mar_vs_nhan`, `lech_kich_ban`; issue I-012, I-013, I-014, I-017.

## Điều rút ra

Cờ `ear_vs_nhan` ở cab_1004 (frame 92–109, cả hai mắt) báo `eye=open` nhưng EAR chỉ khoảng 0,05, thấp hơn nhiều so với 45% mức mở 0,30 của chính clip. Đây là câu hỏi: hoặc nhãn `eye=open` sai, hoặc điểm Bài 3 bị lóa. Khi mở `xem.py ear lo/CAB-B01 cab_1004`, tôi thấy sự kiện eyes_closed kéo dài 70–109 nhưng nhãn eye chỉ là closed đến khoảng frame 92 rồi chuyển sang open trong lúc EAR vẫn thấp, nên nhãn eye sai ở frame 92–109 và cờ là đúng. Mức mở được tính theo từng clip vì người đeo kính có EAR lúc mở thấp hơn. Một ngưỡng chung 0,2 sẽ cờ nhầm cả clip (trong lô luyện, clip kính có EAR mở khoảng 0,21). Ngoài ra `lech_kich_ban` báo cab_1003 có 1 sự kiện eyes_closed so với kỳ vọng 2, trùng với cờ `frame_thieu_su_kien` ở frame 230–277. Hai cờ cùng chỉ về một sự kiện thiếu, nên sửa một chỗ là xử lý cả hai.
