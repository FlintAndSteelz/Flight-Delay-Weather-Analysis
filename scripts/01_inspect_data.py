from pathlib import Path
import yaml 
import re # re =  regular expression 
import zipfile 
import pandas as pd
from pandas.api.types import is_numeric_dtype 
import time


# ============================================================
# INSPECTION SETTINGS
# ============================================================

RUN_FULL_ZIP_VALIDATION = False
SAMPLE_ROWS = 1000
"""
The problem when we attached use 1000 rows as a sample is that we might miss something:
_We might not detect duplicate records elsewhere in the csv (bcs the csv is too large, 1000 rows with no duplicates
does no guarantee other rows do not have duplicates)
_We might underestimate missing values 
_We might not observe unsual values that occur later
_ The descriptive statistics might not represent the whole dataset 



"""

# Start measuring the total script runtime
SCRIPT_START_TIME = time.perf_counter()

# ============================================================
# PART 1 - PROJECT CONFIGURATION
# ============================================================

#1.1. Locate project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]
#xác định project root (tức là địa chỉ chứa của repo)
# __file__ là một special variable trong  python, nó chứa đường dẫn đến file Python đang thực thi
# resolve() là method của đối tượng Path => nó chuyển dường dâ nx thành absoluate path đã được giải quyết

#1.2/ Locate configuration file 
CONFIG_PATH = PROJECT_ROOT / "cau_hinh.yaml"
# vd: PROJECT_ROOT / "data" / "raw" => return  "Flight-Delay-Weather-Analysis/data/raw"

#1.3. Check whether configuration file exits
#nếu mà teammate chưa tải cấu hình lamine yamal về thì tự động sẽ báo lỗi này 
if not CONFIG_PATH.is_file():
    raise FileNotFoundError(
        f"Configuration file not found: {CONFIG_PATH}"
    )



#1.4 Load project configuration
with open(CONFIG_PATH, "r", encoding = "utf-8") as file:
    config = yaml.safe_load(file)
    #yaml.safe_load() đọc nội dung Yaml và chuyển thành python objects 
    #sau khi đọc thì sẽ có dạng như: 
    """
    config = {
    "project": {
        "name": "Flight Delay and Weather Analysis",
        "airport": "JFK",
        "start_year": 2023,
        "end_year": 2025
    }
}
    """

#1.5 Validate configuration structure
if not isinstance(config, dict):
    raise ValueError(
        "Configuration must contain a YAML dictionary"
    )
# 1.6 Display basic information
print("\n" + "=" * 60)
print("PART 1 - PROJECT CONFIGURATION")
print("=" * 60)
print(f"Project root: {PROJECT_ROOT}")
print(f"Configuration file: {CONFIG_PATH}")
print(f"Configuration sections: {list(config.keys())}")
""" 
On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_7.zip
Ta muốn python lấy ra 
year = 2024
month = 7
thì import re sẽ giúp ta nhận diện được 2024_7.zip 
Sau khi đọc cau_hinh.yaml ta sẽ lấy đường dẫn BTS 
data:
    bts:
        raw_dir: data/raw/bts 
BTS_DIR = PROJECT_ROOT / config["data"]["bts"]["raw_dir"] => trả về đường dẫn của folder chứa 48 file zip
tiếp theo là kiểm t ra xem folder BTS có thực sự tồn tại hay khôn
Tiếp theo là bước tìm tất cả các file zip
zip_files = sorted(BTS_DIR.glob("*.zip"))
glob() tìm những file khớp một pattern là zip: *  = bất kì chuỗi kí tự nào   |||  .zip  = phải kết thúc bằng với .zip
tức là sẽ chỉ lấy file .zip thoi  còn các file như .csv   .md thì khong lấy
và chúng ta cũng sẽ cần sort các đường dẫn lại theo từ nhỏ đến lớn 
Sau đó chúng ta in ra BTS directory và zip files found  
"""

# ============================================================
# PART 2 - BTS FILE DISCOVERY
# ============================================================
print("\n" + "=" * 60)
print("PART 2 - BTS FILE DISCOVERY")
print("=" * 60)

