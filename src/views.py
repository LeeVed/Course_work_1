from config import PATH_TO_EXCEL
from config import PATH_TO_JSON
from src.utils import get_card_info
from src.utils import get_currency_rate
from src.utils import get_period_slice_excel
from src.utils import get_slice_date
from src.utils import get_stock_price
from src.utils import get_top_transactions
from src.utils import greeting_actual_time


def main_page(date_str: str) -> dict:
    """Функция, принимающая на вход строку с датой и временем
    в формате YYYY-MM-DD HH:MM:SS и возвращающая JSON-ответ"""
    # 0.Получить срез даты
    dates_slice = get_slice_date(date_str)
    date_frame_slice = get_period_slice_excel(str(PATH_TO_EXCEL), dates_slice)

    # 1.Приветствие в формате "Доброе утро/день/вечер/ночь"
    greeting = greeting_actual_time()

    # 2.По каждой карте:
    # последние 4 цифры карты;
    # общая сумма расходов;
    # кешбэк (1 рубль на каждые 100 рублей).
    card_info = get_card_info(date_frame_slice)

    # 3.Топ - 5 транзакций по сумме платежа.
    transactions = get_top_transactions(date_frame_slice)

    # 4.Курс валют.
    rates = get_currency_rate(str(PATH_TO_JSON))

    # 5. Стоимость акций из S & P500.
    price = get_stock_price(str(PATH_TO_JSON))

    result = {
        "greeting": greeting,
        "cards": card_info,
        "top_transactions": transactions,
        "currency_rates": rates,
        "stock_prices": price,
    }

    return result
