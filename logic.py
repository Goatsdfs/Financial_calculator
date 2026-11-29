from __future__ import annotations

from typing import List, Tuple


class FinanceLogic:

    @staticmethod
    def calculate_annuity_credit(
            amount: float, months: int, annual_rate: float
    ) -> Tuple[float, float, float, List[Tuple[int, float, float, float, float]]]:
        """Рассчитывает аннуитетный кредит и помесячный график платежей.

        :param amount: сумма кредита (> 0)
        :param months: срок в месяцах (> 0)
        :param annual_rate: годовая ставка в процентах (>= 0)
        :return: (ежемесячный платёж, общая сумма, переплата, график)
        :raises ValueError: при некорректных входных данных
        """
        if amount <= 0 or months <= 0 or annual_rate < 0:
            raise ValueError("Сумма и срок должны быть > 0, ставка >= 0.")

        monthly_rate = annual_rate / 12 / 100
        if monthly_rate == 0:
            monthly_payment = amount / months
        else:
            factor = (1 + monthly_rate) ** months
            monthly_payment = amount * (monthly_rate * factor) / (factor - 1)

        total_payment = monthly_payment * months
        overpayment = total_payment - amount

        schedule: List[Tuple[int, float, float, float, float]] = []
        balance = amount
        for month in range(1, months + 1):
            interest_part = balance * monthly_rate  # сколько процентов в рублях накрутили
            principal_part = monthly_payment - interest_part  # сколько идет в погашение долга / плата с уже уплаченными процентами
            balance = max(0.0, balance - principal_part)  # сколько сейчас должен
            schedule.append(
                (month, monthly_payment, principal_part, interest_part, balance)  # кортеж информации 1 месяца
            )

        return monthly_payment, total_payment, overpayment, schedule

    @staticmethod
    def calculate_diff_credit(
            amount: float, months: int, annual_rate: float
    ) -> Tuple[float, float, float, List[Tuple[int, float, float, float, float]]]:
        """Рассчитывает дифференцированный кредит и график платежей.

        :return: (первый платёж, общая сумма, переплата, график)
        """
        if amount <= 0 or months <= 0 or annual_rate < 0:
            raise ValueError("Сумма и срок должны быть > 0, ставка >= 0.")

        monthly_rate = annual_rate / 12 / 100
        principal_part = amount / months  # сколько идет в погашение долга / фиксированная сумма, которая каждый месяц идёт в тело долга
        balance = amount
        total_payment = 0.0
        schedule: List[Tuple[int, float, float, float, float]] = []

        for month in range(1, months + 1):
            interest_part = balance * monthly_rate  # сколько процентов в рублях накрутили
            payment = principal_part + interest_part
            balance = max(0.0, balance - principal_part)
            total_payment += payment
            schedule.append(
                (month, payment, principal_part, interest_part, balance)
            )

        overpayment = total_payment - amount
        return schedule[0][1], total_payment, overpayment, schedule

    @staticmethod
    def calculate_deposit(
            initial: float,
            monthly_add: float,
            months: int,
            annual_rate: float,
            capitalize: bool,
    ) -> Tuple[float, float, float]:
        """Рассчитывает доходность банковского вклада.

        :param initial: начальная сумма (>= 0)
        :param monthly_add: ежемесячное пополнение (>= 0)
        :param months: срок в месяцах (> 0)
        :param annual_rate: годовая ставка в процентах (>= 0)
        :param capitalize: капитализация процентов
        :return: (итоговая сумма, сумма вложений, доход)
        :raises ValueError: при некорректных входных данных
        """
        if initial < 0 or monthly_add < 0:
            raise ValueError("Суммы не могут быть отрицательными.")
        if initial == 0 and monthly_add == 0:
            raise ValueError(
                "Хотя бы одна из сумм (начальная или пополнение) "
                "должна быть больше нуля."
            )
        if months <= 0 or annual_rate < 0:
            raise ValueError("Срок должен быть > 0, ставка >= 0.")

        monthly_rate = annual_rate / 12 / 100
        balance = initial  # месячная ставка в долях (процентах)
        total_invested = initial  # текущая сумма на счете
        accumulated_interest = 0.0  # копилка процентов без капитализации

        for _ in range(months):
            interest = balance * monthly_rate
            if capitalize:
                balance += interest + monthly_add
            else:
                accumulated_interest += interest
                balance += monthly_add
            total_invested += monthly_add

        final_amount = balance if capitalize else balance + accumulated_interest
        profit = final_amount - total_invested
        return final_amount, total_invested, profit

    @staticmethod
    def calculate_inflation(
            amount: float, years: int, inflation_rate: float
    ) -> Tuple[float, float]:
        """Рассчитывает покупательную способность и обесценивание капитала.

        :return: (реальная стоимость, потеря стоимости)
        """
        if amount <= 0 or years <= 0 or inflation_rate < 0:
            raise ValueError("Сумма и срок должны быть > 0, инфляция >= 0.")

        real_value = amount / ((1 + inflation_rate / 100) ** years)
        loss = amount - real_value
        return real_value, loss