#2.1 Locate BTS Raw data directory 
BTS_DIR = PROJECT_ROOT / config['data']['bts']['raw_dir']

#2.2check whether bts directory exists
if not BTS_DIR.is_dir():
    raise FileNotFoundError(
        f"BTS directory not found: {BTS_DIR}"
    )

#2.3 Find all Zip files inside the BTS directory 
zip_files = sorted(BTS_DIR.glob("*.zip"))
print(f"BTS directory: {BTS_DIR}")
print(f"ZIP files found: {len(zip_files)}")
"""  
sau phần đầu thì ta có là: zip_files: list các path 
zip_files[0]: phần tử đầu tiên ở trong list 
zip_files[0].name: On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2022_1.zip
pattern: r"(*\\d*{4})_(*\\d*{1,2})*\\\\.*zip$"
r -> raw_string:  
Sau khi tìm thấy pattern thì ta có thể lấy phần đã match
"""

#2.4 extract, add, and sort all 48 files zip into a parsed_files list 
parsed_files = []
unmatched_files = []
for zip_file in zip_files:
    match = re.search(
        r"(\d{4})_(\d{1,2})\.zip$",
        zip_file.name
    )
    if match:
        year = int(match.group(1))
        month = int(match.group(2))
        parsed_files.append(
            (year, month, zip_file)
        )
    else:
        unmatched_files.append(zip_file.name)

#2.5 thêm lệnh sort lại các tuple:
parsed_files.sort(key = lambda item: (item[0], item[1]))
#lambda item: (item[0], item[1]) -> với mỗi zip_file trong parsed_files ta thấy (year, month) làm key để xếp 

#2.6 display filename parsing results 
print("\n--- 2.6 Filename Parsing Results ---")
print(f"Successfully parsed files: {len(parsed_files)}")
print(f"unmatched files: {len(unmatched_files)}")

for year, month, zip_file in parsed_files:
    print(year, month, zip_file.name)

#2.7 filter 2023-2025 files 
#get analysis period from configuration
START_YEAR= config["project"]["start_year"]
END_YEAR = config["project"]['end_year']

#keep only files inside the main analysis period
analysis_files = []

for year, month, zip_file in parsed_files:
    if START_YEAR <= year <= END_YEAR:
        analysis_files.append(
            (year, month, zip_file)
        )

print("\n--- 2.7 Analysis Period ---")
print(f"Analysis period: {START_YEAR}-{END_YEAR}")
print(f"Analysis ZIP files: {len(analysis_files)}")

#2.8 check whether all expected months are present:

actual_months= {
    (year,month)
    for year, month, zip_file in analysis_files
}

expected_months = {
    (year,month)
    for year in range(START_YEAR, END_YEAR+1)
    for month in range(1,13)
}

missing_months = expected_months - actual_months 

print("\n--- 2.8 Monthly Coverage ---")
print(f"Expected months: {len(expected_months)}")
print(f"Actual unique months: {len(actual_months)}")
print(f"Missing months: {sorted(missing_months)}")

#2.9 check duplicate months

month_counts = {}

for year, month, zip_file in analysis_files:
    key = (year, month)
    if key not in month_counts:
        month_counts[key] = 1
    else:
        month_counts[key] +=1 

duplicate_months ={
    key: count 
    for key, count in month_counts.items()
    if count > 1

}

unexpected_months = actual_months - expected_months

print("\n--- 2.9 Duplicate and Unexpected Months ---")
print(f"Duplicate months: {duplicate_months}")
print(f"Unexpected months: {sorted(unexpected_months)}")


# ============================================================
# PART 3 - BTS ZIP VALIDATION
# ============================================================
print("\n" + "=" * 60)
print("PART 3 - BTS ZIP VALIDATION")
print("=" * 60)

#3.1 Select one zip file (to test)
print("\n--- 3.1-3.4 Single ZIP Validation ---")

if not analysis_files:
    raise ValueError("No analysis zip files found")

test_zip = analysis_files[0][2]
# analysis_files nó có nhiều cái tuple(year, month, zip_file) -> 0 -> 2 name 
print(f"\ntesting zip: {test_zip.name}")

