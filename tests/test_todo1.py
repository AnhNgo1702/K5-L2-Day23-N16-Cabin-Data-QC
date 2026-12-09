"""5 ca SAI cố ý (phải ra cờ) và 5 ca ĐÚNG (không được ra cờ) cho quy tắc phiếu đồng ý (TODO-1)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc

PHIEU_OK = dict(consent_id="C001", person_id="P001", muc_dich="1", du_lieu="1", thoi_han="1", rut_lai="1",
                lien_he="1", don_vi="1", nguoi_tick="nguoi_tham_gia", trang_thai="hieu_luc")


def chay(manifest_row, phieu):
    qc.FLAGS.clear()
    dong = dict(file="a.mp4", person_id="P001", source="real", consent_id="C001", ghi_chu="")
    dong.update(manifest_row)
    L = {"manifest": [dong], "phieu": phieu}
    qc.todo1_hoso_phieu(L)
    return [f["quy_tac"] for f in qc.FLAGS]


class Todo1Test(unittest.TestCase):
    def test_5_ca_sai(self):
        self.assertEqual(chay({"consent_id": ""}, {}), ["thieu_phieu"])
        self.assertEqual(chay({"consent_id": "C999"}, {"C001": PHIEU_OK}), ["phieu_khong_ton_tai"])
        self.assertEqual(chay({"person_id": "P002"}, {"C001": PHIEU_OK}), ["phieu_sai_nguoi"])
        self.assertEqual(chay({}, {"C001": dict(PHIEU_OK, trang_thai="da_rut")}), ["phieu_khong_hop_le"])
        self.assertEqual(chay({}, {"C001": dict(PHIEU_OK, lien_he="0")}), ["phieu_khong_hop_le"])

    def test_5_ca_dung(self):
        self.assertEqual(chay({}, {"C001": PHIEU_OK}), [])
        self.assertEqual(chay({"source": "synth", "consent_id": ""}, {}), [])          # synthetic không cần phiếu
        self.assertEqual(chay({"source": "synth", "consent_id": "C999"}, {}), [])
        self.assertEqual(chay({}, {"C001": dict(PHIEU_OK, phien_ban="v3")}), [])
        self.assertEqual(chay({"ghi_chu": "ghi chú bất kỳ"}, {"C001": PHIEU_OK}), [])


if __name__ == "__main__":
    unittest.main()
