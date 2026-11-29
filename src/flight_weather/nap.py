"""Nạp và kiểm tra tính toàn vẹn dữ liệu thô BTS (Chuyến bay) & IEM (Thời tiết)"""
import zipfile
from pathlib import Path
import pandas as pd


def tim_thu_muc_goc() -> Path:
    """Tự động dò ngược lên các thư mục cha để tìm thư mục gốc dự án (chứa thư mục 'data')."""
    duong_dan_hien_tai = Path(__file__).resolve() if "__file__" in globals() else Path.cwd()
    for thu_muc in [duong_dan_hien_tai, *duong_dan_hien_tai.parents]:
        if (thu_muc / "data").is_dir():
            return thu_muc
    return duong_dan_hien_tai.parents[2]


def tai_va_gop_du_lieu_jfk(
    thu_muc_zip: Path = None,
    file_xuat: Path = None,
    luu_file: bool = True
) -> pd.DataFrame:
    """
    Quét toàn bộ tệp .zip trong thư mục dữ liệu thô BTS, kiểm tra tính toàn vẹn,
    lọc các chuyến bay xuất phát từ sân bay JFK (Origin == 'JFK') và gộp thành 1 bảng
    lưu tại 'data/interim/JFK_Origin_All_48_Months.csv'.
    """
    du_an_root = tim_thu_muc_goc()

    if thu_muc_zip is None:
        thu_muc_zip = du_an_root / "data" / "raw" / "bts" / "bts"
    else:
        thu_muc_zip = Path(thu_muc_zip)

    if file_xuat is None:
        file_xuat = du_an_root / "data" / "interim" / "JFK_Origin_All_48_Months.csv"
    else:
        file_xuat = Path(file_xuat)

    print(f"Thư mục gốc dự án : {du_an_root}")
    print(f"Thư mục nguồn ZIP : {thu_muc_zip}")

    # 1. Kiểm tra thư mục nguồn và danh sách tệp ZIP
    if not thu_muc_zip.exists() or not thu_muc_zip.is_dir():
        raise FileNotFoundError(
            f"[LỖI] Không tìm thấy thư mục dữ liệu tại:\n  -> {thu_muc_zip}\n"
            "Vui lòng kiểm tra lại cấu trúc thư mục 'data/raw/bts/bts' trên máy."
        )

    danh_sach_zip = sorted(thu_muc_zip.rglob("*.zip"))
    so_luong_zip = len(danh_sach_zip)
    print(f"Tìm thấy          : {so_luong_zip} tệp ZIP.")

    if so_luong_zip == 0:
        raise FileNotFoundError(f"[LỖI] Thư mục {thu_muc_zip} không có bất kỳ tệp .zip nào!")

    if so_luong_zip != 48:
        print(f"[CẢNH BÁO] Số lượng tệp tìm thấy là {so_luong_zip} (khác mốc chuẩn 48 tệp).")

    # 2. Đọc, kiểm tra từng tệp và lọc dữ liệu JFK
    danh_sach_df = []
    file_loi = []
    so_cot_chuan = None

    for i, duong_dan_zip in enumerate(danh_sach_zip, start=1):
        ten_file = duong_dan_zip.name

        if duong_dan_zip.stat().st_size == 0:
            print(f"[{i}/{so_luong_zip}] BỎ QUA {ten_file}: Tệp rỗng (0 KB).")
            file_loi.append((ten_file, "Tệp rỗng 0 byte"))
            continue

        if not zipfile.is_zipfile(duong_dan_zip):
            print(f"[{i}/{so_luong_zip}] LỖI {ten_file}: Không phải tệp ZIP hợp lệ.")
            file_loi.append((ten_file, "Hỏng định dạng ZIP"))
            continue

        try:
            with zipfile.ZipFile(duong_dan_zip, "r") as z:
                cac_file_csv = [f for f in z.namelist() if f.lower().endswith(".csv")]

                if not cac_file_csv:
                    print(f"[{i}/{so_luong_zip}] BỎ QUA {ten_file}: Không có tệp .csv bên trong.")
                    file_loi.append((ten_file, "Không có tệp CSV"))
                    continue

                if len(cac_file_csv) > 1:
                    print(f"[{i}/{so_luong_zip}] LƯU Ý {ten_file}: Có {len(cac_file_csv)} tệp CSV, đọc '{cac_file_csv[0]}'.")

                with z.open(cac_file_csv[0]) as f:
                    df_tam = pd.read_csv(f, low_memory=False)

                    if df_tam.empty:
                        print(f"[{i}/{so_luong_zip}] BỎ QUA {ten_file}: Tệp CSV không có dữ liệu.")
                        file_loi.append((ten_file, "CSV rỗng"))
                        continue

                    if "Origin" not in df_tam.columns:
                        print(f"[{i}/{so_luong_zip}] LỖI {ten_file}: Thiếu cột 'Origin'.")
                        file_loi.append((ten_file, "Thiếu cột Origin"))
                        continue

                    if so_cot_chuan is None:
                        so_cot_chuan = df_tam.shape[1]
                    elif df_tam.shape[1] != so_cot_chuan:
                        print(f"[{i}/{so_luong_zip}] CẢNH BÁO {ten_file}: Số cột ({df_tam.shape[1]}) khác chuẩn ({so_cot_chuan}).")

                    dieu_kien_jfk = df_tam["Origin"].astype(str).str.strip().str.upper() == "JFK"
                    df_jfk_tam = df_tam[dieu_kien_jfk].copy()

                    if len(df_jfk_tam) == 0:
                        print(f"[{i}/{so_luong_zip}] CẢNH BÁO {ten_file}: Không có chuyến bay nào từ JFK (0 dòng).")
                    else:
                        print(f"[{i}/{so_luong_zip}] OK {ten_file} -> {len(df_jfk_tam):,} dòng JFK (trên tổng {len(df_tam):,} dòng)")

                    danh_sach_df.append(df_jfk_tam)

        except Exception as e:
            print(f"[{i}/{so_luong_zip}] LỖI NGOẠI LỆ {ten_file}: {e}")
            file_loi.append((ten_file, str(e)))

    # 3. Gộp dữ liệu và xuất tệp trung gian ra data/interim/
    if not danh_sach_df:
        raise ValueError("[LỖI] Không đọc được dữ liệu hợp lệ từ bất kỳ tệp nào để gộp!")

    df_jfk_tong = pd.concat(danh_sach_df, ignore_index=True)

    if luu_file:
        file_xuat.parent.mkdir(parents=True, exist_ok=True)
        df_jfk_tong.to_csv(file_xuat, index=False)

    # 4. In báo cáo tổng kết
    print("\n" + "=" * 65)
    print("BÁO CÁO TỔNG KẾT QUÁ TRÌNH GỘP DỮ LIỆU JFK (DATA LOADER)")
    print("=" * 65)
    print(f"- Số tệp đọc thành công : {len(danh_sach_df)} / {so_luong_zip} tệp")
    print(f"- Số tệp lỗi / bỏ qua   : {len(file_loi)} tệp")

    if file_loi:
        print("  Chi tiết các tệp lỗi:")
        for ten, ly_do in file_loi:
            print(f"    + {ten}: {ly_do}")

    print(f"- Kích thước bảng tổng   : {df_jfk_tong.shape[0]:,} dòng x {df_jfk_tong.shape[1]} cột")
    print(f"- Số dòng trùng lặp      : {df_jfk_tong.duplicated().sum():,} dòng")

    if "Year" in df_jfk_tong.columns and "Month" in df_jfk_tong.columns:
        cac_thang = df_jfk_tong[["Year", "Month"]].drop_duplicates().sort_values(["Year", "Month"])
        thang_dau = f"{int(cac_thang.iloc[0]['Month']):02d}/{int(cac_thang.iloc[0]['Year'])}"
        thang_cuoi = f"{int(cac_thang.iloc[-1]['Month']):02d}/{int(cac_thang.iloc[-1]['Year'])}"
        print(f"- Độ phủ thời gian       : {len(cac_thang)} tháng (từ {thang_dau} đến {thang_cuoi})")

    if luu_file:
        if file_xuat.exists() and file_xuat.stat().st_size > 0:
            dung_luong_mb = file_xuat.stat().st_size / (1024 * 1024)
            print(f"- Tệp xuất ra hợp lệ     : {file_xuat} ({dung_luong_mb:.2f} MB)")
        else:
            print("[LỖI] Không tìm thấy tệp xuất ra hoặc tệp xuất ra bị rỗng!")

    return df_jfk_tong