#3.2 Open and inspect zip contents

""" 
zipfile.ZipFile() là một class trong module zipfile. 
khi mà gọi zipfile.ZipFile(test_zip, "r")
thì python tạo một object để đọc nội dung của zip
_ test_zip: đường dẫn zip cần mở
_ "r": read mode, chỉ đọc thôi, không thay đổi zip
_ .namelist() là method trả về một list các tên file và thư mục nằm bên trong ZIP 

"""

with zipfile.ZipFile(test_zip, "r") as zf: # -> mở zip file để đọc
    members = zf.namelist() # -> xem bên trong zip có những file nào
    print(f"Files inside Zip: {members}") # -> memebrs: list dùng để chứa tên các file bên trong zip 
    #3.3 Full CRC integrity checking is handled in Part 3.5.
    # In quick mode, we only inspect the ZIP directory here.
    print(
        "CRC integrity check: "
        + ("will run for all analysis ZIP files." if RUN_FULL_ZIP_VALIDATION
           else "skipped in quick mode.")
    )

    #3.4 check whether csv files are present 
    csv_files = []
    for name in members:
        if name.lower().endswith(".csv"):
            csv_files.append(name)
    print(f"CSV files found: {csv_files}")
    print(f"Number of csv files: {len(csv_files)}")


#3.5 Validate all analysis ZIP files
# Quick mode checks whether each ZIP can be opened and contains exactly one CSV.
# Full mode additionally reads ZIP members to verify CRC integrity with testzip().

valid_zip_files = []  # qualified ZIP files
zip_issues = []       # ZIP files with problems

zip_validation_start = time.perf_counter()

for year, month, zip_path in analysis_files:
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            # Reading the ZIP directory is lightweight compared with testzip().
            members = zf.namelist()

            # Find CSV files inside the current ZIP.
            csv_files = [
                name for name in members
                if name.lower().endswith(".csv")
            ]

            # Only perform the expensive CRC check in full mode.
            bad_file = None
            if RUN_FULL_ZIP_VALIDATION:
                bad_file = zf.testzip()

        # Check validation results after the ZIP has been opened.
        if bad_file is not None:
            zip_issues.append(
                (year, month, zip_path.name, f"Corrupted: {bad_file}")
            )
        elif len(csv_files) != 1:
            zip_issues.append(
                (year, month, zip_path.name, f"CSV count: {len(csv_files)}")
            )
        else:
            valid_zip_files.append(
                (year, month, zip_path, csv_files[0])
            )

    except (zipfile.BadZipFile, OSError, RuntimeError, EOFError) as error:
        zip_issues.append(
            (year, month, zip_path.name, str(error))
        )

zip_validation_seconds = time.perf_counter() - zip_validation_start

print("\\n--- 3.5 All ZIP Validation Summary ---")
print(
    "Validation mode: "
    + ("FULL (CRC check enabled)" if RUN_FULL_ZIP_VALIDATION
       else "QUICK (CRC check skipped)")
)
print(f"Valid ZIP files: {len(valid_zip_files)}")
print(f"ZIP files with issues: {len(zip_issues)}")
print(f"ZIP validation time: {zip_validation_seconds:.2f} seconds")

for issue in zip_issues:
    print(issue)

# ============================================================
# PART 4 - BTS CSV INSPECTION
# ============================================================
""" 
ở part trước chúng ta đã tạo ra valid_zip_files với mỗi phần tử có cấu trúc:
(year, month, zip_path, csv_name)
(
    2023,
    1,
    Path(".../2023_1.zip")
    "On_Time_Reporting_Carrier_..._2023_1.csv"
)

Mục tiêu ở part 4 này là tìm hiểu cấu trúc dữ liệu BTS trước khi tiến hành data cleaning 

1. 4.1 Read one BTS csv -> đọc dữ liệu csv từ file zip 
"""


#4.1 read one bts csv directly from zip
print("\n--- 4.1 Read One BTS CSV ---")

if not valid_zip_files:
    raise ValueError("No valid ZIP files available for inspection.")

