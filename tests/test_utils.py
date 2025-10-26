import json
from datetime import datetime
from unittest.mock import Mock
from unittest.mock import mock_open
from unittest.mock import patch

import pandas as pd
import pytest

from src.utils import get_card_info
from src.utils import get_currency_rate
from src.utils import get_period_slice_excel
from src.utils import get_slice_date
from src.utils import get_stock_price
from src.utils import get_top_transactions
from src.utils import greeting_actual_time


@pytest.mark.parametrize(
    "mock_hour, expected",
    [
        (3, "Доброй ночи"),
        (10, "Доброе утро"),
        (16, "Добрый день"),
        (22, "Добрый вечер"),
    ],
)
def test_greeting_actual_time(mock_hour: int, expected: str) -> None:
    """Параметризованный тест на корректность приветствия в зависимости от времени суток"""

    mock_date = datetime(2025, 3, 10, mock_hour, 0, 0)

    with patch("src.utils.datetime") as mock_datetime:
        mock_datetime.now.return_value = mock_date

        result = greeting_actual_time()
        assert result == expected


def test_get_slice_date() -> None:
    """Тест на корректное получение дат (текущая и начало текущего месяца)"""
    assert get_slice_date("2021-05-14 16:17:35") == ["01.05.2021 16:17:35", "14.05.2021 16:17:35"]


@patch("pandas.read_excel")
def test_get_period_slice_excel(mock_read_excel: Mock, fixture_xlsx: pd.DataFrame) -> None:
    """Тест на проверку корректности количества операций, даты и суммы операции по выборке"""

    mock_read_excel.return_value = fixture_xlsx
    test_period = ["01.12.2021 18:00:00", "02.12.2021 15:00:00"]

    result = get_period_slice_excel("test_file.xlsx", test_period)

    mock_read_excel.assert_called_once_with("test_file.xlsx")
    # Проверяем что функция возвращает DataFrame
    assert isinstance(result, pd.DataFrame)
    # Проверяем что результат содержит ожидаемые колонки
    expected_columns = ["Дата операции", "Сумма операции", "Категория", "Описание"]
    for column in expected_columns:
        assert column in result.columns
    # Проверяем что даты отсортированы
    assert result["Дата операции"].is_monotonic_increasing


@pytest.mark.parametrize(
    "card_number, spent_amount, expected_cashback",
    [
        ("*1234", 100, 1),  # ровно 100
        ("*5678", 199, 1),  # меньше 200
        ("*9999", 200, 2),  # ровно 200
        ("*0000", 999, 9),  # 999 // 100 = 9
        ("*1111", 0, 0),  # нулевая сумма
        ("*2222", 50, 0),  # меньше 100
    ],
)
def test_get_card_info_cashback_parametrized(card_number: str, spent_amount: int, expected_cashback: int) -> None:
    """Параметризованный тест расчета кешбэка"""

    transactions = pd.DataFrame({"Номер карты": [card_number], "Сумма операции с округлением": [spent_amount]})

    result = get_card_info(transactions)

    assert len(result) == 1
    assert result[0]["cashback"] == expected_cashback
    assert result[0]["four_last_digits"] == card_number.replace("*", "")
    assert result[0]["total_spent_amount"] == spent_amount


def test_correct_card_number(dataframe: pd.DataFrame) -> None:
    """Тест корректной обработки номера карты"""

    result = get_card_info(dataframe)
    card_numbers = {item["four_last_digits"] for item in result}
    expected_numbers = {"1234567890", "9876543210"}
    assert card_numbers == expected_numbers


