"""Unit tests and CAB-L01 integration checks for OMS QC (TODO-6, TODO-7, bonus)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cham_report as grade
import kiem_cabin as qc


def _pt(x, y, occ="0", out="0", scope=""):
    return {"x": str(x), "y": str(y), "occluded": occ, "outside": out, "scope": scope}


def _full_pose(x_l=950, x_r=1000, scope=""):
    pose = {}
    for pt in range(1, 18):
        x = x_l if pt % 2 else x_r
        if pt == 1:
            x = (x_l + x_r) / 2
        pose[pt] = _pt(x, 300 + pt * 10, scope=scope)
    return pose


class OmsUnitTest(unittest.TestCase):
    def _lot(self, anns, poses=None, vung=None):
        return {
            "coco": {"images": [{"id": 1, "width": 1280, "height": 800}]},
            "ten_lop": {1: "person", 2: "child_seat", 3: "item", 4: "seatbelt"},
            "anh": {1: anns},
            "pose": poses or {},
            "vung_ghe": vung or {"S1": [770, 430, 1190, 800], "S4": [530, 120, 750, 400]},
        }

    def test_todo6_thieu_mat_na_and_cross_rule_suppression(self):
        # 1) True missing diagonal mask -> flagged
        lot1 = self._lot(
            [{"id": 10, "category_id": 1, "bbox": [850, 400, 200, 300],
              "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}}],
            poses={10: _full_pose()},
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lot1)
            self.assertEqual([f["quy_tac"] for f in qc.FLAGS], ["thieu_mat_na"])

        # 2) Shoulders hidden (chest occluded -> belt_khong_can_cu) -> not flagged as thieu_mat_na
        pose_hidden = _full_pose()
        pose_hidden[6]["occluded"] = "1"
        pose_hidden[7]["occluded"] = "1"
        lot2 = self._lot(
            [{"id": 11, "category_id": 1, "bbox": [550, 130, 150, 180],
              "attributes": {"seat": "S4", "age": "adult", "belt": "fastened"}}],
            poses={11: pose_hidden},
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lot2)
            self.assertEqual(qc.FLAGS, [])

        # 3) Hip in S4 where diagonal belt exists -> seat_theo_hong, not thieu_mat_na
        pose_s4 = _full_pose(x_l=600, x_r=660)
        pose_s4[12] = _pt(660, 300)
        pose_s4[13] = _pt(600, 300)
        lot3 = self._lot(
            [
                {"id": 12, "category_id": 1, "bbox": [550, 130, 200, 180],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                {"id": 13, "category_id": 4, "bbox": [600, 200, 50, 100],
                 "segmentation": [[600, 200, 650, 200, 650, 300, 600, 300]],
                 "attributes": {"part": "diagonal", "seat": "S4"}},
            ],
            poses={12: pose_s4},
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lot3)
            self.assertEqual(qc.FLAGS, [])

    def test_todo6_mat_na_phu_tay_single_vs_split_multipolygon(self):
        pose = _full_pose()
        pose[10] = _pt(150, 150)  # wrist 10 visible at (150, 150)
        # Single solid polygon covering (150, 150) -> flagged
        lot_bad = self._lot(
            [
                {"id": 20, "category_id": 1, "bbox": [100, 100, 200, 200],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                {"id": 21, "category_id": 4, "bbox": [100, 100, 100, 100],
                 "segmentation": [[100, 100, 200, 100, 200, 200, 100, 200]],
                 "attributes": {"part": "diagonal", "seat": "S1"}},
            ],
            poses={20: pose},
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lot_bad)
            self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS],
                             [("mat_na_phu_tay", "ann=21;20")])

        # Split 2-polygon mask leaving gap around (150, 150) -> valid, 0 flags
        lot_ok = self._lot(
            [
                {"id": 20, "category_id": 1, "bbox": [100, 100, 200, 200],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                {"id": 21, "category_id": 4, "bbox": [100, 100, 100, 100],
                 "segmentation": [
                     [100, 100, 140, 100, 140, 200, 100, 200],
                     [160, 100, 200, 100, 200, 200, 160, 200],
                 ],
                 "attributes": {"part": "diagonal", "seat": "S1"}},
            ],
            poses={20: pose},
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lot_ok)
            self.assertEqual(qc.FLAGS, [])

    def test_todo6_mat_na_trung_threshold(self):
        # >30% overlap flagged; small <15% diagonal+lap overlap not flagged
        lot = self._lot([
            {"id": 30, "category_id": 4, "bbox": [100, 100, 100, 100],
             "segmentation": [[100, 100, 200, 100, 200, 200, 100, 200]],
             "attributes": {"part": "lap", "seat": "S1"}},
            {"id": 31, "category_id": 4, "bbox": [110, 100, 100, 100],
             "segmentation": [[110, 100, 210, 100, 210, 200, 110, 200]],
             "attributes": {"part": "lap", "seat": "S1"}},
            {"id": 32, "category_id": 4, "bbox": [500, 500, 100, 10],
             "segmentation": [[500, 500, 600, 500, 600, 510, 500, 510]],
             "attributes": {"part": "lap", "seat": "S2"}},
            {"id": 33, "category_id": 4, "bbox": [500, 410, 10, 100],
             "segmentation": [[500, 410, 510, 410, 510, 510, 500, 510]],
             "attributes": {"part": "diagonal", "seat": "S2"}},
        ])
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lot)
            self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS],
                             [("mat_na_trung", "ann=30;31")])

    def test_todo7_pose_rules_and_crossed_wrists_allowed(self):
        # p1: missing pose; p2: occ+out & missing UNCERTAIN_SCOPE; p3: valid UNCERTAIN_SCOPE;
        # p4: valid crossed wrists (x11 > x10) with normal shoulders/hips; p5: swapped shoulders
        p2_pose = {pt: _pt("", "", occ="0", out="1") for pt in range(1, 18)}
        p2_pose[1] = _pt(950, 300)
        p2_pose[2] = _pt(970, 290)
        p2_pose[14] = _pt(950, 500, occ="1", out="1")

        p3_pose = {pt: _pt("", "", occ="0", out="1", scope="UNCERTAIN_SCOPE") for pt in range(1, 18)}
        for pt in (1, 2, 3, 4, 5):
            p3_pose[pt] = _pt(950, 300, scope="UNCERTAIN_SCOPE")

        p4_pose = _full_pose(x_l=900, x_r=1000)
        p4_pose[10] = _pt(910, 450)
        p4_pose[11] = _pt(990, 450)  # crossed wrists are valid

        p5_pose = _full_pose(x_l=900, x_r=1000)
        p5_pose[6] = _pt(900, 360)
        p5_pose[7] = _pt(1000, 370)  # swapped shoulder L >= R

        lot = self._lot(
            [{"id": i, "category_id": 1, "bbox": [0, 0, 10, 10], "attributes": {}} for i in (1, 2, 3, 4, 5)],
            poses={2: p2_pose, 3: p3_pose, 4: p4_pose, 5: p5_pose},
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo7_bai4_pose(lot)
            got = {(f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("ann=1", "thieu_pose"),
                ("ann=2", "pose_occ_out"),
                ("ann=2", "pose_thieu_scope"),
                ("ann=5", "pose_dao_lr"),
            })

    def test_bonus_oms_rules(self):
        # p1: seat=S1 but hips in S4 + chest visible -> seat_theo_hong only
        p1_pose = _full_pose(x_l=600, x_r=660)
        p1_pose[12] = _pt(660, 300)
        p1_pose[13] = _pt(600, 300)

        # p2: belt=fastened, shoulders hidden -> belt_khong_can_cu
        p2_pose = _full_pose(x_l=850, x_r=950)
        p2_pose[6]["occluded"] = "1"
        p2_pose[7]["occluded"] = "1"

        # p3: legs occluded (14-17), chest visible -> NOT belt_khong_can_cu
        p3_pose = _full_pose(x_l=850, x_r=950)
        for pt in (14, 15, 16, 17):
            p3_pose[pt]["occluded"] = "1"

        # p4 (S5) inside child_seat cs1 (S4) -> ghe_tre_lech (no duplicate ghe_tre_khong_tre)
        # cs2 (S1) truly has no child -> ghe_tre_khong_tre
        lot = self._lot(
            [
                {"id": 1, "category_id": 1, "bbox": [800, 450, 100, 100],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "bbox": [180, 450, 100, 100],
                 "attributes": {"seat": "S2", "age": "adult", "belt": "fastened"}},
                {"id": 3, "category_id": 1, "bbox": [250, 130, 100, 100],
                 "attributes": {"seat": "S5", "age": "adult", "belt": "fastened"}},
                {"id": 4, "category_id": 1, "bbox": [595, 200, 80, 100],
                 "attributes": {"seat": "S5", "age": "child", "belt": "unknown"}},
                {"id": 5, "category_id": 2, "bbox": [590, 175, 90, 155],
                 "attributes": {"seat": "S4"}},
                {"id": 6, "category_id": 2, "bbox": [1050, 175, 90, 155],
                 "attributes": {"seat": "S3"}},
            ],
            poses={1: p1_pose, 2: p2_pose, 3: p3_pose},
        )
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_oms_nang_cao(lot)
            got = {(f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("ann=1", "seat_theo_hong"),
                ("ann=2", "belt_khong_can_cu"),
                ("ann=4;5", "ghe_tre_lech"),
                ("ann=6", "ghe_tre_khong_tre"),
            })

    def test_bonus_seat_theo_hong_deduplication(self):
        # 2 adults both labeled S1 (trung_ghe), second one's hip is in S4 -> suppressed
        # plus solo adult labeled S4 whose hip is in S1 -> still flagged
        p2_pose = _full_pose(x_l=600, x_r=660)
        p2_pose[12] = _pt(660, 300)
        p2_pose[13] = _pt(600, 300)

        p3_pose = _full_pose(x_l=900, x_r=960)
        p3_pose[12] = _pt(960, 500)
        p3_pose[13] = _pt(900, 500)

        lot = self._lot(
            [
                {"id": 1, "category_id": 1, "bbox": [850, 450, 100, 100],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "bbox": [600, 150, 100, 100],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                {"id": 3, "category_id": 1, "bbox": [850, 450, 100, 100],
                 "attributes": {"seat": "S4", "age": "adult", "belt": "fastened"}},
            ],
            poses={2: p2_pose, 3: p3_pose},
        )
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_oms_nang_cao(lot)
            self.assertEqual([(f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS],
                             [("ann=3", "seat_theo_hong")])


class OmsIntegrationCabL01Test(unittest.TestCase):
    def test_cab_l01_oms_recall_and_precision(self):
        L = qc.nap_lo(str(ROOT / "luyen" / "CAB-L01"))
        truth = [
            row for row in grade.doc_bang(ROOT / "luyen" / "dap_an_CAB-L01.csv", grade.COT_DAP_AN)
            if row["phan"] == "oms"
        ]
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban(L)
            qc.todo6_bai2_mat_na(L)
            qc.todo7_bai4_pose(L)
            qc.tuychon_oms_nang_cao(L)
            loi, _, bat, tong_loi, dung, nham, nham_bay, nham_khac, _ = grade.cham(qc.FLAGS, truth)

        self.assertEqual(dung[grade.BAT_BUOC], tong_loi[grade.BAT_BUOC])
        self.assertEqual(tong_loi[grade.BAT_BUOC], 7)
        self.assertEqual(nham[grade.BAT_BUOC], 0)
        self.assertEqual(dung[grade.DIEM_CONG], tong_loi[grade.DIEM_CONG])
        self.assertEqual(tong_loi[grade.DIEM_CONG], 3)
        self.assertEqual(nham_khac[("oms", "seat_theo_hong")], 0)
        self.assertNotIn("CAB-L01-027", nham_bay)


if __name__ == "__main__":
    unittest.main()