year, month, zip_path, csv_name = valid_zip_files[0]
print(f"\n Inspecting BTS CSV: {year}-{month:02d}")
print(f"zip file: {zip_path.name}")
print(f"csv file: {csv_name}")


#Open the zip and read only a small sample of the CSV.
csv_read_start = time.perf_counter()

with zipfile.ZipFile(zip_path, "r") as zf:
    with zf.open(csv_name) as csv_file:
        df_sample = pd.read_csv(
            csv_file,
            nrows=SAMPLE_ROWS,
            low_memory=False
        )

csv_read_seconds = time.perf_counter() - csv_read_start
print(f"CSV sample rows requested: {SAMPLE_ROWS}")
print(f"CSV sample reading time: {csv_read_seconds:.2f} seconds")
print("\n First 5 rows(first 10 columns): ")
print("-" * 60)
print(df_sample.iloc[:5, :10].to_string(index = False))

""" 
ở part 3, chúng ta dùng: zipfile.ZipFile(zip_path, "r") để mở zipfile
còn ở part 4: zf.open(csv_name) -> đây là lệnh dùng để mở file csv trong file zip 
"""

#4.2 Inspect Data frame shape, columns and data types
"""Khi đã có df_sample, ta cần biết df có bao nhiêu dòng, bao nhiêu cột và các cột có dữ liệu kiểu gì"""
print("\n --- 4.2 Dataframe structure")

#check the number of rows and columns
print(f"samples shape: {df_sample.shape}")  # df_sample trả về một cấu trúc tuple: (number of rows, number of columns)
print(f"Number of rows: {df_sample.shape[0]}")
print(f"Number of columns: {df_sample.shape[1]}")

#display all column names:
print("\n Column names: ")
for index, column in enumerate(df_sample.columns, start= 1):
    print(f"{index}. {column}")

#display data types:
print('\n column data types: ')
print(df_sample.dtypes.to_string())


# ============================================================
# 4.3 Identify Required BTS Columns
# ============================================================

print("\n -- 4.3 Rquired BTS columns: ")

required_columns = [
    "FlightDate", 
    "Reporting_Airline",
    "Flight_Number_Reporting_Airline",
    "Origin",
    "Dest",
    "CRSDepTime",
    "DepDelay",
    "DepDel15",
    "Cancelled",
    "Diverted",
    "Distance"
]
print(f"Number of required columns: {len(required_columns)}")

#4.3.2 check column availability 

available_columns =[]
missing_columns = []

for column in required_columns:
    if column in df_sample.columns:
        available_columns.append(column)
    else:
        missing_columns.append(column)

print(f"Available columns: {len(available_columns)}")
print(f"Missing columns: {len(missing_columns)}")

print('\n Available required columns: ')
for column in available_columns:
    print(f"    [OK] {column}")

print("\nMissing required columns:")
if not missing_columns:
    print("  None")
else:
    for column in missing_columns:
        print(f"  [MISSING] {column}")



# ============================================================
# PART 4.4 - MISSING VALUES INSPECTION
# ============================================================
print("\n" + "=" * 60)
print("Part 4.4 - Missing values inspeciton")
print("=" * 60)

#4.4.1 Count missing values in each column
missing_counts = df_sample.isna().sum()
print("\n Missing values per col: ")
print(missing_counts)

#4.4.2 Calculate missing values percentages 
missing_percentages = (
    df_sample.isna().mean() * 100
).round(2)

print("\n Missing values percentage: ")
print(missing_percentages)

# 4.4.3 Combine results into a summary DataFrame

missing_summary = pd.DataFrame(
{    "missing_count": missing_counts,
    "missing_percentages": missing_percentages}
)
# 4.4.4 Sort columns by missing percentage
missing_summary = missing_summary.sort_values(
    by = "missing_percentages",
    ascending= False
)

print("Missing Values Summary")
print(missing_summary.to_string())

# ============================================================
# PART 4.5 - DUPLICATE RECORDS INSPECTION
# ============================================================

print('\n' + '='  * 60)
print("Part 4.5 - Duplicated records inspection")
print("=" * 60)

#4.5.1 Count exact duplicate records