def tai_du_lieu_thoi_tiet(file_thoi_tiet: Path = None) -> pd.DataFrame:
    """
    Tự động dò tìm và nạp tệp quan trắc thời tiết IEM JFK (iem_jfk_2022_2025.csv).
    Quy đổi ký hiệu 'M' (Missing) sang NaN ngay lúc đọc và kiểm tra tính toàn vẹn.
    """
    du_an_root = tim_thu_muc_goc()

    # 1. Xác định đường dẫn tệp thời tiết (tự dò trong data/raw/ và data/ nếu không truyền vào)
    if file_thoi_tiet is None:
        cac_file_tim_thay = sorted((du_an_root / "data" / "raw").rglob("*iem*jfk*.csv"))
        if not cac_file_tim_thay:
            cac_file_tim_thay = sorted((du_an_root / "data").rglob("*iem*jfk*.csv"))

        if not cac_file_tim_thay:
            raise FileNotFoundError(
                f"[LỖI] Không tìm thấy tệp thời tiết '*iem*jfk*.csv' trong:\n  -> {du_an_root / 'data'}\n"
                "Vui lòng đặt tệp 'iem_jfk_2022_2025.csv' vào thư mục 'data/raw/' trên máy."
            )
        file_thoi_tiet = cac_file_tim_thay[0]
    else:
        file_thoi_tiet = Path(file_thoi_tiet)
        if not file_thoi_tiet.exists():
            raise FileNotFoundError(f"[LỖI] Không tìm thấy tệp thời tiết tại:\n  -> {file_thoi_tiet}")

    if file_thoi_tiet.stat().st_size == 0:
        raise ValueError(f"[LỖI] Tệp thời tiết {file_thoi_tiet.name} bị rỗng (0 KB)!")

    # 2. Đọc dữ liệu (chuyển 'M' -> NaN để các cột số tự nhận đúng kiểu float64)
    df_thoi_tiet = pd.read_csv(file_thoi_tiet, na_values=["M"], low_memory=False)

    if df_thoi_tiet.empty:
        raise ValueError(f"[LỖI] Tệp {file_thoi_tiet.name} không chứa dữ liệu!")

    cot_bat_buoc = {"station", "valid", "tmpf", "sknt", "vsby", "p01i", "metar"}
    cot_thieu = cot_bat_buoc - set(df_thoi_tiet.columns)
    if cot_thieu:
        raise ValueError(f"[LỖI] Tệp thời tiết thiếu các cột quan trọng: {sorted(cot_thieu)}")

    # 3. In báo cáo tổng kết đồng bộ với loader chuyến bay
    print("\n" + "=" * 65)
    print("BÁO CÁO TỔNG KẾT TẢI DỮ LIỆU THỜI TIẾT JFK (DATA LOADER)")
    print("=" * 65)
    print(f"- Tệp nguồn thời tiết    : {file_thoi_tiet.relative_to(du_an_root)}")
    print(f"- Kích thước bảng        : {df_thoi_tiet.shape[0]:,} dòng x {df_thoi_tiet.shape[1]} cột")
    print(f"- Số dòng trùng lặp      : {df_thoi_tiet.duplicated().sum():,} dòng")
    print(f"- Khoảng thời gian (UTC) : từ {df_thoi_tiet['valid'].iloc[0]} đến {df_thoi_tiet['valid'].iloc[-1]}")

    return df_thoi_tiet


if __name__ == "__main__":
    tai_va_gop_du_lieu_jfk()
    tai_du_lieu_thoi_tiet()