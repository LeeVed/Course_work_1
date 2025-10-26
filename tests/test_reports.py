from datetime import datetime
from unittest.mock import patch

import pandas as pd
import pytest
from pandas.core.interchange.dataframe_protocol import DataFrame

from src.reports import spending_by_category


def test_spending_by_category(dataframe: DataFrame) -> None:
    """Тест на верную фильтрацию трат по заданной категории"""

    result = spending_by_category(dataframe, "Супермаркеты", "05.01.2021")
    assert len(result) == 1
    assert result.iloc[0]["Категория"] == "Супермаркеты"
    assert result.iloc[0]["Описание"] == "Магнит"
    assert result.iloc[0]["Сумма операции"] == -1000
    assert result.iloc[0]["Дата операции"] == datetime(2021, 1, 1)


@pytest.mark.parametrize(
    "category, description, test_date",
    [
        ("Пополнения", "Т-Банк", "02.01.2021"),
        ("Транспорт", "Метро", "03.01.2021"),
    ],
)
def test_spending_by_category_param(dataframe: DataFrame, category: str, description: str, test_date: str) -> None:
    """параметризованный тест фильтрации трат по категории"""

    result = spending_by_category(dataframe, category, test_date)

    assert result.iloc[0]["Описание"] == description
    assert result.iloc[0]["Категория"] == category


def test_spending_by_category_with_specific_date() -> None:
    """Тест с конкретной датой"""

    test_transactions = pd.DataFrame(
        {
            "Дата операции": [
                "01.09.2023",  # попадает (сентябрь)
                "01.10.2023",  # попадает (октябрь)
                "01.11.2023",  # попадает (ноябрь)
                "01.08.2023",  # не попадает (август)
            ],
            "Категория": ["Супермаркеты"] * 4,
            "Сумма операции с округлением": [1000, 2000, 3000, 4000],
        }
    )

    target_date = "01.12.2023"

    with patch("builtins.print"):
        result = spending_by_category(test_transactions, "Супермаркеты", date=target_date)

    assert len(result) == 3  # сентябрь, октябрь, ноябрь
    assert result["Сумма операции с округлением"].sum() == 6000
