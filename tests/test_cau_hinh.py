from pathlib import Path

import pytest
import yaml

# Ho tro ca hai cach import thuong gap voi cau truc src/flight_weather.
try:
    from flight_weather.cau_hinh import CauHinh
    from flight_weather.lop_co_so import CauHinhError
except ModuleNotFoundError:
    from src.flight_weather.cau_hinh import CauHinh
    from src.flight_weather.lop_co_so import CauHinhError


def valid_config_data() -> dict:
    """Tao mot bo du lieu YAML hop le de dung trong cac bai kiem thu."""
    return {
        "project": {
            "airport": "JFK",
            "start_year": 2023,
            "end_year": 2025,
            "flight_direction": "departures",
            "timezone": "UTC",
            "seed": 42,
        },
        "data": {
            "bts": {
                "raw_dir": "data/raw/bts",
            },
            "weather": {
                "raw_dir": "data/raw/weather",
                "station": "KJFK",
            },
            "interim_dir": "data/interim",
            "processed_dir": "data/processed",
        },
        "analysis": {
            "delay_threshold_minutes": 15,
        },
        "results": {
            "figures_dir": "ket_qua/hinh",
            "tables_dir": "ket_qua/bang",
        },
    }


def write_yaml(tmp_path: Path, data: dict | None = None) -> Path:
    """Ghi du lieu cau hinh vao mot file YAML tam thoi va tra ve duong dan."""
    config_path = tmp_path / "cau_hinh_test.yaml"
    content = valid_config_data() if data is None else data

    config_path.write_text(
        yaml.safe_dump(
            content,
            allow_unicode=True,
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    return config_path


def test_init_with_valid_yaml(tmp_path: Path) -> None:
    """Khoi tao CauHinh thanh cong voi file YAML hop le."""
    config_path = write_yaml(tmp_path)

    config = CauHinh(config_path)

    assert isinstance(config, CauHinh)
    assert config.airport == "JFK"
    assert config.start_year == 2023
    assert config.end_year == 2025


def test_init_file_not_found(tmp_path: Path) -> None:
    """Bao loi CauHinhError khi file YAML khong ton tai."""
    missing_path = tmp_path / "missing.yaml"

    with pytest.raises(
        CauHinhError,
        match="Không tìm thấy file cấu hình",
    ):
        CauHinh(missing_path)


def test_init_invalid_yaml(tmp_path: Path) -> None:
    """Bao loi CauHinhError khi noi dung YAML sai cu phap."""
    config_path = tmp_path / "invalid.yaml"
    config_path.write_text("project: [unclosed", encoding="utf-8")

    with pytest.raises(CauHinhError, match="đã bị lỗi"):
        CauHinh(config_path)


def test_init_yaml_root_not_dictionary(tmp_path: Path) -> None:
    """Bao loi khi YAML co lop ngoai cung khong phai dictionary."""
    config_path = tmp_path / "not_dictionary.yaml"
    config_path.write_text("- item_1\n- item_2\n", encoding="utf-8")

    with pytest.raises(CauHinhError, match="phải là dictionary"):
        CauHinh(config_path)


def test_get_existing_nested_key(tmp_path: Path) -> None:
    """Lay dung gia tri bang key dang duong dan phan cach boi dau cham."""
    config = CauHinh(write_yaml(tmp_path))

    assert config.get("project.airport") == "JFK"
    assert config.get("data.weather.station") == "KJFK"
    assert config.get("analysis.delay_threshold_minutes") == 15


def test_get_invalid_key(tmp_path: Path) -> None:
    """Phat sinh CauHinhError khi key khong ton tai."""
    config = CauHinh(write_yaml(tmp_path))

    with pytest.raises(
        CauHinhError,
        match="không tìm thấy trường cấu hình",
    ):
        config.get("project.invalid_key")


def test_get_empty_key(tmp_path: Path) -> None:
    """Phat sinh CauHinhError khi key la chuoi rong."""
    config = CauHinh(write_yaml(tmp_path))

    with pytest.raises(CauHinhError, match="key phải là chuỗi không rỗng"):
        config.get("")


def test_properties_return_correct_values(tmp_path: Path) -> None:
    """Kiem tra cac property cong khai cua CauHinh."""
    config = CauHinh(write_yaml(tmp_path))

    assert config.airport == "JFK"
    assert config.start_year == 2023
    assert config.end_year == 2025
    assert config.flight_direction == "departures"
    assert config.timezone == "UTC"
    assert config.seed == 42
    assert config.station == "KJFK"
    assert config.delay_threshold_minutes == 15

#phải return về absolute path 
def test_get_path_returns_absolute_path(tmp_path: Path) -> None:
    """Chuyen duong dan tu YAML thanh doi tuong Path tuyet doi."""
    config = CauHinh(write_yaml(tmp_path))

    result = config.get_path("data.bts.raw_dir")

    assert isinstance(result, Path)
    assert result.is_absolute()
    assert result.parts[-3:] == ("data", "raw", "bts")


#ko cho path là non_strong
def test_get_path_rejects_non_string_value(tmp_path: Path) -> None:
    """Bao loi neu gia tri duong dan khong phai chuoi khong rong."""
    config = CauHinh(write_yaml(tmp_path))
    config._data["data"]["bts"]["raw_dir"] = 123

    with pytest.raises(
        CauHinhError,
        match="data.bts.raw_dir phải là chuỗi không rỗng",
    ):
        config.get_path("data.bts.raw_dir")


def test_validate_end_year_before_start_year(tmp_path: Path) -> None:
    """Khong chap nhan end_year nho hon start_year."""
    data = valid_config_data()
    data["project"]["start_year"] = 2025
    data["project"]["end_year"] = 2023

    with pytest.raises(
        CauHinhError,
        match="end_year không được nhỏ hơn start_year",
    ):
        CauHinh(write_yaml(tmp_path, data))


def test_validate_invalid_flight_direction(tmp_path: Path) -> None:
    """Chi chap nhan flight_direction bang departures."""
    data = valid_config_data()
    data["project"]["flight_direction"] = "arrivals"

    with pytest.raises(CauHinhError, match="chuyến bay khởi hành"):
        CauHinh(write_yaml(tmp_path, data))


def test_validate_invalid_timezone(tmp_path: Path) -> None:
    """Khong chap nhan ten mui gio khong hop le."""
    data = valid_config_data()
    data["project"]["timezone"] = "Invalid/Timezone"

    with pytest.raises(CauHinhError, match="Invalid/Timezone không hợp lệ"):
        CauHinh(write_yaml(tmp_path, data))


def test_validate_seed_out_of_range(tmp_path: Path) -> None:
    """Seed phai nam trong khoang tu 0 den 2**32 - 1."""
    data = valid_config_data()
    data["project"]["seed"] = 2**32

    with pytest.raises(CauHinhError, match="project.seed phải nằm trong khoảng"):
        CauHinh(write_yaml(tmp_path, data))


def test_validate_delay_threshold_must_be_numeric(tmp_path: Path) -> None:
    """Nguong delay phai co kieu int hoac float."""
    data = valid_config_data()
    data["analysis"]["delay_threshold_minutes"] = "15"

    with pytest.raises(
        CauHinhError,
        match="analysis.delay_threshold_minutes phải là số",
    ):
        CauHinh(write_yaml(tmp_path, data))


def test_validate_delay_threshold_cannot_be_negative(tmp_path: Path) -> None:
    """Nguong delay khong duoc am."""
    data = valid_config_data()
    data["analysis"]["delay_threshold_minutes"] = -1

    with pytest.raises(
        CauHinhError,
        match="phải hữu hạn và không âm",
    ):
        CauHinh(write_yaml(tmp_path, data))


def test_validate_results_directory_must_not_be_empty(
    tmp_path: Path,
) -> None:
    """Thu muc luu bang ket qua khong duoc la chuoi rong."""
    data = valid_config_data()
    data["results"]["tables_dir"] = ""

    with pytest.raises(
        CauHinhError,
        match="results.tables_dir phải là chuỗi không rỗng",
    ):
        CauHinh(write_yaml(tmp_path, data))


def test_str_contains_project_information(tmp_path: Path) -> None:
    """Kiem tra chuoi mo ta doi tuong co thong tin du an."""
    config = CauHinh(write_yaml(tmp_path))

    result = str(config)

    assert "JFK" in result
    assert "2023-2025" in result
    assert "departures" in result
    assert "15 phút" in result


def test_repr_contains_config_path(tmp_path: Path) -> None:
    """Kiem tra repr hien thi duong dan file cau hinh."""
    config_path = write_yaml(tmp_path)
    config = CauHinh(config_path)

    assert repr(config) == f"CauHinh(config_path={str(config_path)!r})"
