from pathlib import Path
import yaml
import math
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError #thư viện dùng cho việc check múi giờ
from .lop_co_so import CauHinhError #import exception cấu hình từ module cùng package


#khai báo lớp quản lí cau_hinh của project
class CauHinh:

    """Quản lí việc đọc và kiểm tra cấu hình của dự án """

    def __init__(self, config_path: str | Path = "cau_hinh.yaml") -> None:
        self._config_path = self._resolve_path(config_path)
        #khởi tạo đối tượng, nếu không truyền gì thì mặc định là file cau_hinh.yaml
        #resolve() -> phần giải thành absolute path
        self._data = self._load_yaml()
        self._validate()

    def _resolve_path(self, config_path: str | Path) -> Path:
        path = Path(config_path)

        #check whether path is absolute ?
        if path.is_absolute():
            return path

        #không thì tạo thư mục gốc rồi dùng / trỏ đến cau_hinh.yaml
        project_root = Path(__file__).resolve().parents[2]
        return project_root / path

    def _load_yaml(self) -> dict:
        "Đọc file yaml và trả về  dữ liệu của cau_hinh"

        try:
            #mở file được xác định ở init
            with self._config_path.open('r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

        #không tìm thấy file
        except FileNotFoundError as e:
            raise CauHinhError(
                f"Không tìm thấy file cấu hình: {self._config_path}"
            ) from e

        #có file nhưng bị lỗi
        except yaml.YAMLError as e:
            raise CauHinhError(
                f"File Yaml {self._config_path} có tồn tại nhưng đã bị lỗi"
            ) from e

        except (OSError, UnicodeDecodeError) as e:
            raise CauHinhError(
                f"Không thể đọc file cấu hình: {self._config_path}"
            ) from e

        #kiểm tra dữ liệu yaml
        return self._require_dict(
            data,
            f"File cấu hình {self._config_path}"
        )

    @staticmethod
    def _require_nonempty_str(value: object, field: str) -> None:
        """Kiểm tra giá trị cấu hình có phải là chuỗi rỗng hay không"""

        if not isinstance(value, str) or not value.strip():
            raise CauHinhError(
                f"{field} phải là chuỗi không rỗng."
            )

    @staticmethod
    def _require_dict(value: object, field: str) -> dict:
        """Kiểm tra và trả về dictionary cấu hình"""

        if not isinstance(value, dict):
            raise CauHinhError(
                f"{field} phải là dictionary."
            )

        return value

    @staticmethod
    def _require_int(value: object, field: str) -> int:
        """kiểm tra và trả về giá trị số nguyên"""

        if type(value) is not int:
            raise CauHinhError(
                f"{field} phải là số nguyên."
            )

        return value

    def _validate(self) -> None:
        """kiểm tra tính hợp lệ của cấu hình dự án"""

        self._validate_project()
        self._validate_data()
        self._validate_analysis()
        self._validate_results()

    def _validate_project(self) -> None:
        """Kiểm tra cấu hình chung của dự án."""

        project = self._require_dict(
            self._data.get("project"),
            "project"
        )

        self._require_nonempty_str(
            project.get("airport"),
            "project.airport"
        )

        #check tính legit của start year và end year
        start_year = self._require_int(
            project.get("start_year"),
            "project.start_year"
        )

        end_year = self._require_int(
            project.get("end_year"),
            "project.end_year"
        )

        if end_year < start_year:
            raise CauHinhError(
                "end_year không được nhỏ hơn start_year."
            )

        #check hướng của chuyến bay
        flight_direction = project.get("flight_direction")
        allow_directions = {"departures"}

        if not isinstance(flight_direction, str) or flight_direction not in allow_directions:
            raise CauHinhError(
                "Ta phải xét là các chuyến bay khởi hành không phải chuyến bay đáp xuống"
            )

        #check Múi giờ của dự án:
        timezone = project.get("timezone")

        self._require_nonempty_str(
            timezone,
            "project.timezone"
        )

        try:
            ZoneInfo(timezone)

        except (ZoneInfoNotFoundError, ValueError) as e:
            raise CauHinhError(
                f"{timezone} không hợp lệ."
            ) from e

        #kiểm tra seed (seed dùng để đảm bảo việc ta có thể dùng lại cố định một data)
        seed = self._require_int(
            project.get("seed"),
            "project.seed"
        )

        if not (0 <= seed <= 2**32 - 1):
            raise CauHinhError(
                "project.seed phải nằm trong khoảng từ 0 đến 2**32 - 1."
            )

    def _validate_data(self) -> None:
        """Kiểm tra cấu hình nguồn và đường dẫn dữ liệu."""

        #check cấu hình của dữ liệu:
        data = self._require_dict(
            self._data.get("data"),
            "data"
        )

        """ta cần giải thích 1 tí ở phần data sau khi lấy từ project:
        self._data  -> dict | data -> dict | bts -> dict | raw_dir -> str"""

        bts = self._require_dict(
            data.get("bts"),
            "data.bts"
        )

        self._require_nonempty_str(
            bts.get("raw_dir"),
            "data.bts.raw_dir"
        )

        #check cấu hình phần weatherr:
        weather = self._require_dict(
            data.get("weather"),
            "data.weather"
        )

        self._require_nonempty_str(
            weather.get("raw_dir"),
            "data.weather.raw_dir"
        )

        self._require_nonempty_str(
            weather.get("station"),
            "data.weather.station"
        )

        required_dirs = ("interim_dir", "processed_dir")

        for key in required_dirs:
            self._require_nonempty_str(
                data.get(key),
                f"data.{key}"
            )

    def _validate_analysis(self) -> None:
        """Kiểm tra cấu hình phục vụ quá trình phân tích."""

        #check cấu hình của dữ liệu
        analysis = self._require_dict(
            self._data.get("analysis"),
            "analysis"
        )

        #check Ngưỡng xác định chuyến bay bị trễ
        threshold = analysis.get("delay_threshold_minutes")

        if type(threshold) not in (int, float):
            raise CauHinhError(
                "analysis.delay_threshold_minutes phải là số."
            )

        if not math.isfinite(threshold) or threshold < 0:
            raise CauHinhError(
                "analysis.delay_threshold_minutes phải hữu hạn và không âm."
            )

    def _validate_results(self) -> None:
        """Kiểm tra cấu hình lưu trữ kết quả phân tích."""

        # Kiểm tra cấu hình lưu trữ kết quả
        results = self._require_dict(
            self._data.get("results"),
            "results"
        )

        required_results = ("figures_dir", "tables_dir")

        for key in required_results:
            self._require_nonempty_str(
                results.get(key),
                f"results.{key}"
            )

    def get(self, key: str) -> object:
        """truy xuất giá trị cấu hình theo đường dẫn phân cách bằng dấu ."""
        self._require_nonempty_str(key, "key")
        current = self._data
        for part in key.split('.'):
            if not isinstance(current, dict) or part not in current:
                raise CauHinhError(
                    f'không tìm thấy trường cấu hình {key}'
                )

            current = current[part]
        return current

    @property
    def airport(self) -> str:
        """Trả về mã sân bay được nghiên cứu."""
        return self.get("project.airport")

    @property
    def start_year(self) -> int:
        """Trả về năm bắt đầu nghiên cứu."""
        return self.get("project.start_year")

    @property
    def end_year(self) -> int:
        """Trả về năm kết thúc nghiên cứu."""
        return self.get("project.end_year")

    @property
    def flight_direction(self) -> str:
        """Trả về hướng chuyến bay được nghiên cứu."""
        return self.get("project.flight_direction")

    @property
    def timezone(self) -> str:
        """Trả về múi giờ của dự án."""
        return self.get("project.timezone")

    @property
    def seed(self) -> int:
        """Trả về giá trị random seed."""
        return self.get("project.seed")

    @property
    def station(self) -> str:
        """Trả về mã trạm quan sát thời tiết."""
        return self.get("data.weather.station")

    @property
    def delay_threshold_minutes(self) -> int | float:
        """Trả về ngưỡng xác định chuyến bay bị trễ."""
        return self.get("analysis.delay_threshold_minutes")

    def get_path(self, key: str) -> Path:
        """Truy xuất và chuyển đổi đường dẫn cấu hình thành đối tượng Pathh"""
        value = self.get(key)#lấy giá trị từ yaml
        self._require_nonempty_str(value, key) #make sure chuỗi ko empty
        return self._resolve_path(value) #chuyển path từ str thành path 

    def __str__(self) -> str:
        """Information của dự án."""

        return (
            f"CauHinh: {self.airport} | "
            f"{self.start_year}-{self.end_year} | "
            f"{self.flight_direction} | "
            f"Delay threshold: {self.delay_threshold_minutes} phút"
        )
    def __repr__(self) -> str:
        """Biểu diễn đối tượng cấu hình phục vụ debugging."""

        return f"CauHinh(config_path={str(self._config_path)!r})"