duplicate_mask = df_sample.duplicated()
#mark the row into false if it has appeared before
duplicate_count = duplicate_mask.sum()
#print
print(f"total exact duplicates records: {duplicate_count}")

#4.5.2 identify and display duplicate records
"""in this part we will identify exactly which rows are duplicated
and display them"""

#be default, pandas uses keep = "first"
#however, now we want to identify all rows belonging to duplicate groups
#including the original occurences

duplicate_mask_all = df_sample.duplicated(keep = False)
duplicated_rows = df_sample[duplicate_mask_all]
#df_sample[condition] will just return the only rows where condition is True

print("\n4.5.2 Duplicate Records")
print(
    f"Rows belonging to duplicate groups: "
    f"{len(duplicated_rows)}"
)

if duplicated_rows.empty:
    print("No duplicate records are found")
else:
    print("\n Duplicate records (the first 10 rows)")
    print(
        duplicated_rows.head(10).to_string(index = False)
    )

#4.5.3: inspect potential duplicate flight records:

"""
so far we have checked whether two rows are completely identical.
Now we want to investigate whether two records might represent
the same flight even when some of their columns contain different values

to identify potential duplicates, we need to define a group of cols
that together identify a flight
"""

flight_key_cols = [
    "FlightDate",   #identify the flight data
    "Reporting_Airline", #identify the reporting airline
    "Flight_Number_Reporting_Airline", #identify the flight number
    "Origin", #Identify the departure airport
    "Dest", #identify the destination airport
    "CRSDepTime"
]

"""
Previously, we check df.sample.duplicated() -> this checks all columns
but we just want to compare selected columsn of flight_key_cols
"""

potential_duplicate_mask = df_sample.duplicated(
    subset = flight_key_cols,
    keep = False
)

potential_duplicate_rows = df_sample[potential_duplicate_mask]

print('\n --- 4.5.3 potential duplicate flight records: ')
print(f"Rows belonging to repeated flight keys: "
      f"{len(potential_duplicate_rows)}"
)

if potential_duplicate_rows.empty:
    print("No repeated flight keys found")
else:
    print("\n Potential duplicate flight records (flight 10 rows)")
    print(
        potential_duplicate_rows[
            flight_key_cols + ['DepDelay']
        ].head(10).to_string(index = False)
    )

# ============================================================
# PART 4.6 - DATA TYPES INSPECTION
# ============================================================

print("\n" + "=" * 60)
print("PART 4.6 - DATA TYPES INSPECTION")
print("=" * 60)

"""
before move to the cleaning or combining data parts, we need to understand
the data types of each col
a column can have a technically valid Python/Pandas data type but still
be unsuitable for its intended purpose
For ex: Flight_Number_Reporting_Airline is stored as an integer, but
conceptually it is an identifier, not as a number for measuring
p/s; we should not calculate the average flight number 
"""

#4.6.1: Summarise data types
dtype_counts = df_sample.dtypes.value_counts()
print('\n --- 4.6.1 Data Type distribution')
print(dtype_counts.to_string())
print('\n Total cols inspected: ', len(df_sample.columns))

#CRSDepTime: computer reservation system departure time
#: giờ khởi hành dự kiến của chuyến bay được ghi nhận trên hệ thống
#đặt chỗ máy tính



#4.6.2: inspect importtant column data types

"""
now we want to investigate the data types of specific columns that are important to our FDWA 
Consider these examples:

Column	                                Purpose	Expected data                   type

FlightDate	                            Flight date	                            datetime
Reporting_Airline	                    Airline identifier	                    object/category
Flight_Number_Reporting_Airline	        Flight identifier	                    integer or string
CRSDepTime	                            Scheduled departure time	            integer
DepDelay	                            Departure delay in minutes	            float
ArrDelay	                            Arrival delay in minutes                float
Cancelled	                            Cancellation indicator	                float or integer
Distance	                            Flight distance	                        float or integer

but actual data type are not simultaneoulsy conceptual data type
For ex: Flight_Number_Reporting_Airline	 may be stored as int64, but it represents an identifier not a quantity
"""

