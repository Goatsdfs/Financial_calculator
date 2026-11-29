import pytest

from logic import FinanceLogic


def test_annuity_zero_rate() -> None:
    """При нулевой ставке платёж равен сумме, делённой на срок."""
    payment, total, overpay, schedule = (
        FinanceLogic.calculate_annuity_credit(12000, 12, 0)
    )
    assert payment == pytest.approx(1000.0)
    assert overpay == pytest.approx(0.0, abs=1e-6)
    assert len(schedule) == 12


def test_annuity_positive_rate() -> None:
    """Аннуитет: переплата = total - amount, остаток в конце ~0."""
    payment, total, overpay, schedule = (
        FinanceLogic.calculate_annuity_credit(100000, 12, 12)
    )
    assert payment > 0
    assert total > 100000
    assert overpay == pytest.approx(total - 100000, rel=1e-6)
    assert schedule[-1][4] == pytest.approx(0.0, abs=0.01)


def test_diff_credit_decreasing() -> None:
    """Дифференцированный: платежи убывают, остаток в конце ~0."""
    first, total, overpay, schedule = (
        FinanceLogic.calculate_diff_credit(120000, 12, 12)
    )
    payments = [row[1] for row in schedule]
    assert payments[0] > payments[-1]
    assert schedule[-1][4] == pytest.approx(0.0, abs=0.01)
