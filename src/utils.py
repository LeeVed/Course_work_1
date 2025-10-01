from datetime import datetime
from pandas import DataFrame
import pandas as pd


def greeting_actual_time() -> str:
    """Функция приветствует пользователя в зависимости от времени суток"""
    user_datetime = datetime.now()
    user_hour = user_datetime.hour
    if 5 <= user_hour < 11:
        return "Доброе утро"
    elif 11 <= user_hour < 17:
        return "Добрый день"
    elif 17 <= user_hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def get_slice_date(date_time: str, date_format: str ="%Y-%m-%d %H:%M:%S") -> list:
    """ Функция принимает дату пользователя и возвращает список с начала месяца до даты пользователя """
    dt = datetime.strptime(date_time, date_format)
    month_first_day = dt.replace(day=1)
    return [month_first_day.strftime("%d-%m-%Y"), dt.strftime("%d-%m-%Y")]


def get_date_slice_excel(path_to_file: str, period_list: list) -> DataFrame:
    """Функция принимает путь к файлу excel и список дат, а возвращает данные из excel таблицы по списку дат"""

    df = pd.read_excel(path_to_file)

    df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)
    start_date = datetime.strptime(period_list[0], "%d.%m.%Y %H:%M:%S")
    end_date = datetime.strptime(period_list[1], "%d.%m.%Y %H:%M:%S")
    df_range = df[(df["Дата операции"] >= start_date) & (df["Дата операции"] <= end_date)]
    sorted_df = df_range.sort_values(by="Дата операции")
    return sorted_df