import json, logging, os, re
from logging import FileHandler
from typing import Any

log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs")
log_file = os.path.join(log_dir, "services.log")

logger = logging.getLogger("services")  # логер с именем модуля
logger.setLevel(logging.DEBUG)  # уровень логирования
file_handler: FileHandler = logging.FileHandler(log_file, mode="w", encoding="utf-8")  # путь для логов
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: %(message)s")  # формат для логов
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def search_by_str(search: str, transactions_list: list[dict]) -> Any:
    """функция фильтрации операций по строке поиска"""

    result = []
    pattern = re.compile(search, re.IGNORECASE)
    # регистро-независимый шаблон для поиска

    for transaction in transactions_list:
        category_ = transaction.get("Категория", "")
        if category_ is not None and pattern.search(str(category_)):
            result.append(transaction)
    # упорядоченный вывод json
    json_result = json.dumps(result, ensure_ascii=False, indent=4, sort_keys=True)
    logger.info("получен список операций по строке поиска")
    return json_result
