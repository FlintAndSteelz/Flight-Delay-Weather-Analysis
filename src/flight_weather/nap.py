#file này dùng để đọc dữ liệu từ bts và weather để trả về pandas.Dframe 

#bts: đọc csv từ file zip, không giải nén ra rồi mới đọc
#iem: csv thời tiết, đọc csv như thường bằng pandas


from pathlib import Path
import zipfile

import pandas as pd

from .lop_co_so import (
    NguonDuLieu,
    TepDuLieuError,
    ThieuCotError
)


class NguonBTS(NguonDuLieu):#dùng inheritance 
    """Đọc dữ liệu chuyến bay từ các file ZIP của BTS."""
    def __init__(self, duong_dan: str | Path) -> None:
        self._duong_dan = Path(duong_dan)

    def _doc_mot_file(self, zip_path: Path) -> pd.DataFrame:
        """Đọc một file ZIP BTS và trả về DataFrame."""

        if not zip_path.is_file():
            raise TepDuLieuError(
                f"Không tìm thấy file BTS: {zip_path}"
            )

        try:
            with zipfile.ZipFile(zip_path, "r") as archive:
                csv_files = [
                    name for name in archive.namelist()
                    if name.lower().endswith(".csv")
                ]

                if len(csv_files) != 1:
                    raise TepDuLieuError(
                        f"File ZIP phải chứa đúng một file CSV: {zip_path}"
                    )

                with archive.open(csv_files[0]) as file:
                    df = pd.read_csv(file, low_memory=False)

            return df

        except zipfile.BadZipFile as e:
            raise TepDuLieuError(
                f"File ZIP không hợp lệ: {zip_path}"
            ) from e

        except (OSError, pd.errors.ParserError, UnicodeDecodeError) as e:
            raise TepDuLieuError(
                f"Không thể đọc dữ liệu BTS: {zip_path}"
            ) from e


    def doc_du_lieu(self) -> pd.DataFrame:
        """Đọc all dữ liệu chuyến bay và trả về DataFrame duy nhất"""
        if not self._duong_dan.is_dir():
            raise TepDuLieuError(
                f'ko thấy thư mục bts: {self._duong_dan}'
            )
        zip_files = sorted(self._duong_dan.glob('*.zip'))#tìm đuôi có zip rồi sort theo tên file 

        if not zip_files:
            raise TepDuLieuError(
                f"Ko co zip file trong {self._duong_dan}"
            )

        list_df = []
        for zf in zip_files:
            df = self._doc_mot_file(zf)
            list_df.append(df)
        return pd.concat(list_df, ignore_index=True) #pd.concat (concatanate) để gom lại



class NguonThoiTiet(NguonDuLieu):
    """Đọc dữ liệu thời tiết từ file csv của iem"""

    def __init__(self, duong_dan: str | Path) -> None:
        self._duong_dan = Path(duong_dan)

    def doc_du_lieu(self) -> pd.DataFrame:
        """Đọc dữ liệu weather trả về df"""

        if not self._duong_dan.is_file():
            raise TepDuLieuError(
                f"Khong tim thay file thoi tiet: {self._duong_dan}"
            )
        try:
            df = pd.read_csv(
                self._duong_dan,
                low_memory= False
            )
            return df
        except (
            OSError,
            pd.errors.ParserError,
            UnicodeDecodeError
        ) as e:
            raise TepDuLieuError(
                f"Không thể đọc dữ liệu thời tiết: {self._duong_dan}"
            ) from e



def nap_du_lieu(bts_dir: str | Path, weather_file: str | Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Nạp dữ liệu bts và iem, trả về 2 dataframe"""
    #khởi tạo nguồn bts:
    nguon_bts = NguonBTS(bts_dir)

    #tạo nguồn weather
    nguon_weather = NguonThoiTiet(weather_file)

    #Đọc:
    df_bts = nguon_bts.doc_du_lieu()
    df_weather = nguon_weather.doc_du_lieu()
    return df_bts, df_weather