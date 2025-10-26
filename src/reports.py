import logging, os
from datetime import datetime
from typing import Any
from typing import Optional

import pandas as pd
from dateutil.relativedelta import relativedelta

from config import PATH_TO_REPORT

log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs")
log_file = os.path.join(log_dir, "reports.log")

logger = logging.getLogger("reports")  # логер с именем модуля
logger.setLevel(logging.DEBUG)  # уровень логирования
file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")  # путь для логов
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: %(message)s")  # формат логов
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def write_to_file(filename: Any | None = None) -> Any:
    """Декоратор для функций-отчетов, записывает в файл результат
    работы функции, формирующей отчет.
    Если задан filename, принимает имя файла в качестве параметра.
    """

    def decorator(func: Any) -> Any:
        """Возвращает обёртку, которая записывает в файл результат работы функции func"""

        def wrapper(*args: Any, **kwargs: Any) -> Any:
            """Обёртка для выполнения функции func с записью её результата"""

            result = func(*args, **kwargs)
            if filename:
                file = open(filename, mode="w", encoding="utf-8")
                file.write(f"{result}\n")
                file.close()
            else:
                file = open(PATH_TO_REPORT, mode="w", encoding="utf-8")
                file.write(f"{result}\n")
                file.close()
            return result

        return wrapper

    logger.info("произведена запись результата работы функции в файл")
    return decorator


@write_to_file(filename="")  # запись результата в файл
def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """
    Функция возвращает траты по заданной категории за последние три месяца от указанной даты.
    """

    if date is None:
        dt = datetime.now()
    else:
        dt = datetime.strptime(date, "%d.%m.%Y")  # задаем входной формат
    start_month = dt - relativedelta(months=3)  # 3 месяца до актуальной/выбранной даты

    # возвращаем список дат периода
    logger.info("задан период дат для фильтрации")
    time_period = [start_month.strftime("%d.%m.%Y"), dt.strftime("%d.%m.%Y")]

    transactions["Дата операции"] = pd.to_datetime(
        transactions["Дата операции"], dayfirst=True
    )  # перевод строки в объект pd
    start_date = datetime.strptime(time_period[0], "%d.%m.%Y")
    end_date = datetime.strptime(time_period[1], "%d.%m.%Y")

    # фильтруем и получаем срез по интервалу дат
    logger.info("получен срез операций по интервалу дат")
    filtered_df = transactions[
        (transactions["Дата операции"] >= start_date) & (transactions["Дата операции"] <= end_date)
    ]

    my_transaction_list = filtered_df.to_dict(orient="records")  # преобразуем df в список словарей
    result_by_category = []
    total_spent = 0
    for transaction in my_transaction_list:
        if transaction["Категория"] == category:
            result_by_category.append(transaction)
    for transaction in result_by_category:
        total_spent += transaction["Сумма операции с округлением"]
    result_pd = pd.DataFrame(result_by_category)  # преобразуем в DataFrame
    print(f"Траты по категории '{category}' {round(total_spent, 2)}")
    logger.info("получен список трат по категории")
    return result_pd
