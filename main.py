from __future__ import annotations

import sys
import traceback
from tkinter import messagebox

from gui import FinancialCalculatorApp


def main() -> int:
    """Инициализирует и запускает главный цикл приложения"""
    try:
        app = FinancialCalculatorApp()

        def handle_exception(exc_type, exc_value, exc_tb) -> None:
            """Глобальный перехват необработанных исключений Tkinter"""
            traceback.print_exception(exc_type, exc_value, exc_tb)
            messagebox.showerror(
                "Непредвиденная ошибка",
                f"{exc_type.__name__}: {exc_value}\n\n"
                "Приложение продолжит работу.",
            )

        app.report_callback_exception = handle_exception
        app.mainloop()
    except Exception as exc:  # noqa: BLE001 — последний рубеж
        print(f"Критическая ошибка запуска: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
