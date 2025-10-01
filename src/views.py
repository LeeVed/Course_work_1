from src.utils import greeting_actual_time, get_slice_date, get_date_slice_excel
from config import PATH_TO_EXCEL


def main_page(date_str: str) -> dict:
    """Функция, принимающая на вход строку с датой и временем в формате YYYY-MM-DD HH:MM:SS
    и возвращающая JSON-ответ"""
    # 0.Получить срез даты: пример - get_slice_date("2025-09-28 23:27:00") -> 01.09.2025-28.09.2025
    dates_slice = get_slice_date(date_str)
    data_frame_slice = get_date_slice_excel(PATH_TO_EXCEL, dates_slice)

    # 1.Приветствие в формате "Доброе утро/день/вечер/ночь"
    greeting = greeting_actual_time()

    # 2.По каждой карте

    # 3.Топ - 5 транзакций по сумме платежа.

    # 4.Курс валют.

    # 5. Стоимость акций из S & P500.

    result = {"greeting": greeting,
              "cards": [],
              "top_transactions": [],
              "currency_rates": [],
              "stock_prices": []
             }

    return result