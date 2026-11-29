from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from logic import FinanceLogic
from validators import InputValidator


class FinancialCalculatorApp(tk.Tk):
    """Главное окно приложения с графическим интерфейсом."""

    NO_DATA_TEXT = "Расчеты еще не производились."

    def __init__(self) -> None:
        super().__init__()
        self.title("Финансовый калькулятор (Вариант 26)")
        self.geometry("920x600")
        self.minsize(760, 480)

        self.last_report_text = self.NO_DATA_TEXT
        self._setup_styles()
        self._create_menu()
        self._create_widgets()

    def _setup_styles(self) -> None:
        """Настройка базовых стилей виджетов ttk."""
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Result.TLabel", font=("Segoe UI", 10, "bold"))

    def _create_menu(self) -> None:
        """Создает главное меню приложения (Файл, Вид, Справка)."""
        menubar = tk.Menu(self)

        # Меню «Файл»
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(
            label="Сохранить последний расчет...", command=self._save_report
        )
        file_menu.add_command(
            label="Очистить все поля", command=self._clear_all
        )
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        # Меню «Вид» (настройка размеров окна)
        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(
            label="Компактный размер (800x520)",
            command=lambda: self.geometry("800x520"),
        )
        view_menu.add_command(
            label="Стандартный размер (920x600)",
            command=lambda: self.geometry("920x600"),
        )
        view_menu.add_command(
            label="Широкий размер (1150x720)",
            command=lambda: self.geometry("1150x720"),
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="Задать размер вручную...",
            command=self._open_resize_dialog,
        )
        menubar.add_cascade(label="Вид", menu=view_menu)

        # Меню «Справка»
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self._show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.config(menu=menubar)

    def _create_widgets(self) -> None:
        """Создает вкладки приложения с поддержкой масштабирования."""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.credit_tab = ttk.Frame(self.notebook, padding=10)
        self.deposit_tab = ttk.Frame(self.notebook, padding=10)
        self.inflation_tab = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.credit_tab, text="Кредитный калькулятор")
        self.notebook.add(self.deposit_tab, text="Калькулятор вкладов")
        self.notebook.add(self.inflation_tab, text="Инфляция")

        self._build_credit_tab()
        self._build_deposit_tab()
        self._build_inflation_tab()

    ############### Вкладка «Кредит» ##############

    def _build_credit_tab(self) -> None:
        """Формирует интерфейс вкладки кредитного калькулятора."""
        self.credit_tab.columnconfigure(1, weight=1)
        self.credit_tab.rowconfigure(0, weight=1)

        input_frame = ttk.LabelFrame(
            self.credit_tab, text="Параметры кредита", padding=10
        )
        input_frame.grid(row=0, column=0, sticky="ns", padx=(0, 10))

        ttk.Label(input_frame, text="Сумма кредита (руб.):").grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.credit_amount_var = tk.StringVar(value="500000")
        ttk.Entry(
            input_frame, textvariable=self.credit_amount_var, width=22
        ).grid(row=1, column=0, pady=4)

        ttk.Label(input_frame, text="Срок кредита (мес.):").grid(
            row=2, column=0, sticky="w", pady=4
        )
        self.credit_months_var = tk.StringVar(value="24")
        ttk.Entry(
            input_frame, textvariable=self.credit_months_var, width=22
        ).grid(row=3, column=0, pady=4)

        ttk.Label(input_frame, text="Годовая ставка (%):").grid(
            row=4, column=0, sticky="w", pady=4
        )
        self.credit_rate_var = tk.StringVar(value="16.5")
        ttk.Entry(
            input_frame, textvariable=self.credit_rate_var, width=22
        ).grid(row=5, column=0, pady=4)

        ttk.Label(input_frame, text="Тип платежей:").grid(
            row=6, column=0, sticky="w", pady=(10, 4)
        )
        self.credit_type_var = tk.StringVar(value="annuity")
        ttk.Radiobutton(
            input_frame,
            text="Аннуитетный",
            variable=self.credit_type_var,
            value="annuity",
        ).grid(row=7, column=0, sticky="w")
        ttk.Radiobutton(
            input_frame,
            text="Дифференцированный",
            variable=self.credit_type_var,
            value="diff",
        ).grid(row=8, column=0, sticky="w")

        ttk.Button(
            input_frame,
            text="Рассчитать",
            command=self._on_calculate_credit,
        ).grid(row=9, column=0, sticky="ew", pady=(15, 5))

        output_frame = ttk.LabelFrame(
            self.credit_tab, text="Результаты и график платежей", padding=10
        )
        output_frame.grid(row=0, column=1, sticky="nsew")
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(1, weight=1)

        self.credit_summary_var = tk.StringVar(
            value="Введите параметры и нажмите «Рассчитать»."
        )
        ttk.Label(
            output_frame,
            textvariable=self.credit_summary_var,
            style="Result.TLabel",
            justify="left",
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        columns = ("month", "payment", "principal", "interest", "balance")
        self.tree = ttk.Treeview(
            output_frame, columns=columns, show="headings", height=12
        )
        self.tree.heading("month", text="Месяц")
        self.tree.heading("payment", text="Платеж")
        self.tree.heading("principal", text="Основной долг")
        self.tree.heading("interest", text="Проценты")
        self.tree.heading("balance", text="Остаток")

        for col in columns:
            self.tree.column(col, width=105, anchor="center")

        scrollbar = ttk.Scrollbar(
            output_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")

    # ---------- Вкладка «Вклад» ----------

    def _build_deposit_tab(self) -> None:
        """Формирует интерфейс вкладки калькулятора вкладов."""
        frame = ttk.LabelFrame(
            self.deposit_tab, text="Расчет доходности вклада", padding=15
        )
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Начальная сумма (руб.):").grid(
            row=0, column=0, sticky="w", pady=6
        )
        self.dep_init_var = tk.StringVar(value="100000")
        ttk.Entry(frame, textvariable=self.dep_init_var, width=25).grid(
            row=0, column=1, padx=10, pady=6
        )

        ttk.Label(frame, text="Ежемесячное пополнение (руб.):").grid(
            row=1, column=0, sticky="w", pady=6
        )
        self.dep_add_var = tk.StringVar(value="10000")
        ttk.Entry(frame, textvariable=self.dep_add_var, width=25).grid(
            row=1, column=1, padx=10, pady=6
        )

        ttk.Label(frame, text="Срок размещения (мес.):").grid(
            row=2, column=0, sticky="w", pady=6
        )
        self.dep_months_var = tk.StringVar(value="12")
        ttk.Entry(frame, textvariable=self.dep_months_var, width=25).grid(
            row=2, column=1, padx=10, pady=6
        )

        ttk.Label(frame, text="Годовая ставка (%):").grid(
            row=3, column=0, sticky="w", pady=6
        )
        self.dep_rate_var = tk.StringVar(value="18.0")
        ttk.Entry(frame, textvariable=self.dep_rate_var, width=25).grid(
            row=3, column=1, padx=10, pady=6
        )

        self.dep_cap_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            frame,
            text="Ежемесячная капитализация процентов",
            variable=self.dep_cap_var,
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=8)

        ttk.Button(
            frame,
            text="Рассчитать доход",
            command=self._on_calculate_deposit,
        ).grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)

        self.dep_result_var = tk.StringVar(value="")
        ttk.Label(
            frame,
            textvariable=self.dep_result_var,
            style="Result.TLabel",
            justify="left",
        ).grid(row=6, column=0, columnspan=2, sticky="w", pady=10)

    # ---------- Вкладка «Инфляция» ----------

    def _build_inflation_tab(self) -> None:
        """Формирует интерфейс вкладки оценки инфляции."""
        frame = ttk.LabelFrame(
            self.inflation_tab,
            text="Оценка покупательной способности",
            padding=15,
        )
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Текущая сумма (руб.):").grid(
            row=0, column=0, sticky="w", pady=6
        )
        self.inf_amount_var = tk.StringVar(value="1000000")
        ttk.Entry(frame, textvariable=self.inf_amount_var, width=25).grid(
            row=0, column=1, padx=10, pady=6
        )

        ttk.Label(frame, text="Горизонт планирования (лет):").grid(
            row=1, column=0, sticky="w", pady=6
        )
        self.inf_years_var = tk.StringVar(value="5")
        ttk.Entry(frame, textvariable=self.inf_years_var, width=25).grid(
            row=1, column=1, padx=10, pady=6
        )

        ttk.Label(frame, text="Ожидаемая годовая инфляция (%):").grid(
            row=2, column=0, sticky="w", pady=6
        )
        self.inf_rate_var = tk.StringVar(value="7.5")
        ttk.Entry(frame, textvariable=self.inf_rate_var, width=25).grid(
            row=2, column=1, padx=10, pady=6
        )

        ttk.Button(
            frame,
            text="Рассчитать влияние",
            command=self._on_calculate_inflation,
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=10)

        self.inf_result_var = tk.StringVar(value="")
        ttk.Label(
            frame,
            textvariable=self.inf_result_var,
            style="Result.TLabel",
            justify="left",
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=10)

    # ---------- Обработчики ----------

    def _on_calculate_credit(self) -> None:
        """Обработчик расчета кредита с перехватом исключений."""
        try:
            amount = InputValidator.parse_float(
                self.credit_amount_var.get(),
                "Сумма кредита",
                min_val=1.0,
            )
            months = InputValidator.parse_int(
                self.credit_months_var.get(),
                "Срок кредита",
                min_val=1,
                max_val=600,
            )
            rate = InputValidator.parse_float(
                self.credit_rate_var.get(),
                "Годовая ставка",
                min_val=0.0,
                max_val=1000.0,
            )

            if self.credit_type_var.get() == "annuity":
                payment, total, overpay, schedule = (
                    FinanceLogic.calculate_annuity_credit(amount, months, rate)
                )
                payment_str = f"{payment:.2f} руб."
            else:
                first_payment, total, overpay, schedule = (
                    FinanceLogic.calculate_diff_credit(amount, months, rate)
                )
                last_payment = schedule[-1][1]
                payment_str = (
                    f"{first_payment:.2f} ... {last_payment:.2f} руб."
                )

            summary = (
                f"Ежемесячный платеж: {payment_str}\n"
                f"Общая сумма выплат: {total:.2f} руб.\n"
                f"Переплата по процентам: {overpay:.2f} руб."
            )
            self.credit_summary_var.set(summary)
            self.last_report_text = f"ОТЧЕТ ПО КРЕДИТУ\n{summary}"

            for row in self.tree.get_children():
                self.tree.delete(row)

            for item in schedule:
                self.tree.insert(
                    "",
                    "end",
                    values=(
                        item[0],
                        f"{item[1]:.2f}",
                        f"{item[2]:.2f}",
                        f"{item[3]:.2f}",
                        f"{item[4]:.2f}",
                    ),
                )
        except ValueError as err:
            messagebox.showerror("Ошибка ввода данных", str(err))
        except OverflowError:
            messagebox.showerror(
                "Ошибка вычислений",
                "Введены слишком большие числа для расчета.",
            )
        except Exception as err:  # noqa: BLE001 — последний рубеж
            messagebox.showerror(
                "Непредвиденная ошибка", f"Детали: {err}"
            )

    def _on_calculate_deposit(self) -> None:
        """Обработчик расчета вклада с перехватом исключений."""
        try:
            initial = InputValidator.parse_float(
                self.dep_init_var.get(),
                "Начальная сумма",
                min_val=0.0,
            )
            monthly_add = InputValidator.parse_float(
                self.dep_add_var.get(),
                "Ежемесячное пополнение",
                min_val=0.0,
            )
            months = InputValidator.parse_int(
                self.dep_months_var.get(),
                "Срок размещения",
                min_val=1,
                max_val=600,
            )
            rate = InputValidator.parse_float(
                self.dep_rate_var.get(),
                "Годовая ставка",
                min_val=0.0,
                max_val=1000.0,
            )

            final_amt, invested, profit = FinanceLogic.calculate_deposit(
                initial, monthly_add, months, rate, self.dep_cap_var.get()
            )

            result = (
                f"Итоговая сумма на счете: {final_amt:.2f} руб.\n"
                f"Сумма собственных вложений: {invested:.2f} руб.\n"
                f"Начисленные проценты (доход): {profit:.2f} руб."
            )
            self.dep_result_var.set(result)
            self.last_report_text = f"ОТЧЕТ ПО ВКЛАДУ\n{result}"
        except ValueError as err:
            messagebox.showerror("Ошибка ввода данных", str(err))
        except OverflowError:
            messagebox.showerror(
                "Ошибка вычислений",
                "Слишком большие числа для расчета.",
            )
        except Exception as err:  # noqa: BLE001
            messagebox.showerror(
                "Непредвиденная ошибка", f"Детали: {err}"
            )

    def _on_calculate_inflation(self) -> None:
        """Обработчик расчета инфляции с перехватом исключений."""
        try:
            amount = InputValidator.parse_float(
                self.inf_amount_var.get(),
                "Текущая сумма",
                min_val=1.0,
            )
            years = InputValidator.parse_int(
                self.inf_years_var.get(),
                "Горизонт планирования",
                min_val=1,
                max_val=100,
            )
            rate = InputValidator.parse_float(
                self.inf_rate_var.get(),
                "Годовая инфляция",
                min_val=0.0,
                max_val=1000.0,
            )

            real_val, loss = FinanceLogic.calculate_inflation(
                amount, years, rate
            )
            result = (
                f"Реальная покупательная способность: "
                f"{real_val:.2f} руб.\n"
                f"Потеря стоимости из-за инфляции: {loss:.2f} руб."
            )
            self.inf_result_var.set(result)
            self.last_report_text = f"ОТЧЕТ ПО ИНФЛЯЦИИ\n{result}"
        except ValueError as err:
            messagebox.showerror("Ошибка ввода данных", str(err))
        except OverflowError:
            messagebox.showerror(
                "Ошибка вычислений",
                "Слишком большие числа для расчета.",
            )
        except Exception as err:  # noqa: BLE001
            messagebox.showerror(
                "Непредвиденная ошибка", f"Детали: {err}"
            )

    # ---------- Меню и служебные действия ----------

    def _open_resize_dialog(self) -> None:
        """Открывает модальное окно для ручной настройки размеров окна."""
        dialog = tk.Toplevel(self)
        dialog.title("Настройка размеров окна")
        dialog.geometry("300x160")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        ttk.Label(dialog, text="Ширина (мин. 760):").grid(
            row=0, column=0, padx=15, pady=10, sticky="w"
        )
        width_var = tk.StringVar(value=str(self.winfo_width()))
        ttk.Entry(dialog, textvariable=width_var, width=12).grid(
            row=0, column=1, padx=10, pady=10
        )

        ttk.Label(dialog, text="Высота (мин. 480):").grid(
            row=1, column=0, padx=15, pady=10, sticky="w"
        )
        height_var = tk.StringVar(value=str(self.winfo_height()))
        ttk.Entry(dialog, textvariable=height_var, width=12).grid(
            row=1, column=1, padx=10, pady=10
        )

        def apply_size() -> None:
            try:
                w = InputValidator.parse_int(
                    width_var.get(), "Ширина", min_val=760, max_val=3840
                )
                h = InputValidator.parse_int(
                    height_var.get(), "Высота", min_val=480, max_val=2160
                )
                self.geometry(f"{w}x{h}")
                dialog.destroy()
            except ValueError as err:
                messagebox.showerror(
                    "Ошибка размера", str(err), parent=dialog
                )

        ttk.Button(dialog, text="Применить", command=apply_size).grid(
            row=2, column=0, columnspan=2, pady=10
        )

    def _save_report(self) -> None:
        """Сохраняет результаты последнего расчета в текстовый файл."""
        if self.last_report_text == self.NO_DATA_TEXT:
            messagebox.showwarning(
                "Нет данных",
                "Сначала выполните хотя бы один расчет.",
            )
            return
        try:
            filepath = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[
                    ("Текстовые файлы", "*.txt"),
                    ("Все файлы", "*.*"),
                ],
                title="Сохранить отчет",
            )
            if filepath:
                with open(filepath, "w", encoding="utf-8") as file:
                    file.write(self.last_report_text)
                messagebox.showinfo("Успех", "Отчет успешно сохранен.")
        except OSError as err:
            messagebox.showerror(
                "Ошибка записи файла",
                f"Не удалось сохранить: {err}",
            )

    def _clear_all(self) -> None:
        """Сбрасывает поля ввода и очищает таблицу результатов."""
        self.credit_summary_var.set("Поля очищены.")
        self.dep_result_var.set("")
        self.inf_result_var.set("")
        self.last_report_text = self.NO_DATA_TEXT
        for row in self.tree.get_children():
            self.tree.delete(row)

    @staticmethod
    def _show_about() -> None:
        """Показывает справочную информацию о программе."""
        messagebox.showinfo(
            "О программе",
            "Финансовый калькулятор (Вариант 26)\n"
            "Лабораторная работа № 3 по Прикладному программированию.\n"
            "Функции: расчет кредитов, вкладов и инфляции.",
        )
