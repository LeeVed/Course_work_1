import json
import pandas as pd

from config import PATH_TO_EXCEL
from src.reports import spending_by_category
from src.services import search_by_str
from src.views import main_page

df = pd.read_excel(PATH_TO_EXCEL)  # читаем файл xlsx и получаем объект DataFrame
list_dict = df.to_dict(orient="records")  # преобразуем df в список словарей

if __name__ == "__main__":
    print(json.dumps(main_page("2021-12-12 15:30:00"), ensure_ascii=False, indent=4))
    print(search_by_str("супермаркеты", list_dict))
    print(spending_by_category(df, "Аптеки", "04.05.2021"))
