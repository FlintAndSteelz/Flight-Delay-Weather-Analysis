"""Đọc và kiểm tra cấu hình YAML của đồ án."""

from math import isfinite
from pathlib import Path, PureWindowsPath
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml

from .lop_co_so import DuLieuError


THU_MUC_GOC = Path(__file__).resolve().parents[2]


class CauHinhError(DuLieuError):
    """Báo lỗi khi không đọc được YAML hoặc giá trị cấu hình không hợp lệ."""


def _lay(cau_hinh: dict, khoa: str, kieu: type) -> object:
    """Lấy một giá trị theo khóa dạng 'nhom.ten' và kiểm tra kiểu."""
    gia_tri = cau_hinh
    for phan in khoa.split("."):
        if not isinstance(gia_tri, dict) or phan not in gia_tri:
            raise CauHinhError(f"Thiếu khóa {khoa}")
        gia_tri = gia_tri[phan]
    if type(gia_tri) is not kieu or (kieu is str and not gia_tri.strip()):
        raise CauHinhError(f"Giá trị của {khoa} phải có kiểu {kieu.__name__} hợp lệ")
    return gia_tri


def _so_hop_le(gia_tri: object) -> bool:
    return type(gia_tri) is int or (type(gia_tri) is float and isfinite(gia_tri))


def _kiem_tra_lam_sach(cau_hinh: dict) -> None:
    for khoa in ("cleaning.chuan_hoa_ma_san_bay", "cleaning.bts.chuan_hoa_ma_huy"):
        for ma, ten in _lay(cau_hinh, khoa, dict).items():
            if not all(isinstance(v, str) and v.strip() for v in (ma, ten)):
                raise CauHinhError(f"{khoa} phải ánh xạ chuỗi sang chuỗi không rỗng")

    for nguon in ("bts", "iem"):
        _lay(cau_hinh, f"cleaning.{nguon}.loai_ban_ghi_trung", bool)

    for khoa in ("cleaning.gia_tri_mua_vet", "cleaning.iem.toc_do_gio_toi_thieu"):
        nhom, ten = khoa.rsplit(".", 1)
        gia_tri = _lay(cau_hinh, nhom, dict).get(ten)
        if not _so_hop_le(gia_tri) or gia_tri < 0:
            raise CauHinhError(f"{khoa} phải là số hữu hạn không âm")

    do_am = _lay(cau_hinh, "cleaning.iem.gioi_han_do_am", list)
    if len(do_am) != 2 or not all(map(_so_hop_le, do_am)) or not 0 <= do_am[0] <= do_am[1] <= 100:
        raise CauHinhError("cleaning.iem.gioi_han_do_am cần hai mức tăng dần trong khoảng 0–100")

    nhom = _lay(cau_hinh, "cleaning.iem.nhom_thoi_tiet", list)
    if not nhom or any(not isinstance(v, str) or not v.strip() for v in nhom):
        raise CauHinhError("cleaning.iem.nhom_thoi_tiet cần các tên nhóm không rỗng")
    if len(set(nhom)) != len(nhom):
        raise CauHinhError("cleaning.iem.nhom_thoi_tiet không được trùng tên")


def _kiem_tra_ghep(cau_hinh: dict) -> None:
    """Đối chiếu với các khóa và cách ghép hiện có trong HopNhatDuLieu."""
    quy_tac = {
        "timezone": "UTC",
        "how": "left",
        "direction": "backward",
        "flight_time": "thoi_diem_khoi_hanh_du_kien",
        "weather_time": "valid",
        "flight_station": "Origin",
        "weather_station": "station",
    }
    for ten, gia_tri in quy_tac.items():
        khoa = f"merge.{ten}"
        if _lay(cau_hinh, khoa, str) != gia_tri:
            raise CauHinhError(f"{khoa} phải là {gia_tri!r} để khớp với HopNhatDuLieu")
    if _lay(cau_hinh, "merge.max_lech_phut", int) < 0:
        raise CauHinhError("merge.max_lech_phut phải là số nguyên không âm")
    tep = _lay(cau_hinh, "merge.output_file", str)
    if PureWindowsPath(tep).name != tep or PureWindowsPath(tep).suffix.lower() != ".csv":
        raise CauHinhError("merge.output_file phải là tên tệp CSV không kèm thư mục")


