
from pathlib import Path
from collections.abc import Mapping

#Mapping là interface dành cho các cấu trúc dữ liệu hoạt động theo kiểu key-value
#nó giúp kiểm tra yaml có thực sự trả về một cấu trúc mapping hay không 

import yaml


class CauHinh:
    """Load, validate and provide project configuration."""

    def __init__(self, config_path=None):
        # 1. Determine project root
        self.project_root = Path(__file__).resolve().parents[2]

        # 2. Determine YAML file location
        if config_path is None:
            config_path = self.project_root / "cau_hinh.yaml"
        else:
            config_path = Path(config_path).expanduser()

            if not config_path.is_absolute():
                config_path = self.project_root / config_path

        self.config_path = config_path.resolve()

        # 3. Load configuration
        self._config = self._load_yaml()

        # 4. Validate configuration
        self._validate()

    def _load_yaml(self):
        """Read configuration from YAML file."""

        if not self.config_path.is_file():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}"
            )

        try:
            with self.config_path.open(
                "r", encoding="utf-8"
            ) as file:
                config = yaml.safe_load(file) # hàm chuyển nội dung yaml thành các kiểu dữ liệu trong python
                # _ ở đầu tên thuộc tính là quy ước thể hiện đây là thuộc tính nội bộ 

        except yaml.YAMLError as error:
            raise ValueError(
                f"Invalid YAML configuration: {error}"
            ) from error

        if not isinstance(config, Mapping):
            raise ValueError(
                "Configuration must contain a YAML mapping."
            )

        return config

    def _validate(self):
        """Validate required configuration sections and values."""

        required_sections = ["project", "data", "results"]

        for section in required_sections:
            if section not in self._config:
                raise ValueError(
                    f"Missing configuration section: {section}"
                )

            if not isinstance(self._config[section], Mapping):
                raise ValueError(
                    f"Configuration section '{section}' must be a mapping."
                )

        required_keys = {
            "project": [
                "name",
                "airport",
                "start_year",
                "end_year",
                "flight_direction",
                "timezone",
            ],
            "data": [
                "bts",
                "weather",
                "interim_dir",
                "processed_dir",
            ],
            "results": ["figures_dir"],
        }

        for section, keys in required_keys.items():
            for key in keys:
                if key not in self._config[section]:
                    raise ValueError(
                        f"Missing configuration key: {section}.{key}"
                    )

        # Validate nested data configuration
        for section in ["bts", "weather"]:
            if not isinstance(self._config["data"][section], Mapping):
                raise ValueError(
                    f"data.{section} must be a mapping."
                )

        if "raw_dir" not in self._config["data"]["bts"]:
            raise ValueError("Missing configuration key: data.bts.raw_dir")

        if "raw_dir" not in self._config["data"]["weather"]:
            raise ValueError(
                "Missing configuration key: data.weather.raw_dir"
            )

        if "station" not in self._config["data"]["weather"]:
            raise ValueError(
                "Missing configuration key: data.weather.station"
            )

        # Validate project values
        project = self._config["project"]

        for key in ["name", "airport", "flight_direction", "timezone"]:
            if not isinstance(project[key], str) or not project[key].strip():
                raise ValueError(
                    f"project.{key} must be a non-empty string."
                )

        for key in ["start_year", "end_year"]:
            if type(project[key]) is not int:
                raise ValueError(
                    f"project.{key} must be an integer."
                )

        if project["start_year"] > project["end_year"]:
            raise ValueError(
                "start_year must not exceed end_year."
            )

        # Validate path configuration values
        path_values = [
            self._config["data"]["bts"]["raw_dir"],
            self._config["data"]["weather"]["raw_dir"],
            self._config["data"]["interim_dir"],
            self._config["data"]["processed_dir"],
            self._config["results"]["figures_dir"],
        ]

        for value in path_values:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    "All configured directory paths must be non-empty strings."
                )

    def get(self, *keys):
        """Retrieve a nested configuration value."""

        value = self._config

        for key in keys:
            if not isinstance(value, Mapping) or key not in value:
                raise KeyError(
                    f"Configuration key not found: {'.'.join(keys)}"
                )

            value = value[key]

        return value

    def _resolve_path(self, config_path):
        """Convert a configured path into an absolute Path."""

        path = Path(config_path).expanduser()

        if not path.is_absolute():
            path = self.project_root / path

        return path.resolve()

    # Project properties

    @property
    def project_name(self):
        return self.get("project", "name")

    @property
    def airport(self):
        return self.get("project", "airport")

    @property
    def start_year(self):
        return self.get("project", "start_year")

    @property
    def end_year(self):
        return self.get("project", "end_year")

    @property
    def flight_direction(self):
        return self.get("project", "flight_direction")

    @property
    def timezone(self):
        return self.get("project", "timezone")

    # Data directory properties

    @property
    def bts_raw_dir(self):
        return self._resolve_path(
            self.get("data", "bts", "raw_dir")
        )

    @property
    def weather_raw_dir(self):
        return self._resolve_path(
            self.get("data", "weather", "raw_dir")
        )

    @property
    def weather_station(self):
        return self.get("data", "weather", "station")

    @property
    def interim_dir(self):
        return self._resolve_path(
            self.get("data", "interim_dir")
        )

    @property
    def processed_dir(self):
        return self._resolve_path(
            self.get("data", "processed_dir")
        )

    @property
    def figures_dir(self):
        return self._resolve_path(
            self.get("results", "figures_dir")
        )
