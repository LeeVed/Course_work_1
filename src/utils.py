import json, logging, os
from datetime import datetime
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv
from pandas import DataFrame

load_dotenv()  # переменныe из .env-файла

log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs")
log_file = os.path.join(log_dir, "utils.log")

logger = logging.getLogger("utils")  # создаем логер с именем модуля
logger.setLevel(logging.DEBUG)  # устанавливаем уровень логирования
file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")  # путь записи логов
file_formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s: %(message)s"
)  # устанавливаем формат вывода логов
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def greeting_actual_time() -> str:
    """Функция приветствует пользователя в зависимости от времени суток"""
    user_datetime = datetime.now()
    user_hour = user_datetime.hour
    if 5 <= user_hour < 11:
        logger.info("актуальное время суток")
        return "Доброе утро"
    elif 11 <= user_hour < 17:
        logger.info("актуальное время суток")
        return "Добрый день"
    elif 17 <= user_hour < 23:
        logger.info("актуальное время суток")
        return "Добрый вечер"
    else:
        logger.info("актуальное время суток")
        return "Доброй ночи"


def get_slice_date(date_time: str) -> list:
    """Функция возвращает список с начала месяца до даты пользователя"""

    dt = datetime.strptime(date_time, "%Y-%m-%d %H:%M:%S")  # задаем входной формат
    start_month = dt.replace(day=1)  # 1-е число месяца

    logger.info("выбранный период дат для фильтрации")
    return [start_month.strftime("%d.%m.%Y %H:%M:%S"), dt.strftime("%d.%m.%Y %H:%M:%S")]


def get_period_slice_excel(path_to_file: str, period_list: list) -> Any:
    """Функция возвращает данные из excel таблицы по списку дат"""

    logger.info(f"получение данных из файла {path_to_file}")
    df = pd.read_excel(path_to_file)  # читаем файл xlsx и получаем объект DataFrame

    df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)  # перевод строки в объект pd
    start_date = datetime.strptime(period_list[0], "%d.%m.%Y %H:%M:%S")
    end_date = datetime.strptime(period_list[1], "%d.%m.%Y %H:%M:%S")

    # фильтруем и получаем срез по интервалу дат
    filtered_df = df[(df["Дата операции"] >= start_date) & (df["Дата операции"] <= end_date)]

    # сортируем полученный срез по возрастанию даты
    sorted_df = filtered_df.sort_values(by="Дата операции", ascending=True)
    logger.info("список операций за выбранный период")
    return sorted_df


def get_card_info(transactions: DataFrame) -> list[dict]:
    """Функция принимает таблицу с транзакциями за определенный период и возвращает
    список карт (последние 4 цифры карты),
    общую сумму расходов,
    кешбэк (1 рубль на каждые 100 рублей)."""

    card_info_list = []
    for i, row in transactions.iterrows():
        serious_row = row
        four_last_digits = str(serious_row["Номер карты"]).replace("*", "")
        total_spent_amount = serious_row["Сумма операции с округлением"]
        cashback = total_spent_amount // 100
        card_data = {
            "four_last_digits": four_last_digits,
            "total_spent_amount": total_spent_amount,
            "cashback": cashback,
        }
        card_info_list.append(card_data)
    logger.info("список карт с расходами и кэшбэком")
    return card_info_list


def get_top_transactions(transactions: DataFrame) -> list[dict]:
    """Функция принимает таблицу с транзакциями за определенный период
    и возвращает топ транзакций по сумме платежа"""

    filtered_df = transactions.sort_values(by="Сумма операции", ascending=True)
    top_transactions_list = []
    for i, row in filtered_df.iterrows():
        date = row["Дата платежа"]
        amount = row["Сумма операции"]
        category = row["Категория"]
        description = row["Описание"]
        transaction_data = {"date": date, "amount": amount, "category": category, "description": description}
        top_transactions_list.append(transaction_data)

    top_five = top_transactions_list[:5]
    logger.info("ТОП-5 транзакций по сумме платежа")
    return top_five


def get_currency_rate(path_to_json: str) -> list[dict]:
    """Функция принимает path_to_json и получает курс валют и переводит в рубли через API"""
    api_key = os.getenv("API_KEY")
    # if not api_key:
    #     logger.error("API_KEY не найден")
    #     raise Exception("API_KEY не найден в переменных окружения")

    url = "https://api.twelvedata.com/exchange_rate"
    currency_rates = []
    with open(path_to_json, encoding="utf-8") as file:
        data = json.load(file)
        currencies = data["user_currencies"]
    for currency in currencies:
        params = {"symbol": f"{currency}/RUB", "apikey": os.getenv("API_KEY")}
        response = requests.get(url, params=params)
        if response.status_code == 200:
            json_data = response.json()
            get_data_rate = json_data.get("rate")
            currency_rates.append(get_data_rate)
        else:
            logger.error(f"API error: {response.status_code}")
            raise Exception(f"API error: {response.status_code}")
    return currency_rates


def get_stock_price(path_to_json: str) -> list[dict]:
    """Функция принимает на вход path_to_json и получает стоимость акций"""
    api_key = os.getenv("API_KEY")
    if not api_key:
        logger.error("API_KEY не найден")
        raise Exception("API_KEY не найден в переменных окружения")

    url = "https://api.twelvedata.com/price"
    stocks_price = []
    logger.info(f"получение данных из файла {path_to_json}")
    with open(path_to_json, encoding="utf-8") as file:
        data = json.load(file)
        stocks = data["user_stocks"]
    for stock in stocks:
        params = {"symbol": stock, "apikey": os.getenv("API_KEY")}
        response = requests.get(url, params=params)
        if response.status_code == 200:
            json_data = response.json()
            get_data_stock = json_data.get("price")
            stocks_price.append(get_data_stock)
        else:
            logger.error(f"API error: {response.status_code}")
            raise Exception(f"API error: {response.status_code}")
    logger.info("текущая стоимость акций")
    return stocks_price
