# from src.flight_weather.nap import NguonBTS
# from src.flight_weather.nap import NguonThoiTiet

# nguon1 = NguonBTS("data/raw/bts")

# df = nguon1.doc_du_lieu()

# print(df.head())
# print(df.shape)
# print(df.info())



# nguon2 = NguonThoiTiet(
#     "data/raw/weather/weather observations at JFK.csv"
# )

# df = nguon2.doc_du_lieu()

# print(df.head())
# print(df.shape)
# print(df.columns.tolist())

import json

class Diem:
    def __init__(self, x, y):
        self.x, self.y = x, y

class MaHoaThieu(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Diem):
            return {"x": o.x, "y": o.y}

print(json.dumps({"p": Diem(1, 2), "t": {1, 2}}, cls=MaHoaThieu))
