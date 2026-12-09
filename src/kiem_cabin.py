"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    muc_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        f, cid, pid = r["file"], r["consent_id"], r["person_id"]
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", "clip thật thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if not p:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"không tìm thấy phiếu {cid}")
            continue
        if p["person_id"] != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {p['person_id']}, không khớp {pid}")
        thieu = [c for c in muc_tick if p[c] != "1"]
        if thieu or p["nguoi_tick"] != "nguoi_tham_gia" or p["trang_thai"] == "da_rut":
            ly_do = []
            if thieu:
                ly_do.append("thiếu tick " + ",".join(thieu))
            if p["nguoi_tick"] != "nguoi_tham_gia":
                ly_do.append(f"nguoi_tick={p['nguoi_tick']}")
            if p["trang_thai"] == "da_rut":
                ly_do.append("trang_thai=da_rut")
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    person_splits = defaultdict(set)
    matrix_counts = Counter()
    for r in L["manifest"]:
        f = r["file"]
        sp = L["chia_tap"].get(f)
        if r["source"] != "real":
            if sp == "test":
                flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "dữ liệu synthetic nằm trong tập test")
        else:
            if sp:
                person_splits[r["person_id"]].add(sp)
            nguoi = L["nguoi"].get(r["person_id"])
            if nguoi:
                matrix_counts[(nguoi["phu_kien"], r["light"])] += 1

    for pid, sps in sorted(person_splits.items()):
        if "train" in sps and "test" in sps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{pid} xuất hiện ở cả train và test")

    muc_tieu = L["muc_tieu"]["muc_tieu_moi_o"]
    for pk in L["muc_tieu"]["hang"]:
        for lt in L["muc_tieu"]["cot"]:
            cnt = matrix_counts[(pk, lt)]
            if cnt < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk}×{lt}: {cnt} clip thật < mục tiêu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    for clip, frs in L["frames"].items():
        invalid_frames = [
            int(r["frame"]) for r in frs
            if any(r[col] not in vals for col, vals in GIA_TRI.items())
        ]
        for s, e in gop_frame(invalid_frames):
            flag("dms", clip, f"{s}-{e}", "gia_tri_khong_hop_le", "cao", "DMS", "nhãn frame ngoài GIA_TRI")

        evs = L["events"].get(clip, [])
        valid_by_type = defaultdict(list)
        all_spans_by_type = defaultdict(list)
        for ev in evs:
            s, t = int(ev["start"]), int(ev["end"])
            all_spans_by_type[ev["event"]].append((min(s, t), max(s, t)))
            if s <= t:
                valid_by_type[ev["event"]].append((s, t))

        for ev_type, spans in valid_by_type.items():
            spans.sort()
            for i in range(len(spans) - 1):
                s1, t1 = spans[i]
                s2, t2 = spans[i + 1]
                if s2 <= t1:
                    flag("dms", clip, f"{s2}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                         f"hai sự kiện {ev_type} chồng lấn ({s1}-{t1} và {s2}-{t2})")

        frame_map = {int(r["frame"]): r for r in frs}
        for ev in evs:
            s, t, ten = int(ev["start"]), int(ev["end"]), ev["event"]
            if t < s or t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            sub = [frame_map[f] for f in range(s, t + 1) if f in frame_map]
            if not sub:
                continue
            if ten == "eyes_closed":
                if any(r["eye"] == "open" for r in sub):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         "sự kiện eyes_closed chứa frame eye=open")
            elif ten == "yawn":
                cnt = sum(1 for r in sub if r["mouth"] == "yawn")
                if cnt * 2 < len(sub):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện yawn chỉ có {cnt}/{len(sub)} frame mouth=yawn")
            elif ten == "phone":
                cnt = sum(1 for r in sub if r["gaze"] == "phone")
                if cnt * 2 < len(sub):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện phone chỉ có {cnt}/{len(sub)} frame gaze=phone")

        for ev_type, col, val, min_len in (
            ("eyes_closed", "eye", "closed", SO_FRAME_TOI_THIEU["eyes_closed"]),
            ("yawn", "mouth", "yawn", SO_FRAME_TOI_THIEU["yawn"]),
            ("phone", "gaze", "phone", SO_FRAME_TOI_THIEU["phone"]),
        ):
            spans = all_spans_by_type.get(ev_type, [])
            for rs, re_idx in runs([r[col] == val for r in frs]):
                fs, fe = int(frs[rs]["frame"]), int(frs[re_idx]["frame"])
                run_len = fe - fs + 1
                if run_len < min_len:
                    continue
                max_cov = max((max(0, min(fe, et) - max(fs, es) + 1) for es, et in spans), default=0)
                if max_cov * 2 < run_len:
                    flag("dms", clip, f"{fs}-{fe}", "frame_thieu_su_kien", "cao", "DMS",
                         f"đoạn {col}={val} dài {run_len} frame thiếu sự kiện {ev_type}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frs in L["frames"].items():
        flagged_frames = set()
        pts_cache = {int(r["frame"]): diem_dung_duoc(L, clip, int(r["frame"])) for r in frs}
        for mat in ("mattrai", "matphai"):
            ear_vals = {}
            for r in frs:
                f = int(r["frame"])
                val = ear_mat(pts_cache[f], mat)
                if val is not None:
                    ear_vals[f] = val
            open_ears = [ear_vals[int(r["frame"])] for r in frs if r["eye"] == "open" and int(r["frame"]) in ear_vals]
            if not open_ears:
                continue
            thresh = 0.45 * statistics.median(open_ears)
            low = [
                r["eye"] == "open" and int(r["frame"]) in ear_vals and ear_vals[int(r["frame"])] < thresh
                for r in frs
            ]
            for rs, re_idx in runs(low):
                fs, fe = int(frs[rs]["frame"]), int(frs[re_idx]["frame"])
                if fe - fs + 1 >= 5:
                    flagged_frames.update(range(fs, fe + 1))
        for s, e in gop_frame(flagged_frames):
            flag("dms", clip, f"{s}-{e}", "ear_vs_nhan", "tb", "DMS×Bài 3",
                 "eye=open nhưng EAR < 45% trung vị lúc mở của clip")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    clip_frames = defaultdict(lambda: defaultdict(list))
    for (clip, frame), pts in L["diem"].items():
        if not pts:
            continue
        by_group = defaultdict(list)
        present_sk = set()
        has_occ_out = False
        usable_by_sk = defaultdict(list)
        for p in pts:
            pid = int(p["point_id"])
            by_group[p["group"]].append(pid)
            present_sk.add(p["skeleton"])
            if p["occluded"] == "1" and p["outside"] == "1":
                has_occ_out = True
            if p["x"] != "" and p["outside"] == "0":
                usable_by_sk[p["skeleton"]].append(float(p["x"]))

        if any(len(pids) != len(set(pids)) for pids in by_group.values()):
            clip_frames[clip]["trung_point_id"].append(frame)
        if any(sk not in present_sk for sk in SKELETON):
            clip_frames[clip]["thieu_skeleton"].append(frame)
        if has_occ_out:
            clip_frames[clip]["occ_va_out"].append(frame)

        dao = False
        for l_sk, r_sk in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            lx, rx = usable_by_sk[l_sk], usable_by_sk[r_sk]
            if lx and rx and statistics.mean(lx) >= statistics.mean(rx):
                dao = True
                break
        if dao:
            clip_frames[clip]["dao_trai_phai"].append(frame)

    chi_tiet_map = {
        "trung_point_id": "trùng point_id trong group",
        "thieu_skeleton": "thiếu hẳn skeleton",
        "occ_va_out": "điểm vừa occluded=1 vừa outside=1",
        "dao_trai_phai": "đảo trái/phải theo ảnh (mat/longmay)",
    }
    for clip, rules in sorted(clip_frames.items()):
        for quy_tac, frames in rules.items():
            for s, e in gop_frame(frames):
                flag("dms", clip, f"{s}-{e}", quy_tac, "cao", "Bài 3", chi_tiet_map[quy_tac])

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    img_sizes = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    ten = L["ten_lop"]

    def rasterize(ann, w, h):
        canvas = Image.new("1", (w, h), 0)
        draw = ImageDraw.Draw(canvas)
        for poly in ann.get("segmentation", []):
            pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)]
            if len(pts) >= 3:
                draw.polygon(pts, fill=1)
        return np.asarray(canvas, dtype=bool)

    for img_id, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diag_seats = {
            b.get("attributes", {}).get("seat")
            for b in belts if b.get("attributes", {}).get("part") == "diagonal"
        }
        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") == "fastened" and at.get("seat") and at.get("seat") not in diag_seats:
                flag("oms", img_id, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {at.get('seat')} belt=fastened nhưng thiếu mặt nạ diagonal")

        w, h = img_sizes.get(img_id, (1280, 800))
        belt_masks = [(b, rasterize(b, w, h)) for b in belts]

        for b, mask in belt_masks:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            for p in persons:
                pose = L["pose"].get(p["id"], {})
                hit = False
                for pt_id in (10, 11):
                    r = pose.get(pt_id)
                    if r and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0":
                        ix, iy = int(round(float(r["x"]))), int(round(float(r["y"])))
                        if 0 <= ix < w and 0 <= iy < h and mask[iy, ix]:
                            hit = True
                            break
                if hit:
                    flag("oms", img_id, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ dây chéo #{b['id']} phủ cổ tay pose của person #{p['id']}")

        for i in range(len(belt_masks)):
            b1, m1 = belt_masks[i]
            a1 = int(m1.sum())
            if a1 == 0:
                continue
            for j in range(i + 1, len(belt_masks)):
                b2, m2 = belt_masks[j]
                a2 = int(m2.sum())
                min_a = min(a1, a2)
                if min_a == 0:
                    continue
                inter = int(np.logical_and(m1, m2).sum())
                if inter > 0.30 * min_a:
                    flag("oms", img_id, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ #{b1['id']} và #{b2['id']} trùng {inter / min_a:.0%}")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img_id, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            pose = L["pose"].get(pid)
            if not pose:
                flag("oms", img_id, f"ann={pid}", "thieu_pose", "cao", "Bài 4", f"person #{pid} không có pose")
                continue

            if any(r["occluded"] == "1" and r["outside"] == "1" for r in pose.values()):
                flag("oms", img_id, f"ann={pid}", "pose_occ_out", "cao", "Bài 4", "điểm pose vừa occluded=1 vừa outside=1")

            vis = [pt for pt, r in pose.items() if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"]
            has_head = any(pt in pose and pose[pt]["x"] != "" and pose[pt]["outside"] == "0" for pt in MOC_DAU)
            scopes = {r["scope"] for r in pose.values() if r["scope"]}
            if has_head and len(vis) < NGUONG_POSE_VISIBLE and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img_id, f"ann={pid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ có {len(vis)}/17 điểm Visible nhưng thiếu UNCERTAIN_SCOPE")

            dao = False
            for r_id, l_id in ((6, 7), (12, 13)):
                rr, rl = pose.get(r_id), pose.get(l_id)
                if rr and rl and rr["x"] != "" and rl["x"] != "" and rr["outside"] == "0" and rl["outside"] == "0":
                    if float(rl["x"]) >= float(rr["x"]):
                        dao = True
                        break
            if dao:
                flag("oms", img_id, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R pose theo ảnh ở vai (6/7) hoặc háng (12/13)")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    for clip, fr_list in L["frames"].items():
        ngoai_hop, nhay, doc = [], [], []
        prev_sk = {}
        for r in fr_list:
            f = int(r["frame"])
            x1, y1, x2, y2 = float(r["face_x1"]), float(r["face_y1"]), float(r["face_x2"]), float(r["face_y2"])
            w = x2 - x1
            pts = diem_dung_duoc(L, clip, f)
            if any(x < x1 or x > x2 or y < y1 or y > y2 for x, y in pts.values()):
                ngoai_hop.append(f)

            cur_sk = {}
            jumped = False
            for sk, pids in SKELETON.items():
                sk_pts = {p: pts[p] for p in pids if p in pts}
                if sk_pts:
                    cur_sk[sk] = sk_pts
                    if sk in prev_sk and w > 0:
                        common = [p for p in sk_pts if p in prev_sk[sk]]
                        if common:
                            avg_d = statistics.mean(
                                math.hypot(sk_pts[p][0] - prev_sk[sk][p][0], sk_pts[p][1] - prev_sk[sk][p][1])
                                for p in common
                            )
                            if avg_d > 0.10 * w:
                                jumped = True
            if jumped:
                nhay.append(f)
            prev_sk = cur_sk

            eye_ys = [pts[p][1] for p in SKELETON["mattrai"] + SKELETON["matphai"] if p in pts]
            nose_ys = [pts[p][1] for p in SKELETON["songmui"] if p in pts]
            mouth_ys = [pts[p][1] for p in SKELETON["moingoai"] if p in pts]
            if eye_ys and nose_ys and mouth_ys:
                if not (statistics.mean(eye_ys) < statistics.mean(nose_ys) < statistics.mean(mouth_ys)):
                    doc.append(f)

        for quy_tac, muc, frames, msg in (
            ("diem_ngoai_hop", "tb", ngoai_hop, "điểm landmark nằm ngoài hộp mặt"),
            ("nhay_diem", "tb", nhay, "skeleton nhảy > 10% bề rộng mặt"),
            ("thu_tu_doc", "thap", doc, "thứ tự dọc mắt < mũi < miệng bị đảo"),
        ):
            for s, e in gop_frame(frames):
                flag("dms", clip, f"{s}-{e}", quy_tac, muc, "Bài 3+", msg)

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
