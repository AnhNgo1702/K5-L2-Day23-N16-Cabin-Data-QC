# Báo cáo cá nhân · Day 23

- MSSV: 2A202603345
- Họ và tên: Nguyễn Tuấn Dũng
- Tên nhóm: N16 (L2)

## Phần việc và bằng chứng

Prompt AI và tổng hợp: `ket-qua/prompt_ai.md` (5 ca sai, 5 ca đúng), `ket-qua/issue_list.csv` (từ 20 cờ), kiểm 3–5 ảnh/clip ngoài cờ.

Bằng chứng: `ket-qua/prompt_ai.md`, `tests/test_todo1.py`, `ket-qua/issue_list.csv`; kiểm mẫu ngoài cờ (ghi số liệu cho Vương điền Mục 2 Ô 4).

## Điều rút ra

Bộ thử trong `tests/test_todo1.py` cho thấy quy tắc phiếu ra đủ 5 cờ ở 5 ca sai và 0 cờ ở 5 ca đúng. Nhưng bộ thử này do nhóm tự viết cùng với quy tắc, nên chưa phải kiểm độc lập. Để ước lượng phần script bỏ lọt, nhóm mở 4 mục không bị cờ trong lô CAB-B01 (oms_0002, oms_0014, oms_0025 và cab_1008 frame 40) bằng `xem.py`: cả 4 đều không thấy lỗi, nhưng mẫu quá nhỏ nên chưa kết luận chắc được. Loại lỗi script không thấy được là box lỏng và nhãn người thiếu hẳn (chỉ thấy gián tiếp qua ghế trẻ em "trống"), nên lần sau nên lấy mẫu lớn hơn. Số liệu này đã được điền vào Mục 2 của Ô 4.
