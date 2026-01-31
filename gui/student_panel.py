import tkinter as tk
from tkinter import ttk


class StudentPanel:
    def __init__(self, parent, test_service, user_id):
        self.parent = parent
        self.test_service = test_service
        self.user_id = user_id

        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self.parent)
        frame.pack(fill=tk.BOTH, expand=True)

        # Настройка стиля вкладок
        style = ttk.Style()
        style.configure("TNotebook.Tab", padding=(20, 10), font=('Arial', 10))

        self.notebook = ttk.Notebook(frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.tests_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.tests_tab, text="Доступные тесты")
        self.create_tests_list()

        self.results_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.results_tab, text="Мои результаты")
        self.create_results_view()

    def create_tests_list(self):
        frame = ttk.Frame(self.tests_tab)
        frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Заголовок
        header_frame = ttk.Frame(frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(header_frame, text="Доступные задания",
                 font=('Arial', 12, 'bold')).pack(side=tk.LEFT)

        # Таблица тестов с прокруткой
        tree_frame = ttk.Frame(frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        columns = ("#", "Название", "Категория", "Сложность", "Макс. балл")
        self.tests_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)

        # Настройка заголовков
        self.tests_tree.heading("#", text="#")
        self.tests_tree.column("#", width=50, anchor="center")

        self.tests_tree.heading("Название", text="Название")
        self.tests_tree.column("Название", width=200, anchor="center")

        self.tests_tree.heading("Категория", text="Категория")
        self.tests_tree.column("Категория", width=120, anchor="center")

        self.tests_tree.heading("Сложность", text="Сложность")
        self.tests_tree.column("Сложность", width=100, anchor="center")

        self.tests_tree.heading("Макс. балл", text="Макс. балл")
        self.tests_tree.column("Макс. балл", width=100, anchor="center")

        # Загружаем тесты
        self.load_available_tests()

        # Добавляем прокрутку
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tests_tree.yview)
        self.tests_tree.configure(yscroll=scrollbar.set)

        self.tests_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопка начала теста
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)

        start_btn = ttk.Button(btn_frame, text="Начать задание", width=20, command=self.start_selected_test)
        start_btn.pack(side=tk.RIGHT)

    def load_available_tests(self):
        """Загружает список доступных тестов из базы данных"""
        try:
            query = "SELECT id, title, category, difficulty, max_score FROM tests"
            tests = self.test_service.db.execute_query(query, fetch=True)

            # Очищаем предыдущие данные
            for item in self.tests_tree.get_children():
                self.tests_tree.delete(item)

            # Добавляем тесты с нумерацией
            for idx, test in enumerate(tests, start=1):
                self.tests_tree.insert('', tk.END, values=(idx, test[1], test[2], test[3], test[4]))
        except Exception as e:
            print(f"Ошибка загрузки тестов: {e}")

    def start_selected_test(self):
        """Запускает выбранный тест"""
        selected_item = self.tests_tree.selection()
        if not selected_item:
            from tkinter import messagebox
            messagebox.showwarning("Предупреждение", "Выберите задание для начала")
            return

        # Получаем информацию о выбранном тесте
        item = self.tests_tree.item(selected_item)
        test_id = item['values'][0]

        # Загружаем полную информацию о тесте
        try:
            query = """
                SELECT id, title, task_description, test_template, sample_solution
                FROM tests WHERE id = %s
            """
            result = self.test_service.db.execute_query(query, (test_id,), fetch=True)

            if result:
                test_data = result[0]
                test_info = {
                    'id': test_data[0],
                    'title': test_data[1],
                    'description': test_data[2],
                    'template': test_data[3] or "# Введите ваш код здесь",
                    'solution': test_data[4]
                }

                # Открываем окно выполнения задания
                from gui.test_runner import TestRunner
                TestRunner(self.parent, self.test_service, self.user_id, test_info)
            else:
                from tkinter import messagebox
                messagebox.showerror("Ошибка", "Задание не найдено")
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Ошибка", f"Ошибка загрузки задания: {str(e)}")

    def create_results_view(self):

        frame = ttk.Frame(self.results_tab)
        frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Заголовок
        header_frame = ttk.Frame(frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(header_frame, text="Мои результаты",
                 font=('Arial', 12, 'bold')).pack(side=tk.LEFT)

        # Кнопка обновления
        refresh_btn = ttk.Button(header_frame, text="Обновить", command=self.load_my_results, width=12)
        refresh_btn.pack(side=tk.RIGHT)

        # Таблица результатов с прокруткой
        tree_frame = ttk.Frame(frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        columns = ("#", "Тест", "Оценка", "Статус", "Дата")
        self.results_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)

        # Настройка заголовков
        self.results_tree.heading("#", text="#")
        self.results_tree.column("#", width=50, anchor="center")

        self.results_tree.heading("Тест", text="Тест")
        self.results_tree.column("Тест", width=200, anchor="center")

        self.results_tree.heading("Оценка", text="Оценка")
        self.results_tree.column("Оценка", width=100, anchor="center")

        self.results_tree.heading("Статус", text="Статус")
        self.results_tree.column("Статус", width=100, anchor="center")

        self.results_tree.heading("Дата", text="Дата")
        self.results_tree.column("Дата", width=150, anchor="center")

        # Загружаем результаты
        self.load_my_results()

        # Добавляем прокрутку
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscroll=scrollbar.set)

        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def load_my_results(self):
        """Загружает результаты текущего студента"""
        # Очищаем текущие данные
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        try:
            # Запрос для получения результатов текущего пользователя
            query = """
                SELECT r.id, t.title, r.score, r.passed, r.executed_at
                FROM results r
                JOIN tests t ON r.test_id = t.id
                WHERE r.student_id = %s
                ORDER BY r.executed_at DESC
            """
            results = self.test_service.db.execute_query(query, (self.user_id,), fetch=True)

            for idx, result in enumerate(results, start=1):
                # Преобразуем статус для отображения
                status = "Пройден" if result[3] else "Не пройден"
                # Форматируем дату для лучшего отображения
                date_str = str(result[4]) if result[4] else ""
                # Добавляем результат в таблицу
                self.results_tree.insert('', tk.END, values=(idx, result[1], result[2], status, date_str))
        except Exception as e:
            print(f"Ошибка загрузки результатов: {e}")