"""
Модуль валидации пользовательского ввода.
Обеспечивает безопасное преобразование строк в числовые типы
с проверкой границ (минимум и максимум).
"""

from __future__ import annotations


class InputValidator:
    """Статические методы проверки и парсинга данных из полей ввода."""

    @staticmethod
    def parse_float(
            value_str: str,
            field_name: str,
            min_val: float | None = None,
            max_val: float | None = None,
    ) -> float:
        """Безопасное преобразование строки в число с плавающей точкой
        """
        cleaned = value_str.strip().replace(",", ".")
        if not cleaned:
            raise ValueError(f"Поле «{field_name}» не может быть пустым.")
        try:
            number = float(cleaned)
        except ValueError as exc:
            raise ValueError(
                f"Поле «{field_name}» должно содержать корректное число."
            ) from exc
        if min_val is not None and number < min_val:
            raise ValueError(
                f"Поле «{field_name}»: значение не может быть меньше {min_val}."
            )
        if max_val is not None and number > max_val:
            raise ValueError(
                f"Поле «{field_name}»: значение не может быть больше {max_val}."
            )
        return number

    @staticmethod
    def parse_int(
            value_str: str,
            field_name: str,
            min_val: int | None = None,
            max_val: int | None = None,
    ) -> int:
        """Безопасное преобразование строки в целое число с проверкой границ
        """
        cleaned = value_str.strip()
        if not cleaned:
            raise ValueError(f"Поле «{field_name}» не может быть пустым.")
        try:
            value = int(cleaned)
        except ValueError as exc:
            raise ValueError(
                f"Поле «{field_name}» должно быть целым числом."
            ) from exc
        if min_val is not None and value < min_val:
            raise ValueError(
                f"Поле «{field_name}»: значение не может быть меньше {min_val}."
            )
        if max_val is not None and value > max_val:
            raise ValueError(
                f"Поле «{field_name}»: значение не может быть больше {max_val}."
            )
        return value