def _kiem_tra(cau_hinh: dict) -> None:
    """Kiểm tra các nhóm cấu hình trước khi chạy pipeline."""
    san_bay = _lay(cau_hinh, "project.airport", str)
    tram = _lay(cau_hinh, "data.weather.station", str)

    anh_xa = _lay(
        cau_hinh,
        "cleaning.chuan_hoa_ma_san_bay",
        dict
    )

    tram = anh_xa.get(tram, tram)
    san_bay = anh_xa.get(san_bay, san_bay)

    if san_bay != tram:
        raise CauHinhError(
            "Sân bay và trạm thời tiết không tương thích"
        )
    for khoa in ("data.bts.raw_dir", "data.weather.raw_file", "data.interim_dir",
                 "data.processed_dir", "results.figures_dir", "results.tables_dir",
                 "results.summary_file", "results.log_file"):
        gia_tri = _lay(cau_hinh, khoa, str)
        duong_dan = PureWindowsPath(gia_tri)
        if duong_dan.anchor or ".." in duong_dan.parts:
            raise CauHinhError(f"{khoa} phải là đường dẫn tương đối bên trong kho mã")
        if khoa.startswith("results.") or khoa in ("data.interim_dir", "data.processed_dir"):
            thu_muc_raw = (THU_MUC_GOC / "data/raw").resolve()
            if (THU_MUC_GOC / gia_tri).resolve().is_relative_to(thu_muc_raw):
                raise CauHinhError(f"{khoa} không được ghi vào data/raw")

    for nguon in ("bts", "iem"):
        tien_to = f"inspect.{nguon}"
        for ten in ("cot_bat_buoc", "cot_thiet_yeu", "ky_hieu_thieu"):
            khoa = f"{tien_to}.{ten}"
            danh_sach = _lay(cau_hinh, khoa, list)
            if any(not isinstance(muc, str) for muc in danh_sach):
                raise CauHinhError(f"{khoa} chỉ được chứa chuỗi")
            if ten != "ky_hieu_thieu" and (
                not danh_sach or any(not cot.strip() for cot in danh_sach)
                or len(danh_sach) != len(set(danh_sach))
            ):
                raise CauHinhError(f"{khoa} phải có tên cột và không được trùng")
        cot_gio = _lay(cau_hinh, f"{tien_to}.cot_thoi_gian", str)
        _lay(cau_hinh, f"{tien_to}.dinh_dang_thoi_gian", str)
        quy_tac = cau_hinh["inspect"][nguon]
        if not set(quy_tac["cot_thiet_yeu"]) <= set(quy_tac["cot_bat_buoc"]):
            raise CauHinhError(f"{tien_to}.cot_thiet_yeu phải nằm trong cot_bat_buoc")
        if cot_gio not in quy_tac["cot_thiet_yeu"]:
            raise CauHinhError(f"{tien_to}.cot_thoi_gian phải nằm trong cot_thiet_yeu")

    nam_dau = _lay(cau_hinh, "project.start_year", int)
    nam_cuoi = _lay(cau_hinh, "project.end_year", int)
    if not 1 <= nam_dau <= nam_cuoi <= 9999:
        raise CauHinhError("project.start_year và project.end_year không hợp lệ")
    for khoa in ("project.name", "project.airport", "data.weather.station",
                 "cleaning.ky_hieu_mua_vet"):
        _lay(cau_hinh, khoa, str)
    if _lay(cau_hinh, "project.flight_direction", str) not in ("departures", "arrivals"):
        raise CauHinhError("project.flight_direction phải là departures hoặc arrivals")
    for khoa in ("project.timezone", "data.weather.timezone"):
        mui_gio = _lay(cau_hinh, khoa, str)
        try:
            ZoneInfo(mui_gio)
        except (ValueError, ZoneInfoNotFoundError) as loi:
            raise CauHinhError(f"Không tìm thấy {khoa} {mui_gio!r}") from loi

    _kiem_tra_lam_sach(cau_hinh)
    _kiem_tra_ghep(cau_hinh)
    if not 0 <= _lay(cau_hinh, "seed", int) < 2**32:
        raise CauHinhError("seed phải là số nguyên từ 0 đến 2**32 - 1")
    if _lay(cau_hinh, "analysis.nguong_tre_phut", int) <= 0:
        raise CauHinhError("analysis.nguong_tre_phut phải lớn hơn 0")
    if _lay(cau_hinh, "results.dpi", int) < 150:
        raise CauHinhError("results.dpi phải từ 150 trở lên")


def doc_cau_hinh(duong_dan: str | Path = "cau_hinh.yaml") -> dict:
    """Đọc và kiểm tra cấu hình trước khi chạy một giai đoạn.

    Tham so:
        duong_dan: tệp YAML. Đường dẫn tương đối tính từ thư mục gốc kho.

    Tra ve:
        Từ điển cấu hình, giữ nguyên các giá trị đường dẫn trong YAML.

    Ngoai le:
        CauHinhError: khi không đọc được tệp hoặc cấu hình không hợp lệ.
    """
    tep_yaml = THU_MUC_GOC / duong_dan
    try:
        with tep_yaml.open(encoding="utf-8") as tep:
            cau_hinh = yaml.safe_load(tep)
        if not isinstance(cau_hinh, dict):
            raise CauHinhError("Nội dung gốc của YAML phải là một bảng khóa và giá trị")
        _kiem_tra(cau_hinh)
    except (OSError, UnicodeError, yaml.YAMLError, CauHinhError) as loi:
        raise CauHinhError(f"{tep_yaml}: {loi}") from loi
    return cau_hinh