important_cols = [
    "FlightDate",
    "Reporting_Airline",
    "Flight_Number_Reporting_Airline",
    "Origin",
    "Dest",
    "CRSDepTime",
    "DepDelay",
    "ArrDelay",
    "Cancelled",
    "Distance"
]

print("--- 4.6.2 Important Column dtypes: ")

for col in important_cols:
    if col in df_sample.columns:
        print(f"{col:<35} | {str(df_sample[column].dtype):<15}")
    else:
        print(f"{col:<35} | NOT FOUND")



#part 4.6.3: identify potential data type inconsistencies
print("\n--- 4.6.3 Potential Data Type Inconsistencies ---")
#expected data types categories

expected_numeirc_cols = [
    'DepDelay',  
    'ArrDelay',
    'Distance',
    'Cancelled',
    'CRSDepTime'
]

for col in expected_numeirc_cols:
    if col not in df_sample.columns:
        print(f"[Missing] {col}")
        continue
    actual_dtype = df_sample[col].dtype

    if is_numeric_dtype(df_sample[col]):
        print(f'[OK] {col}: {actual_dtype}')
        #is_numeric_dtype(): function của pandas dùng để kiểm tra 1 series  có thuộc 1 kiểu số hay không 
    else:
        print(
            f"[Warning]: {col}",
            f"expected numeric got {actual_dtype}"
        )

#check "FlightDate" 
if "FlightDate" in df_sample.columns:
    actual_dtype = df_sample['FlightDate'].dtype

    #pd.api.types.is_datetime64_any_dtypes() is a pandas function used to check whether a column has a datetime as a data type
    if pd.api.types.is_datetime64_any_dtype(df_sample['FlightDate']):
        print(f"[ok] FlightData: {actual_dtype}")

    else:
        print(f"FlightDate is currently {actual_dtype}, not datetime")

# ============================================================
# PART 4.7 - NUMERICAL DATA INSPECTION
# ============================================================
print("\n" + "=" * 60)
print("PART 4.7 - NUMERICAL DATA INSPECTION")
print("=" * 60)
"""
 in this part we will investigate the statistical characteristics of numerical cols in our bts dataset
 We have knowned: 
 _which col exist
 _which cols contain missing values
 _Whether duplicate record exits 
 _What dtyes the columns use
 but we still do not know: what do the actual numerical values in our dataset look like
 like: 
_what is the average departure delay
_what is the max departure delay
_are there negative departure delays
_are there unusually large values
_how is flight distince distributed 
"""

#4.7.1: generate descriptive statistics

numerical_summary = df_sample.describe().round(2)
print(numerical_summary.to_string)
"""count: the number of non-missing observations
mean: tb, std: standard deviation, min,, mã"""

#4.7.2: focus on important numerical cols:
#in this project we will focus primarily on flight delays and weather

important_numeric_cols = [
    "DepDelay", # minute
    "ArrDelay", # minute
    "Distance", # mile
    "CRSDeptime", #minute
    "Cancelled" #binary indicator 
]

available_numeric_cols = [
    col for col in important_numeric_cols
    if col in df_sample.columns
    and pd.api.types.is_numeric_dtype(df_sample[col])
    #our list comprehension filters out columns that Pandas does not recognize as numeric:
]
print("\n--- 4.7.2 Important Numerical Columns ---")
print(
    (df_sample[available_numeric_cols].describe().round(2)).to_string()
)
#4.7.3 Inspect CRSDepTime
print("\n--- 4.7.3 CRSDepTime Inspection ---")
print("CRSDepTime dtype:", df_sample['CRSDepTime'].dtype)
print("\n Sample values: ")
print(df_sample['CRSDepTime'].head(10).to_list())


# ============================================================
# PART 5 - RUNTIME SUMMARY
# ============================================================

total_runtime_seconds = time.perf_counter() - SCRIPT_START_TIME,

print("\\n" + "=" * 60)
print("PART 5 - RUNTIME SUMMARY")
print("=" * 60)

print('\n')
print(f"Total script runtime: {total_runtime_seconds:.2f} seconds")

print(df_sample['FlightDate'].dtype)
