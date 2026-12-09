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

import numpy as np
from PIL import Image, ImageDraw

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

def SKELETON_CUA_DIEM_ID(pid):
    return next((sk for sk, ps in SKELETON.items() if pid in ps), None)

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
TEN_THAT = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
TOA_DO = re.compile(r"-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")

def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2 (check_danh_tinh.py), đã chỉnh: tên dạng Ho_Ten và toạ độ thật.
    Chữ 'GPS' đứng một mình ('GPS tắt') không lộ vị trí nên không cờ."""
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            if TEN_THAT.search(r[cot]):
                flag("hoso", r["file"], cot, "danh_tinh_ten", "cao", "Ô 2", f"có tên người trong cột {cot} (giá trị đã ẩn khỏi report)")
        if TOA_DO.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_gps", "cao", "Ô 2", "có toạ độ trong ghi chú (giá trị đã ẩn khỏi report)")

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
    du_6_o = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"].strip()
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật {r['person_id']} chưa có consent_id" + (f" (ghi chú: {r['ghi_chu']})" if r["ghi_chu"] else ""))
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} thuộc {p['person_id']}, clip của {r['person_id']}")
            continue
        loi = [k for k in du_6_o if p[k].strip() != "1"]
        if p["nguoi_tick"] != "nguoi_tham_gia":
            loi.append("nguoi_tick=" + p["nguoi_tick"])
        if p["trang_thai"] == "da_rut":
            loi.append("da_rut")
        if loi:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}/{p['person_id']}: " + ",".join(loi))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    mf = {r["file"]: r for r in L["manifest"]}
    tap_cua_nguoi = defaultdict(set)
    for f, sp in L["chia_tap"].items():
        r = mf.get(f)
        if r is None:
            continue
        if r["source"] != "real" and sp == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "synthetic nằm trong tập test")
        if r["source"] == "real":
            tap_cua_nguoi[r["person_id"]].add(sp)
    for pid, sps in sorted(tap_cua_nguoi.items()):
        if "train" in sps and "test" in sps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{pid} có clip ở cả train và test")
    mt = L["muc_tieu"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] == "real" and r["person_id"] in L["nguoi"]:
            dem[(L["nguoi"][r["person_id"]]["phu_kien"], r["light"])] += 1
    for pk in mt["hang"]:
        for ls in mt["cot"]:
            if dem[(pk, ls)] < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{ls}", "o_thieu", "cao", "Ô 1",
                     f"{pk} × {ls}: {dem[(pk, ls)]} clip thật < mục tiêu {mt['muc_tieu_moi_o']}")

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
    cot = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, frs in L["frames"].items():
        nhan = {int(f["frame"]): f for f in frs}
        so = sorted(nhan)
        # nhãn ngoài tập giá trị
        for k, hop_le in GIA_TRI.items():
            for s, t in gop_frame([i for i in so if nhan[i][k] not in hop_le]):
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS", f"{k} ngoài tập {hop_le}")
        sk = []
        for e in L["events"].get(clip, []):
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in cot:
                continue
            if t < s:                                   # đã có cờ end_nho_hon_start; vẫn dùng khoảng đảo lại để phủ đoạn nhãn
                sk.append((ten, t, s, e["row"]))
                continue
            sk.append((ten, s, t, e["row"]))
            if t - s + 1 < SO_FRAME_TOI_THIEU[ten]:     # đã có cờ su_kien_qua_ngan
                continue
            k, v = cot[ten]
            gt = [nhan[i][k] for i in range(s, t + 1) if i in nhan]
            if not gt:
                continue
            if ten == "eyes_closed":
                mo = sum(x == "open" for x in gt)
                if mo:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed có {mo}/{len(gt)} frame eye=open")
            elif 2 * sum(x == v for x in gt) < len(gt):
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                     f"dòng {e['row']}: {ten} chỉ {sum(x == v for x in gt)}/{len(gt)} frame {k}={v}")
        # hai sự kiện cùng loại chồng nhau
        for ten in cot:
            ds = sorted(x for x in sk if x[0] == ten)
            for a, b in zip(ds, ds[1:]):
                if b[1] <= a[2]:
                    flag("dms", clip, f"{b[1]}-{min(a[2], b[2])}", "chong_lan", "cao", "DMS",
                         f"{ten}: dòng {a[3]} ({a[1]}-{a[2]}) chồng dòng {b[3]} ({b[1]}-{b[2]})")
        # đoạn nhãn dài mà không có sự kiện
        for ten, (k, v) in cot.items():
            toi_thieu = SO_FRAME_TOI_THIEU[ten]
            for a, b in runs([nhan[i][k] == v for i in so]):
                s, t = so[a], so[b]
                if t - s + 1 < toi_thieu:
                    continue
                phu = sum(max(0, min(t, e) - max(s, st) + 1) for tn, st, e, _ in sk if tn == ten)
                if 2 * phu < t - s + 1:
                    flag("dms", clip, f"{s}-{t}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{k}={v} liên tục {t - s + 1} frame, sự kiện {ten} phủ {phu}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frs in L["frames"].items():
        nhan = {int(f["frame"]): f["eye"] for f in frs}
        for mat in ("mattrai", "matphai"):
            ear = {}
            for fr in nhan:
                e = ear_mat(diem_dung_duoc(L, clip, fr), mat)
                if e is not None:
                    ear[fr] = e
            mo = [ear[fr] for fr in ear if nhan[fr] == "open"]
            if len(mo) < 10:
                continue
            muc_mo = statistics.median(mo)
            thap = [fr for fr in ear if nhan[fr] == "open" and ear[fr] < 0.45 * muc_mo]
            for s, t in gop_frame(thap):
                if t - s + 1 >= 5:
                    tb = statistics.mean(ear[i] for i in range(s, t + 1) if i in ear)
                    flag("dms", clip, f"{s}-{t}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                         f"{mat}: eye=open nhưng EAR~{tb:.2f} < 45% mức mở {muc_mo:.2f} của clip")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    gom = defaultdict(list)                            # (quy_tac, clip, chi_tiet) -> frame
    khoa = set(L["diem"]) | {(c, int(f["frame"])) for c, frs in L["frames"].items() for f in frs}
    for clip, fr in sorted(khoa):
        rows = L["diem"].get((clip, fr), [])
        dem = Counter(int(r["point_id"]) for r in rows)
        for pid, n in sorted(dem.items()):
            if n > 1:
                gom[("trung_point_id", clip, f"Point ID {pid} xuất hiện {n} lần")].append(fr)
        co_sk = {SKELETON_CUA_DIEM_ID(pid) for pid in dem}
        for sk in SKELETON:
            if sk not in co_sk:
                gom[("thieu_skeleton", clip, f"không có dòng nào của skeleton {sk}")].append(fr)
        for r in rows:
            if r["occluded"] == "1" and r["outside"] == "1":
                gom[("occ_va_out", clip, f"điểm {r['point_id']} vừa Occluded vừa Outside")].append(fr)
        xs = defaultdict(list)
        for r in rows:
            if r["x"] != "" and r["outside"] == "0":
                xs[SKELETON_CUA_DIEM_ID(int(r["point_id"]))].append(float(r["x"]))
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            if xs[trai] and xs[phai] and statistics.mean(xs[trai]) >= statistics.mean(xs[phai]):
                gom[("dao_trai_phai", clip, f"{trai} nằm bên phải {phai} trên ảnh")].append(fr)
    for (qt, clip, ct), frs in sorted(gom.items()):
        for s, t in gop_frame(frs):
            flag("dms", clip, f"{s}-{t}", qt, "cao", "Bài 3", ct)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}

    def ve(a, w, h):
        m = Image.new("1", (w, h), 0)
        d = ImageDraw.Draw(m)
        for poly in a.get("segmentation") or []:
            if len(poly) >= 6:
                d.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)], fill=1)
        return np.array(m, dtype=bool)

    for img, anns in L["anh"].items():
        w, h = kich_thuoc[img]
        mat_na = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        bm = {a["id"]: ve(a, w, h) for a in mat_na}
        chay = {(a["attributes"].get("seat"), a["attributes"].get("part")) for a in mat_na}
        for p in nguoi:
            at = p.get("attributes", {})
            seat = at.get("seat")
            if at.get("belt") == "fastened" and (seat, "diagonal") not in chay:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "tb" if at.get("occluded") else "cao", "Bài 2",
                     f"ghế {seat}: belt=fastened nhưng không có mặt nạ diagonal" + (" (người bị che, có thể phải là unknown)" if at.get("occluded") else ""))
            for m in mat_na:
                at_m = m.get("attributes", {})
                if at_m.get("part") != "diagonal" or at_m.get("seat") != seat:
                    continue
                for pt in (10, 11):
                    d = L["pose"].get(p["id"], {}).get(pt)
                    if not d or d["x"] == "" or d["occluded"] != "0" or d["outside"] != "0":
                        continue
                    x, y = int(round(float(d["x"]))), int(round(float(d["y"])))
                    if 0 <= y < h and 0 <= x < w and bm[m["id"]][y, x]:
                        flag("oms", img, f"ann={p['id']};{m['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"cổ tay {pt} (Visible) nằm trong mặt nạ dây chéo {m['id']}")
        for i in range(len(mat_na)):
            for j in range(i + 1, len(mat_na)):
                a, b = mat_na[i], mat_na[j]
                nho = min(bm[a["id"]].sum(), bm[b["id"]].sum())
                if nho and (bm[a["id"]] & bm[b["id"]]).sum() / nho > 0.30:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                         "hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            diem = L["pose"].get(p["id"])
            vi_tri = f"ann={p['id']}"
            if not diem:
                flag("oms", img, vi_tri, "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue
            for pt, d in sorted(diem.items()):
                if d["occluded"] == "1" and d["outside"] == "1":
                    flag("oms", img, vi_tri, "pose_occ_out", "cao", "Bài 4", f"điểm {pt} vừa Occluded vừa Outside")

            def thay(pt):
                d = diem.get(pt)
                return d is not None and d["x"] != "" and d["occluded"] == "0" and d["outside"] == "0"
            so_thay = sum(thay(pt) for pt in range(1, 18))
            uncertain = any(d["scope"] == "UNCERTAIN_SCOPE" for d in diem.values())
            if so_thay < NGUONG_POSE_VISIBLE and not uncertain and any(pt in diem for pt in MOC_DAU):
                flag("oms", img, vi_tri, "pose_thieu_scope", "cao", "Bài 4", f"chỉ {so_thay}/17 điểm Visible, chưa ghi UNCERTAIN_SCOPE")
            for r_, l_ in ((6, 7), (12, 13)):
                if thay(r_) and thay(l_) and float(diem[l_]["x"]) >= float(diem[r_]["x"]):
                    flag("oms", img, vi_tri, "pose_dao_lr", "cao", "Bài 4",
                         f"x({l_})={diem[l_]['x']} không nhỏ hơn x({r_})={diem[r_]['x']}: L phải là trái ảnh")
                    break

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ten_thuong = re.compile(r"\b[a-z]+(?:\.[a-z]+){1,3}_")
    toa_do_rong = re.compile(r"(?<![\d.])-?\d{1,3}\.\d{3,}\s*[,;/]\s*-?\d{1,3}\.\d{3,}(?![\d])|\d{1,3}\s*°\s*\d{1,2}\s*['’]")
    bien_so = re.compile(r"\b\d{2}[A-Z]{1,2}-\d{3}\.\d{2}\b")
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            v = r[cot]
            if ten_thuong.search(v) and not TEN_THAT.search(v):
                flag("hoso", r["file"], cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2", f"có tên dạng chữ thường trong cột {cot} (giá trị đã ẩn)")
            if bien_so.search(v):
                flag("hoso", r["file"], cot, "danh_tinh_bien_so", "cao", "Ô 2", f"có biển số xe trong cột {cot} (giá trị đã ẩn)")
        v = r["ghi_chu"]
        if toa_do_rong.search(v) and not TOA_DO.search(v):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2", "có toạ độ không theo mẫu cơ bản (giá trị đã ẩn)")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    for clip, frs in L["frames"].items():
        nhan = {int(f["frame"]): f["mouth"] for f in frs}
        cao = []
        for fr in sorted(nhan):
            m = mar(diem_dung_duoc(L, clip, fr))
            if m is not None and m >= 0.55 and nhan[fr] not in ("yawn", "occluded"):
                cao.append(fr)
        for s, t in gop_frame(cao):
            if t - s + 1 >= 10:
                flag("dms", clip, f"{s}-{t}", "mar_vs_nhan", "tb", "DMS", f"MAR >= 0,55 trong {t - s + 1} frame nhưng mouth={nhan[s]}")
    kb = {r["file"].rsplit(".", 1)[0]: r["scenario"] for r in L["manifest"] if r["file"].endswith(".mp4")}
    for clip in L["frames"]:
        sc = L["kich_ban"].get(kb.get(clip, ""))
        if sc is None:
            continue
        ky_vong = {}
        for kv in sc["su_kien_ky_vong"].split(";"):
            if "=" in kv:
                k, v = kv.split("=")
                ky_vong[k.strip()] = int(v)
        thuc = Counter(e["event"] for e in L["events"].get(clip, []))
        for ten in sorted(set(ky_vong) | set(thuc)):
            if ky_vong.get(ten, 0) != thuc.get(ten, 0):
                flag("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                     f"{sc['scenario']}: kỳ vọng {ten}={ky_vong.get(ten, 0)}, đã gán {thuc.get(ten, 0)}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]

    def thay(diem, pt):
        d = diem.get(pt)
        return d is not None and d["x"] != "" and d["occluded"] == "0" and d["outside"] == "0"
    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        co_cheo = {(a["attributes"].get("seat")) for a in anns
                   if ten[a["category_id"]] == "seatbelt" and a["attributes"].get("part") == "diagonal"}
        for p in nguoi:
            at, diem = p.get("attributes", {}), L["pose"].get(p["id"], {})
            hong = [(float(diem[k]["x"]), float(diem[k]["y"])) for k in (12, 13)
                    if k in diem and diem[k]["x"] != "" and diem[k]["outside"] == "0"]
            if len(hong) == 2 and at.get("seat"):
                mx, my = (hong[0][0] + hong[1][0]) / 2, (hong[0][1] + hong[1][1]) / 2
                theo_hong = [g for g, (x1, y1, x2, y2) in L["vung_ghe"].items() if x1 <= mx <= x2 and y1 <= my <= y2]
                if theo_hong and at["seat"] not in theo_hong:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"seat={at['seat']} nhưng trung điểm hông ({mx:.0f},{my:.0f}) nằm trong {theo_hong[0]}")
            if (at.get("belt") == "fastened" and diem and not thay(diem, 6) and not thay(diem, 7)
                    and at.get("seat") not in co_cheo):
                flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1 × Bài 4",
                     "belt=fastened nhưng hai vai không Visible và không có mặt nạ dây chéo (nên là unknown?)")
            bx, by, bw, bh = p["bbox"]
            cx, cy = bx + bw / 2, by + bh / 2
            for g in ghe_tre:
                gx, gy, gw, gh = g["bbox"]
                if gx <= cx <= gx + gw and gy <= cy <= gy + gh and at.get("seat") != g["attributes"].get("seat"):
                    flag("oms", img, f"ann={p['id']};{g['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person nằm trong child_seat {g['attributes'].get('seat')} nhưng seat={at.get('seat')}")
        for g in ghe_tre:
            s_ = g["attributes"].get("seat")
            if not any(p.get("attributes", {}).get("seat") == s_ and p.get("attributes", {}).get("age") == "child" for p in nguoi):
                flag("oms", img, f"ann={g['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat {s_} không có person child: ghế trống hay thiếu nhãn trẻ?")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    for clip, frs in L["frames"].items():
        hop = {int(f["frame"]): tuple(float(f[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2")) for f in frs}
        trung_tam, dao = {}, set()
        ngoai = defaultdict(list)
        for fr in sorted(hop):
            x1, y1, x2, y2 = hop[fr]
            le = 0.05 * (x2 - x1)
            d = diem_dung_duoc(L, clip, fr)
            for pid, (x, y) in d.items():
                if not (x1 - le <= x <= x2 + le and y1 - le <= y <= y2 + le):
                    ngoai[pid].append(fr)
            sk = defaultdict(dict)
            for pid, xy in d.items():
                sk[SKELETON_CUA_DIEM_ID(pid)][pid] = xy
            trung_tam[fr] = sk
            tb = lambda n: statistics.mean(v[0] for v in sk[n].values()) if sk.get(n) else None
            for a, b in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                if tb(a) is not None and tb(b) is not None and tb(a) >= tb(b):
                    dao.add(fr)
        for pid, frames_ in sorted(ngoai.items()):
            for s, t in gop_frame(frames_):
                flag("dms", clip, f"{s}-{t}", "diem_ngoai_hop", "tb", "Bài 3", f"điểm {pid} nằm ngoài hộp mặt")
        nhay = defaultdict(list)
        for fr in sorted(hop):
            if fr - 1 not in hop or fr in dao or fr - 1 in dao:
                continue
            rong = hop[fr][2] - hop[fr][0]
            for sk_ten, cur in trung_tam[fr].items():
                truoc = trung_tam[fr - 1].get(sk_ten, {})
                chung = [p for p in cur if p in truoc]
                if len(chung) >= 3:
                    dich = statistics.mean(math.hypot(cur[p][0] - truoc[p][0], cur[p][1] - truoc[p][1]) for p in chung)
                    if dich > 0.10 * rong:
                        nhay[sk_ten].append(fr)
        for sk_ten, frames_ in nhay.items():
            for s, t in gop_frame(frames_):
                flag("dms", clip, f"{s}-{t}", "nhay_diem", "tb", "Bài 3", f"skeleton {sk_ten} nhảy > 10% bề rộng mặt")
        sai_thu_tu = []
        for fr in sorted(hop):
            sk = trung_tam[fr]
            y = lambda n: statistics.mean(v[1] for v in sk[n].values()) if sk.get(n) else None
            m, mui, mieng = (y("mattrai"), y("matphai")), y("songmui"), y("moingoai")
            if None not in m and mui is not None and mieng is not None and not (max(m) < mui < mieng):
                sai_thu_tu.append(fr)
        for s_, t_ in gop_frame(sai_thu_tu):
            flag("dms", clip, f"{s_}-{t_}", "thu_tu_doc", "thap", "Bài 3", "thứ tự dọc mắt < mũi < miệng bị phá (mặt ngửa với camera táp-lô là hợp lệ?)")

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
