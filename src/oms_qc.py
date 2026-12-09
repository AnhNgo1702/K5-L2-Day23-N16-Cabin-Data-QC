"""oms_qc.py — Mô-đun kiểm tra QC phần OMS (Bài 1, Bài 2, Bài 4) cho Day 23.

Tách riêng để tránh xung đột khi ghép nhánh trong nhóm. Các quy tắc tuân thủ
guideline Day 22 và quy ước trong `cabin_chuan.py` + `docs/ma-quy-tac.md`.
"""
import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import MOC_DAU, NGUONG_POSE_VISIBLE


def _image_sizes(L):
    """Ánh xạ image_id -> (width, height) từ COCO metadata."""
    return {img["id"]: (img["width"], img["height"]) for img in L["coco"].get("images", [])}


def _is_visible(row):
    """Điểm có tọa độ, không occluded và không outside."""
    return bool(row and row["x"] != "" and row["occluded"] == "0" and row["outside"] == "0")


def _has_coords(row):
    """Điểm có tọa độ trong ảnh (outside=0)."""
    return bool(row and row["x"] != "" and row["outside"] == "0")


def _rasterize_mask(segmentation, width, height):
    """Vẽ tất cả polygon của một annotation seatbelt thành mask nhị phân (H, W)."""
    im = Image.new("1", (width, height), 0)
    draw = ImageDraw.Draw(im)
    for poly in segmentation or []:
        if len(poly) >= 6:
            pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)]
            draw.polygon(pts, fill=1)
    return np.asarray(im, dtype=bool)


def _bbox_intersects(b1, b2):
    """Kiểm tra hai bbox [x, y, w, h] có giao nhau hay không."""
    x1, y1, w1, h1 = b1
    x2, y2, w2, h2 = b2
    return min(x1 + w1, x2 + w2) > max(x1, x2) and min(y1 + h1, y2 + h2) > max(y1, y2)


def _hip_seat(pose, vung_ghe):
    """Xác định ghế theo trung điểm hông (12, 13) dựa trên so_do_ghe.json."""
    r12, r13 = pose.get(12), pose.get(13)
    if not (_has_coords(r12) and _has_coords(r13)):
        return None
    mx = (float(r12["x"]) + float(r13["x"])) / 2.0
    my = (float(r12["y"]) + float(r13["y"])) / 2.0
    for seat, (x1, y1, x2, y2) in vung_ghe.items():
        if x1 <= mx <= x2 and y1 <= my <= y2:
            return seat
    return None


def _shoulders_hidden(pose):
    """Trả True nếu có pose nhưng cả hai vai (6, 7) đều không Visible."""
    return bool(pose) and (not _is_visible(pose.get(6))) and (not _is_visible(pose.get(7)))


def _person_in_box(p_bbox, cs_bbox):
    """Kiểm tra person nằm trong bbox child_seat (theo tâm hoặc diện tích giao > 50%)."""
    px, py, pw, ph = p_bbox
    cx, cy, cw, ch = cs_bbox
    mx, my = px + pw / 2.0, py + ph / 2.0
    if cx <= mx <= cx + cw and cy <= my <= cy + ch:
        return True
    ix1, iy1 = max(px, cx), max(py, cy)
    ix2, iy2 = min(px + pw, cx + cw), min(py + ph, cy + ch)
    if ix2 <= ix1 or iy2 <= iy1 or pw * ph <= 0:
        return False
    return ((ix2 - ix1) * (iy2 - iy1)) / (pw * ph) > 0.5


def kiem_bai2_mat_na(L, flag):
    """TODO-6 (Bài 2): thiếu mặt nạ dây chéo, mặt nạ phủ tay, hai mặt nạ trùng >30%."""
    ten = L["ten_lop"]
    sizes = _image_sizes(L)
    vung = L.get("vung_ghe", {})

    for img, anns in L["anh"].items():
        w, h = sizes.get(img, (1280, 800))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diags = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]
        diag_seats = {
            b.get("attributes", {}).get("seat")
            for b in diags
            if b.get("attributes", {}).get("seat")
        }

        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            if at.get("belt") == "fastened" and seat and seat not in diag_seats:
                pose = L["pose"].get(p["id"], {})
                # Tránh cờ nhầm sang lỗi belt_khong_can_cu (che ngực) hoặc seat_theo_hong.
                if _shoulders_hidden(pose):
                    continue
                s_hip = _hip_seat(pose, vung)
                if s_hip and s_hip != seat and s_hip in diag_seats:
                    continue
                flag(
                    "oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                    f"ghế {seat} belt=fastened nhưng thiếu mặt nạ diagonal",
                )

        if not belts:
            continue
        masks = {b["id"]: _rasterize_mask(b.get("segmentation", []), w, h) for b in belts}

        seen_pairs = set()
        for p in persons:
            pose = L["pose"].get(p["id"], {})
            for wpt in (10, 11):
                row = pose.get(wpt)
                if not _is_visible(row):
                    continue
                ix, iy = int(round(float(row["x"]))), int(round(float(row["y"])))
                if not (0 <= ix < w and 0 <= iy < h):
                    continue
                for b in diags:
                    if masks[b["id"]][iy, ix] and (b["id"], p["id"]) not in seen_pairs:
                        seen_pairs.add((b["id"], p["id"]))
                        flag(
                            "oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                            f"mặt nạ #{b['id']} phủ cổ tay điểm {wpt} của person #{p['id']}",
                        )

        for i in range(len(belts)):
            for j in range(i + 1, len(belts)):
                b1, b2 = belts[i], belts[j]
                if not _bbox_intersects(b1["bbox"], b2["bbox"]):
                    continue
                m1, m2 = masks[b1["id"]], masks[b2["id"]]
                min_a = min(int(m1.sum()), int(m2.sum()))
                if min_a == 0:
                    continue
                ratio = int(np.logical_and(m1, m2).sum()) / min_a
                if ratio > 0.30:
                    flag(
                        "oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                        f"hai mặt nạ trùng {ratio:.0%} diện tích mặt nạ nhỏ hơn",
                    )


