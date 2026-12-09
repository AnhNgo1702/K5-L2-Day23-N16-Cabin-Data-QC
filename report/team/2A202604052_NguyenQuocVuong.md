# Báo cáo cá nhân · Day 23

- MSSV: 2A202604052
- Họ và tên: Nguyễn Quốc Vương
- Tên nhóm: N16 (L2)

## Phần việc và bằng chứng

Hồ sơ: TODO-1 (phiếu đồng ý), TODO-2 (chia tập, ma trận phủ), tuỳ chọn `tuychon_danh_tinh_nang_cao`, kiểm 5–6 cờ hồ sơ, viết Ô 4 trong `report/team/group_report.md`.

Bằng chứng: Quy tắc `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`, `synth_trong_test`, `ro_ri_nguoi`, `o_thieu`, `danh_tinh_*`; issue I-018 đến I-027.

## Điều rút ra

Synthetic không cần phiếu đồng ý, nên bản cơ bản trong video cờ nhầm toàn bộ synthetic có consent_id trống (21 dòng trong lô luyện). Tôi sửa bằng cách chỉ kiểm clip `source=real` và bỏ checker cũ khỏi `main()`. Trong lô CAB-B01, các phiếu bị cờ gồm C021 (đã rút, 5 clip), C026 (cột rut_lai không tick, 6 clip) và C045 (do nhân viên tick thay vì người tham gia, 4 clip). Một phiếu hỏng kéo theo nhiều clip, nên phải xử lý theo người (P021, P026, P045), không theo từng file. Với tên và toạ độ, tôi chỉ cờ khi có tên dạng Họ_Tên hoặc toạ độ thật. Dòng chỉ ghi "GPS tắt" không lộ vị trí nên không cờ. Báo cáo cũng không chép giá trị nhạy cảm, chỉ ghi là đã ẩn. Lỗi có thể lọt là dạng tên hoặc biển số chưa gặp. Vì các lỗi hồ sơ này chặn việc giao lô nên Ô 4 đề xuất Hold.