def test_correct_cashback(dataframe: pd.DataFrame) -> None:
    """Тест корректного расчета кэшбэка"""

    result = get_card_info(dataframe)
    for item in result:
        expected_cashback = round(item["total_spent_amount"] // 100)
        assert item["cashback"] == expected_cashback


def test_get_top_transactions(dataframe: pd.DataFrame) -> None:
    """Тест, что функция возвращает ровно 5 операций"""

    result = get_top_transactions(dataframe)
    assert len(result) == 5


def test_correctly_sorted_transactions(dataframe: pd.DataFrame) -> None:
    """Тест на корректную сортировку операций"""

    df = pd.DataFrame(dataframe)
    result = get_top_transactions(df)
    amounts = [transaction["amount"] for transaction in result]
    expected_amounts = [-2500, -1000, -150, 300, 500]
    assert amounts == expected_amounts


@patch("requests.get")
@patch("os.getenv")
def test_get_currency_rate(mock_getenv: Mock, mock_requests_get: Mock) -> None:
    """Тест на успешное получение курса валют"""

    mock_getenv.return_value = "test_api_key"
    mock_file_data = {"user_currencies": ["USD", "EUR"]}

    # моки ответов
    mock_response1 = Mock(status_code=200, json=Mock(return_value={"rate": "91.50"}))
    mock_response2 = Mock(status_code=200, json=Mock(return_value={"rate": "99.25"}))
    mock_requests_get.side_effect = [mock_response1, mock_response2]

    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        result = get_currency_rate("test_currencies.json")

    assert result == ["91.50", "99.25"]
    assert mock_requests_get.call_count == 2

    # Проверяем что запросы были с правильными параметрами
    usd_call = mock_requests_get.call_args_list[0]
    assert usd_call[1]["params"] == {"symbol": "USD/RUB", "apikey": "test_api_key"}

    eur_call = mock_requests_get.call_args_list[1]
    assert eur_call[1]["params"] == {"symbol": "EUR/RUB", "apikey": "test_api_key"}


@patch("requests.get")
@patch("os.getenv")
@patch("src.utils.logger")
def test_get_currency_rate_logger_success(mock_logger: Mock, mock_getenv: Mock, mock_requests_get: Mock) -> None:
    """Тест успешой работы логгера при нормальном выполнении"""

    mock_getenv.return_value = "test_api_key"
    mock_file_data = {"user_currencies": ["USD", "EUR"]}
    # Мок успешных ответов API
    mock_responses = [
        Mock(status_code=200, json=Mock(return_value={"rate": "91.50"})),
        Mock(status_code=200, json=Mock(return_value={"rate": "99.25"})),
    ]
    mock_requests_get.side_effect = mock_responses

    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        result = get_currency_rate("test_currencies.json")

    # Проверяем что НЕ было вызовов error логгера
    mock_logger.error.assert_not_called()
    # Проверяем что функция завершилась успешно
    assert result == ["91.50", "99.25"]


@patch("requests.get")
@patch("os.getenv")
@patch("src.utils.logger")
def test_get_currency_rate_logger_api_error(mock_logger: Mock, mock_getenv: Mock, mock_requests_get: Mock) -> None:
    """Тест что логгер логирует ошибки API"""

    mock_getenv.return_value = "test_api_key"
    mock_file_data = {"user_currencies": ["USD"]}

    # Мок ошибки API
    mock_response = Mock(status_code=500, text="Internal Server Error")
    mock_requests_get.return_value = mock_response

    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        with pytest.raises(Exception, match="API error: 500"):
            get_currency_rate("test_currencies.json")

    # Проверяем что логгер error был вызван с правильным сообщением
    mock_logger.error.assert_called_once_with("API error: 500")


@patch("requests.get")
@patch("os.getenv")
def test_get_stock_price(mock_getenv: Mock, mock_requests_get: Mock) -> None:
    """Тест на успешное получение стоимости акций"""

    mock_getenv.return_value = "test_api_key"
    mock_file_data = {"user_stocks": ["AAPL", "MSFT"]}

    # моки ответов API
    mock_responses = [
        Mock(status_code=200, json=Mock(return_value={"price": "182.63"})),
        Mock(status_code=200, json=Mock(return_value={"price": "378.85"})),
    ]
    mock_requests_get.side_effect = mock_responses

    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        result = get_stock_price("stocks.json")

    assert result == ["182.63", "378.85"]
    assert mock_requests_get.call_count == 2


@patch("requests.get")
@patch("os.getenv")
@patch("src.utils.logger")
def test_get_stock_price_logger_success(mock_logger: Mock, mock_getenv: Mock, mock_requests_get: Mock) -> None:
    """Тест что логгер корректно логирует успешное выполнение"""

    mock_getenv.return_value = "test_api_key"
    mock_file_data = {"user_stocks": ["AAPL", "GOOGL"]}
    # Мок успешных ответов API
    mock_responses = [
        Mock(status_code=200, json=Mock(return_value={"price": "182.63"})),
        Mock(status_code=200, json=Mock(return_value={"price": "138.21"})),
    ]
    mock_requests_get.side_effect = mock_responses

    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        result = get_stock_price("test_stocks.json")

    # Проверяем информационные логи
    mock_logger.info.assert_any_call("получение данных из файла test_stocks.json")
    mock_logger.info.assert_any_call("текущая стоимость акций")
    # Проверяем что не было ошибок
    mock_logger.error.assert_not_called()
    # Проверяем результат
    assert result == ["182.63", "138.21"]


@patch("os.getenv")
@patch("src.utils.logger")
def test_get_stock_price_logger_no_api_key(mock_logger: Mock, mock_getenv: Mock) -> None:
    """Тест что логгер логирует отсутствие API_KEY"""

    mock_getenv.return_value = None  # API_KEY не найден

    with pytest.raises(Exception, match="API_KEY не найден в переменных окружения"):
        get_stock_price("test_stocks.json")

    # Проверяем что логгер error был вызван с правильным сообщением
    mock_logger.error.assert_called_once_with("API_KEY не найден")


@patch("requests.get")
@patch("os.getenv")
@patch("src.utils.logger")
def test_get_stock_price_logger_api_error(mock_logger: Mock, mock_getenv: Mock, mock_requests_get: Mock) -> None:
    """Тест что логгер логирует ошибки API"""

    mock_getenv.return_value = "test_api_key"
    mock_file_data = {"user_stocks": ["AAPL"]}

    # Мок ошибки API
    mock_response = Mock(status_code=404, text="Stock not found")
    mock_requests_get.return_value = mock_response

    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        with pytest.raises(Exception, match="API error: 404"):
            get_stock_price("test_stocks.json")

    # Проверяем что были вызваны оба info лога и error лог
    mock_logger.info.assert_called_once_with("получение данных из файла test_stocks.json")
    mock_logger.error.assert_called_once_with("API error: 404")
    # Второй info лог не должен быть вызван из-за ошибки
    assert mock_logger.info.call_count == 1
