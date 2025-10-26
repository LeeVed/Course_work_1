from pprint import pprint

import pandas as pd

from config import PATH_TO_EXCEL
from src.reports import spending_by_category
from src.services import search_by_str
from src.views import main_page

df = pd.read_excel(PATH_TO_EXCEL)  # читаем файл xlsx и получаем объект DataFrame
list_dict = df.to_dict(orient="records")  # преобразуем df в список словарей

if __name__ == "__main__":
    pprint(main_page("2021-05-02 15:30:00"))
    pprint(search_by_str("супермаркеты", list_dict))
    pprint(spending_by_category(df, "Аптеки", "04.05.2021"))
