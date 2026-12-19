"""Kiểm tra chất lượng hai bảng dữ liệu thô sau khi nạp."""
import logging
from collections import Counter
import pandas as pd
from .lop_co_so import DuLieuHongError, NguonDuLieu, ThieuCotError


class KiemTraDuLieuTho:
    """Nạp hai nguồn và lập báo cáo chất lượng trong bộ nhớ."""

    def __init__(self, bts: NguonDuLieu, iem: NguonDuLieu) -> None:
        """Nhận hai đối tượng nguồn qua tham số bts và iem."""
        self.bts = bts
        self.iem = iem

    def kiem_tra(
        self, quy_tac: dict, nhat_ky: logging.Logger
    ) -> dict[str, dict]:
        """Nạp hai bảng và kiểm tra theo cấu hình.

        Tham so:
            quy_tac: cấu hình kiểm tra cho từng nguồn BTS và IEM.
            nhat_ky: logger do điểm vào chương trình cung cấp.

        Tra ve:
            Báo cáo từng nguồn, gồm số dòng, số cột và các chỉ số chất lượng.

        Ngoai le:
            DuLieuHongError: dữ liệu không đọc được, rỗng hoặc thiếu toàn bộ
                giá trị sử dụng được ở một cột thiết yếu.
            ThieuCotError: bảng thiếu cột đã khai báo trong cấu hình.
        """
        bao_cao = {}
        for ten, nguon in [("bts", self.bts), ("iem", self.iem)]:
            cau_hinh = quy_tac[ten]
            nhat_ky.info("Bắt đầu đọc %s từ %s", ten.upper(), nguon.duong_dan)
            ket_qua = self._kiem_tra_nguon(nguon, cau_hinh, nhat_ky)
            bao_cao[ten] = ket_qua
            nhat_ky.info("%s | tổng số dòng=%d | %s", ten.upper(), ket_qua["so_dong"], ket_qua)

        bts = bao_cao["bts"]
        iem = bao_cao["iem"]
        dau = max(bts["ngay_dau"], iem["ngay_dau"])
        cuoi = min(bts["ngay_cuoi"], iem["ngay_cuoi"])
        if dau > cuoi:
            nhat_ky.warning("BTS và IEM không có khoảng ngày bao phủ giao nhau.")
        else:
            nhat_ky.info("Khoảng ngày bao phủ giao nhau (theo ngày thô): %s đến %s", dau, cuoi)

        return bao_cao

    def _kiem_tra_nguon(self, nguon, cau_hinh, nhat_ky) -> dict:
        """Cộng báo cáo theo tệp. Các tháng BTS riêng biệt có FlightDate khác nhau."""
        tong = Counter()
        thieu = Counter()
        ngay_dau, ngay_cuoi = [], []
        for stt, bang in enumerate(nguon.nap_tung_phan(), 1):
            phan = self._kiem_tra_bang(bang, nguon, cau_hinh)
            del bang
            nhat_ky.info("%s | phần %d | %d dòng", nguon.duong_dan, stt, phan["so_dong"])
            for khoa in ("so_dong", "dong_trung_hoan_toan", "thoi_gian_sai"):
                tong[khoa] += phan[khoa]
            # Cột vắng ở một tháng được tính là thiếu cho mọi dòng tháng đó.
            for cot in thieu.keys() - phan["thieu_theo_cot"].keys():
                thieu[cot] += phan["so_dong"]
            for cot, dem in phan["thieu_theo_cot"].items():
                if cot not in thieu:
                    thieu[cot] = tong["so_dong"] - phan["so_dong"]
                thieu[cot] += dem
            ngay_dau.append(phan["ngay_dau"])
            ngay_cuoi.append(phan["ngay_cuoi"])
        if not ngay_dau:
            raise DuLieuHongError(f"{nguon.duong_dan}: không có dữ liệu.")
        return dict(tong, so_cot=len(thieu), thieu_theo_cot=dict(thieu),
                    ngay_dau=min(ngay_dau), ngay_cuoi=max(ngay_cuoi))

    def _kiem_tra_bang(
        self, bang: pd.DataFrame, nguon: NguonDuLieu, cau_hinh: dict
    ) -> dict:
        cot_thoi_gian = cau_hinh["cot_thoi_gian"]
        cot_bat_buoc = cau_hinh["cot_bat_buoc"]
        cot_thiet_yeu = cau_hinh["cot_thiet_yeu"]
        try:
            nguon.kiem_tra_cot(bang, [*cot_bat_buoc, *cot_thiet_yeu, cot_thoi_gian])
        except ThieuCotError as loi:
            raise ThieuCotError(f"{nguon.duong_dan}: {loi}") from loi

        ky_hieu_thieu = cau_hinh["ky_hieu_thieu"]
        thieu_theo_cot = {}
        for cot in bang.columns:
            gia_tri = bang[cot]
            thieu = gia_tri.isna() | gia_tri.isin(ky_hieu_thieu)
            thieu_theo_cot[cot] = int(thieu.sum())

        for cot in cot_thiet_yeu:
            if thieu_theo_cot[cot] == len(bang):
                raise DuLieuHongError(f"{nguon.duong_dan}: cột {cot} toàn giá trị thiếu.")

        gia_tri_ngay = bang[cot_thoi_gian]
        ngay = pd.to_datetime(
            gia_tri_ngay.astype("string"), format=cau_hinh["dinh_dang_thoi_gian"], errors="coerce"
        )
        if ngay.isna().all():
            raise DuLieuHongError(
                f"{nguon.duong_dan}: cột {cot_thoi_gian} không có ngày giờ hợp lệ."
            )

        thoi_gian_sai = ngay.isna() & gia_tri_ngay.notna()
        thoi_gian_sai = thoi_gian_sai & ~gia_tri_ngay.isin(ky_hieu_thieu)

        return {
            "so_dong": len(bang),
            "so_cot": len(bang.columns),
            "thieu_theo_cot": thieu_theo_cot,
            "dong_trung_hoan_toan": int(bang.duplicated().sum()),
            "thoi_gian_sai": int(thoi_gian_sai.sum()),
            "ngay_dau": ngay.min().date().isoformat(),
            "ngay_cuoi": ngay.max().date().isoformat(),
        }