def kiem_bai4_pose(L, flag):
    """TODO-7 (Bài 4): thiếu pose, occ+out, thiếu UNCERTAIN_SCOPE, đảo L/R vai & hông."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            pose = L["pose"].get(p["id"])
            if not pose:
                flag(
                    "oms", img, f"ann={p['id']}", "thieu_pose", "cao", "Bài 4",
                    "person không có pose trong pose_points.csv",
                )
                continue

            occ_out = sorted(
                pt for pt, r in pose.items()
                if r["occluded"] == "1" and r["outside"] == "1"
            )
            if occ_out:
                flag(
                    "oms", img, f"ann={p['id']}", "pose_occ_out", "cao", "Bài 4",
                    f"điểm {occ_out} vừa occluded=1 vừa outside=1",
                )

            vis_count = sum(1 for r in pose.values() if _is_visible(r))
            has_head = any(_has_coords(pose.get(pt)) for pt in MOC_DAU)
            has_scope = any(r.get("scope", "").strip() == "UNCERTAIN_SCOPE" for r in pose.values())
            if vis_count < NGUONG_POSE_VISIBLE and has_head and not has_scope:
                flag(
                    "oms", img, f"ann={p['id']}", "pose_thieu_scope", "cao", "Bài 4",
                    f"chỉ {vis_count}/17 điểm Visible (còn mốc đầu) nhưng thiếu UNCERTAIN_SCOPE",
                )

            dao = []
            if (_has_coords(pose.get(6)) and _has_coords(pose.get(7))
                    and float(pose[7]["x"]) >= float(pose[6]["x"])):
                dao.append("vai(7>=6)")
            if (_has_coords(pose.get(12)) and _has_coords(pose.get(13))
                    and float(pose[13]["x"]) >= float(pose[12]["x"])):
                dao.append("hong(13>=12)")
            if dao:
                flag(
                    "oms", img, f"ann={p['id']}", "pose_dao_lr", "cao", "Bài 4",
                    "đảo L/R theo ảnh: " + ", ".join(dao),
                )


def kiem_oms_nang_cao(L, flag):
    """Tuỳ chọn (+) OMS nâng cao: seat theo hông, belt không căn cứ, ghế trẻ em."""
    ten = L["ten_lop"]
    vung = L.get("vung_ghe", {})

    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        cseats = [a for a in anns if ten[a["category_id"]] == "child_seat"]

        # Xác định các person đã thuộc nhóm vi phạm trung_ghe để tránh bắn trùng seat_theo_hong.
        by_seat = {}
        for p in persons:
            s = p.get("attributes", {}).get("seat")
            if s:
                by_seat.setdefault(s, []).append(p)
        dup_seat_pids = set()
        for ps in by_seat.values():
            ages = {p.get("attributes", {}).get("age") or "chua_gan" for p in ps}
            if len(ps) > 1 and not (len(ps) == 2 and ages == {"adult", "child"}):
                dup_seat_pids.update(p["id"] for p in ps)

        ghe_tre_lech_pids = set()
        for cs in cseats:
            cs_seat = cs.get("attributes", {}).get("seat")
            inside = [p for p in persons if _person_in_box(p["bbox"], cs["bbox"])]
            for p in inside:
                p_seat = p.get("attributes", {}).get("seat")
                if p_seat and cs_seat and p_seat != cs_seat:
                    ghe_tre_lech_pids.add(p["id"])
                    flag(
                        "oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                        f"person #{p['id']} ({p_seat}) nằm trong child_seat #{cs['id']} ({cs_seat})",
                    )
            has_child_same_seat = any(
                p.get("attributes", {}).get("age") == "child"
                and p.get("attributes", {}).get("seat") == cs_seat
                for p in persons
            )
            if not has_child_same_seat and not inside:
                flag(
                    "oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                    f"child_seat #{cs['id']} ({cs_seat}) không có nhãn trẻ (mức thấp, cần mở ảnh kiểm)",
                )

        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            pose = L["pose"].get(p["id"], {})

            s_hip = _hip_seat(pose, vung)
            if (
                s_hip
                and seat
                and s_hip != seat
                and p["id"] not in dup_seat_pids
                and p["id"] not in ghe_tre_lech_pids
            ):
                flag(
                    "oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                    f"gán seat={seat} nhưng trung điểm hông (12-13) thuộc {s_hip}",
                )

            if at.get("belt") == "fastened" and _shoulders_hidden(pose):
                flag(
                    "oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                    f"ghế {seat} belt=fastened nhưng cả hai vai (6,7) không Visible",
                )
