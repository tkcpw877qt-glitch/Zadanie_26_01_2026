import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import pandas as pd
from tkinter import filedialog


class AdminPanel:
    def __init__(self, parent, db_connection, current_user=None):
        self.parent = parent
        self.db = db_connection
        self.current_user = current_user

        self.create_widgets()

    def create_widgets(self):

        # Создаем стиль для вкладок
        style = ttk.Style()
        style.configure("TNotebook.Tab", padding=(20, 10), font=('Arial', 10))

        self.notebook = ttk.Notebook(self.parent)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.users_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.users_tab, text="Пользователи")
        self.create_users_tab()

        self.tests_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.tests_tab, text="Тесты")
        self.create_tests_tab()

        self.logs_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.logs_tab, text="Логи")
        self.create_logs_tab()

        self.import_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.import_tab, text="Импорт/Экспорт")
        self.create_import_tab()

    def create_users_tab(self):

        frame = ttk.Frame(self.users_tab)
        frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Заголовок
        header_frame = ttk.Frame(frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(header_frame, text="Список пользователей",
                 font=('Arial', 12, 'bold')).pack(side=tk.LEFT)

        # Кнопки управления
        button_frame = ttk.Frame(header_frame)
        button_frame.pack(side=tk.RIGHT)

        refresh_btn = ttk.Button(button_frame, text="Обновить", width=12,
                   command=self.load_users_data)
        refresh_btn.pack(side=tk.LEFT, padx=5)

        delete_btn = ttk.Button(button_frame, text="Удалить", width=12,
                   command=self.delete_user)
        delete_btn.pack(side=tk.LEFT, padx=5)

        # Таблица пользователей с прокруткой
        tree_frame = ttk.Frame(frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("ID", "Имя", "Email", "Роль")
        self.users_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)

        # Настройка заголовков
        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=120, anchor="center")

        self.load_users_data()

        # Добавляем прокрутку
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.users_tree.yview)
        self.users_tree.configure(yscroll=scrollbar.set)

        self.users_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def load_users_data(self):

        query = "SELECT id, username, email, role FROM users"
        users = self.db.execute_query(query, fetch=True)

        for user in users:
            self.users_tree.insert('', tk.END, values=user)

    def create_tests_tab(self):

        frame = ttk.Frame(self.tests_tab)
        frame.pack(fill=tk.BOTH, expand=True)

        # Создаем разделение на две части: список тестов и редактор
        paned_window = ttk.PanedWindow(frame, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Левая часть - список тестов
        left_frame = ttk.Frame(paned_window)
        paned_window.add(left_frame, weight=1)

        # Заголовок и кнопки управления
        top_frame = ttk.Frame(left_frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))

        # Заголовок списка тестов
        ttk.Label(top_frame, text="Список тестов", font=('Arial', 12, 'bold')).pack(side=tk.LEFT, anchor='w')

        # Кнопки управления
        btn_frame_left = ttk.Frame(top_frame)
        btn_frame_left.pack(side=tk.RIGHT)

        refresh_btn = ttk.Button(btn_frame_left, text="Обновить", command=self.load_tests_data, width=12)
        refresh_btn.pack(side=tk.LEFT, padx=2)

        delete_btn = ttk.Button(btn_frame_left, text="Удалить", command=self.delete_test, width=12)
        delete_btn.pack(side=tk.LEFT, padx=2)

        # Таблица тестов с прокруткой
        tree_frame = ttk.Frame(left_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("ID", "Название", "Категория", "Сложность", "Макс. балл")
        self.tests_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)

        # Настройка заголовков
        for col in columns:
            self.tests_tree.heading(col, text=col)
            self.tests_tree.column(col, width=100, anchor="center")

        # Загружаем тесты
        self.load_tests_data()

        # Добавляем прокрутку
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tests_tree.yview)
        self.tests_tree.configure(yscroll=scrollbar.set)

        self.tests_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Правая часть - редактор теста
        right_frame = ttk.Frame(paned_window)
        paned_window.add(right_frame, weight=2)

        editor_frame = ttk.LabelFrame(right_frame, text="Редактор теста", padding="15")
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Название теста
        title_frame = ttk.Frame(editor_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(title_frame, text="Название теста:", font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 5))
        self.test_title = ttk.Entry(title_frame, width=50, font=('Arial', 10))
        self.test_title.pack(fill=tk.X)

        # Категория и сложность
        options_frame = ttk.Frame(editor_frame)
        options_frame.pack(fill=tk.X, pady=(0, 10))

        # Категория
        category_frame = ttk.Frame(options_frame)
        category_frame.pack(side=tk.LEFT, padx=(0, 20))
        ttk.Label(category_frame, text="Категория:", font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 2))
        self.test_category = ttk.Combobox(category_frame, values=["Python Basics", "Data Structures", "Algorithms", "Web Development", "Database"], width=20, font=('Arial', 10))
        self.test_category.pack()
        self.test_category.set("Python Basics")

        # Сложность
        difficulty_frame = ttk.Frame(options_frame)
        difficulty_frame.pack(side=tk.LEFT)
        ttk.Label(difficulty_frame, text="Сложность:", font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 2))
        self.test_difficulty = ttk.Combobox(difficulty_frame, values=["easy", "medium", "hard"], width=15, font=('Arial', 10))
        self.test_difficulty.pack()
        self.test_difficulty.set("medium")

        # Максимальный балл
        score_frame = ttk.Frame(options_frame)
        score_frame.pack(side=tk.LEFT, padx=(20, 0))
        ttk.Label(score_frame, text="Макс. балл:", font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 2))
        self.test_max_score = ttk.Entry(score_frame, width=10, font=('Arial', 10))
        self.test_max_score.pack()
        self.test_max_score.insert(0, "100")

        # Описание задачи
        desc_frame = ttk.LabelFrame(editor_frame, text="Описание задачи", padding="5")
        desc_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.task_description = scrolledtext.ScrolledText(desc_frame, height=6, wrap=tk.WORD,
                                                         font=('Arial', 10),
                                                         padx=5, pady=5)
        self.task_description.pack(fill=tk.BOTH, expand=True)

        # Шаблон решения
        template_frame = ttk.LabelFrame(editor_frame, text="Шаблон решения", padding="5")
        template_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.test_template = scrolledtext.ScrolledText(template_frame, height=8, wrap=tk.WORD,
                                                      font=('Consolas', 10),
                                                      padx=5, pady=5)
        self.test_template.pack(fill=tk.BOTH, expand=True)

        # Эталонное решение
        solution_frame = ttk.LabelFrame(editor_frame, text="Эталонное решение", padding="5")
        solution_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.sample_solution = scrolledtext.ScrolledText(solution_frame, height=8, wrap=tk.WORD,
                                                        font=('Consolas', 10),
                                                        padx=5, pady=5)
        self.sample_solution.pack(fill=tk.BOTH, expand=True)

        # Кнопки сохранения
        btn_frame_right = ttk.Frame(editor_frame)
        btn_frame_right.pack(fill=tk.X, pady=5)

        save_btn = ttk.Button(btn_frame_right, text="Сохранить тест", command=self.save_test, width=15)
        save_btn.pack(side=tk.RIGHT, padx=2)

        clear_btn = ttk.Button(btn_frame_right, text="Очистить", command=self.clear_test_fields, width=15)
        clear_btn.pack(side=tk.RIGHT, padx=2)

        # Привязываем событие выбора строки в таблице
        self.tests_tree.bind("<<TreeviewSelect>>", self.on_test_select)

    def show_context_menu(self, event):
        """Показывает контекстное меню с возможностью вставки"""
        context_menu = tk.Menu(self.test_code, tearoff=0)
        context_menu.add_command(label="Вставить", command=self.paste_text)
        context_menu.add_command(label="Очистить", command=self.clear_text)
        context_menu.post(event.x_root, event.y_root)

    def paste_text(self):
        """Вставка текста из буфера обмена"""
        try:
            self.test_code.insert(tk.INSERT, self.test_code.clipboard_get())
        except tk.TclError:
            pass  # Если буфер обмена пуст

    def clear_text(self):
        """Очистка текстового поля"""
        self.test_code.delete(1.0, tk.END)

    def create_logs_tab(self):

        frame = ttk.Frame(self.logs_tab)
        frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Заголовок
        header_frame = ttk.Frame(frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(header_frame, text="Логи системы",
                 font=('Arial', 12, 'bold')).pack(side=tk.LEFT)

        # Текстовое поле с логами
        logs_frame = ttk.Frame(frame)
        logs_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        self.logs_text = scrolledtext.ScrolledText(logs_frame, height=20,
                                                 font=('Consolas', 9),
                                                 padx=10, pady=10)
        self.logs_text.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        # Прокрутка
        logs_scrollbar = ttk.Scrollbar(logs_frame, orient=tk.VERTICAL, command=self.logs_text.yview)
        logs_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.logs_text.configure(yscrollcommand=logs_scrollbar.set)

        # Кнопка загрузки
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)

        load_btn = ttk.Button(btn_frame, text="Загрузить логи",
                   command=self.load_logs, width=20)
        load_btn.pack(side=tk.RIGHT)

    def load_logs(self):

        # Используем существующую таблицу logs вместо system_logs
        query = "SELECT * FROM logs ORDER BY timestamp DESC LIMIT 100"
        logs = self.db.execute_query(query, fetch=True)

        self.logs_text.delete('1.0', tk.END)

        if logs:
            for log in logs:
                self.logs_text.insert(tk.END, f"{log}\n")
        else:
            self.logs_text.insert(tk.END, "Логи отсутствуют\n")

    def create_import_tab(self):

        frame = ttk.Frame(self.import_tab)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Заголовок импорта
        import_header = ttk.Label(frame, text="Импорт данных из Excel",
                  font=('Arial', 12, 'bold'))
        import_header.pack(pady=(0, 20))

        # Кнопка выбора файла
        select_file_frame = ttk.Frame(frame)
        select_file_frame.pack(pady=10)

        select_btn = ttk.Button(select_file_frame, text="Выбрать файл Excel",
                   command=self.import_excel, width=25)
        select_btn.pack()

        # Статус импорта
        self.import_status = ttk.Label(frame, text="", foreground="blue")
        self.import_status.pack(pady=10)

        # Разделитель
        ttk.Separator(frame, orient='horizontal').pack(fill=tk.X, pady=30)

        # Заголовок экспорта
        export_header = ttk.Label(frame, text="Экспорт данных в Excel",
                  font=('Arial', 12, 'bold'))
        export_header.pack(pady=(20, 10))

        # Кнопка экспорта
        export_btn_frame = ttk.Frame(frame)
        export_btn_frame.pack(pady=10)

        export_btn = ttk.Button(export_btn_frame, text="Экспортировать результаты",
                   command=self.export_results, width=25)
        export_btn.pack()

    def import_excel(self):

        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls")]
        )

        if not file_path:
            return

        try:

            df = pd.read_excel(file_path)


            for index, row in df.iterrows():
                query = "INSERT INTO imported_data VALUES (%s, %s, %s)"
                self.db.execute_query(query, tuple(row))

            self.import_status.config(text="Импорт завершен успешно")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка импорта: {e}")

    def delete_user(self):

        selection = self.users_tree.selection()
        if not selection:
            return

        item = self.users_tree.item(selection[0])
        user_id = item['values'][0]

        query = "DELETE FROM users WHERE id = %s"
        self.db.execute_query(query, (user_id,))

    def load_tests_data(self):
        """Загружает список тестов из базы данных"""
        # Очищаем текущие данные
        for item in self.tests_tree.get_children():
            self.tests_tree.delete(item)

        try:
            query = "SELECT id, title, category, difficulty, max_score FROM tests"
            tests = self.db.execute_query(query, fetch=True)

            for test in tests:
                self.tests_tree.insert('', tk.END, values=test)
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Ошибка", f"Ошибка загрузки тестов: {str(e)}")

    def on_test_select(self, event):
        """Обработка выбора теста в таблице"""
        selection = self.tests_tree.selection()
        if selection:
            item = self.tests_tree.item(selection[0])
            test_id = item['values'][0]
            self.load_test_details(test_id)

    def load_test_details(self, test_id):
        """Загружает детали выбранного теста"""
        try:
            query = """
                SELECT title, category, difficulty, max_score, task_description, test_template, sample_solution
                FROM tests WHERE id = %s
            """
            result = self.db.execute_query(query, (test_id,), fetch=True)

            if result:
                test_data = result[0]

                # Заполняем поля формы
                self.test_title.delete(0, tk.END)
                self.test_title.insert(0, test_data[0])

                self.test_category.set(test_data[1] if test_data[1] else "Python Basics")

                self.test_difficulty.set(test_data[2] if test_data[2] else "medium")

                self.test_max_score.delete(0, tk.END)
                self.test_max_score.insert(0, str(test_data[3]) if test_data[3] else "100")

                self.task_description.delete("1.0", tk.END)
                self.task_description.insert("1.0", test_data[4] if test_data[4] else "")

                self.test_template.delete("1.0", tk.END)
                self.test_template.insert("1.0", test_data[5] if test_data[5] else "")

                self.sample_solution.delete("1.0", tk.END)
                self.sample_solution.insert("1.0", test_data[6] if test_data[6] else "")

                # Сохраняем ID выбранного теста для возможного обновления
                self.selected_test_id = test_id
            else:
                from tkinter import messagebox
                messagebox.showwarning("Предупреждение", "Тест не найден")
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Ошибка", f"Ошибка загрузки деталей теста: {str(e)}")

    def save_test(self):
        """Сохранение нового или обновление существующего теста в базу данных"""
        from tkinter import messagebox

        title = self.test_title.get().strip()
        category = self.test_category.get()
        difficulty = self.test_difficulty.get()
        max_score_str = self.test_max_score.get().strip()
        task_desc = self.task_description.get("1.0", tk.END).strip()
        template = self.test_template.get("1.0", tk.END).strip()
        solution = self.sample_solution.get("1.0", tk.END).strip()

        if not title:
            messagebox.showerror("Ошибка", "Введите название теста")
            return

        # Проверяем максимальный балл
        try:
            max_score = int(max_score_str) if max_score_str else 100
        except ValueError:
            messagebox.showerror("Ошибка", "Максимальный балл должен быть числом")
            return

        # Используем ID текущего пользователя, если он доступен
        created_by = 1  # ID по умолчанию
        if hasattr(self, 'current_user') and self.current_user:
            if isinstance(self.current_user, dict) and 'id' in self.current_user:
                created_by = self.current_user['id']
            elif hasattr(self.current_user, 'get') and self.current_user.get('id'):
                created_by = self.current_user.get('id')

        # Определяем, создаем новый тест или обновляем существующий
        if hasattr(self, 'selected_test_id') and self.selected_test_id:
            # Обновляем существующий тест
            query = """
                UPDATE tests
                SET title=%s, category=%s, difficulty=%s, max_score=%s,
                    task_description=%s, test_template=%s, sample_solution=%s, created_by=%s
                WHERE id = %s
            """
            params = (title, category, difficulty, max_score, task_desc, template, solution, created_by, self.selected_test_id)
        else:
            # Создаем новый тест - получаем следующий ID
            next_id_query = "SELECT COALESCE(MAX(id), 0) + 1 FROM tests"
            result = self.db.execute_query(next_id_query, fetch=True)
            next_id = result[0][0] if result else 1

            # Создаем новый тест с явным указанием ID
            query = """
                INSERT INTO tests (id, title, category, difficulty, max_score, created_by, task_description, test_template, sample_solution)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            params = (next_id, title, category, difficulty, max_score, created_by, task_desc, template, solution)

        try:
            result = self.db.execute_query(query, params)
            if result:
                messagebox.showinfo("Успех", "Тест успешно сохранен")
                # Обновляем список тестов
                self.load_tests_data()
                # Очищаем поля после сохранения
                self.clear_test_fields()
            else:
                messagebox.showerror("Ошибка", "Не удалось сохранить тест")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при сохранении теста: {str(e)}")

    def clear_test_fields(self):
        """Очищает поля формы теста"""
        self.test_title.delete(0, tk.END)
        self.test_category.set("Python Basics")
        self.test_difficulty.set("medium")
        self.test_max_score.delete(0, tk.END)
        self.test_max_score.insert(0, "100")
        self.task_description.delete("1.0", tk.END)
        self.test_template.delete("1.0", tk.END)
        self.sample_solution.delete("1.0", tk.END)
        # Сбрасываем ID выбранного теста
        if hasattr(self, 'selected_test_id'):
            delattr(self, 'selected_test_id')

    def delete_test(self):
        """Удаляет выбранный тест"""
        from tkinter import messagebox

        selection = self.tests_tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите тест для удаления")
            return

        item = self.tests_tree.item(selection[0])
        test_id = item['values'][0]
        test_name = item['values'][1]

        if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить тест '{test_name}'?"):
            try:
                query = "DELETE FROM tests WHERE id = %s"
                result = self.db.execute_query(query, (test_id,))

                if result:
                    messagebox.showinfo("Успех", "Тест успешно удален")
                    # Обновляем список тестов
                    self.load_tests_data()
                    # Очищаем поля формы
                    self.clear_test_fields()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить тест")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при удалении теста: {str(e)}")

    def export_results(self):
        """Заглушка для экспорта результатов"""
        from tkinter import messagebox
        messagebox.showinfo("Информация", "Функция экспорта результатов в разработке")
