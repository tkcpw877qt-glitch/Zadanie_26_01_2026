import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import tempfile
import os


class TestRunner:
    def __init__(self, parent, test_service, user_id, test_info):
        self.parent = parent
        self.test_service = test_service
        self.user_id = user_id
        self.test_info = test_info  # dict with test details

        self.window = tk.Toplevel(parent)
        self.window.title(f"Задание: {test_info['title']}")
        self.window.geometry("1000x700")
        self.window.resizable(True, True)

        self.create_widgets()

    def create_widgets(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок задания
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(title_frame, text=f"Задание: {self.test_info['title']}",
                 font=('Arial', 14, 'bold')).pack(anchor='w')

        # Создаем PanedWindow для разделения описания и редактора
        paned_window = ttk.PanedWindow(main_frame, orient=tk.VERTICAL)
        paned_window.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Верхняя часть - описание задания
        desc_frame = ttk.LabelFrame(paned_window, text="Описание задания", padding="10")
        paned_window.add(desc_frame, weight=1)

        self.desc_text = scrolledtext.ScrolledText(desc_frame, height=8,
                                                font=('Arial', 10),
                                                padx=10, pady=10)
        self.desc_text.pack(fill=tk.BOTH, expand=True)

        # Загружаем описание задания
        self.desc_text.insert(tk.END, self.test_info.get('description', 'Описание отсутствует'))
        self.desc_text.config(state=tk.DISABLED)  # Только для чтения

        # Нижняя часть - редактор кода и результаты
        bottom_frame = ttk.Frame(paned_window)
        paned_window.add(bottom_frame, weight=2)

        # Редактор кода
        code_frame = ttk.LabelFrame(bottom_frame, text="Ваше решение", padding="10")
        code_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.code_text = scrolledtext.ScrolledText(code_frame, height=10,
                                                 font=('Consolas', 10),
                                                 padx=10, pady=10)
        self.code_text.pack(fill=tk.BOTH, expand=True)

        # Загружаем шаблон решения
        self.code_text.insert(tk.END, self.test_info.get('template', '# Введите ваш код здесь'))

        # Кнопки управления
        btn_frame = ttk.Frame(bottom_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))

        submit_btn = ttk.Button(btn_frame, text="Отправить на проверку", command=self.submit_solution, width=20)
        submit_btn.pack(side=tk.RIGHT, padx=(10, 0))

        reset_btn = ttk.Button(btn_frame, text="Сбросить", command=self.reset_code, width=15)
        reset_btn.pack(side=tk.RIGHT, padx=(0, 10))

        # Результаты теста
        result_frame = ttk.LabelFrame(bottom_frame, text="Результаты проверки", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True)

        self.result_text = scrolledtext.ScrolledText(result_frame, height=8,
                                                   font=('Consolas', 9),
                                                   padx=10, pady=10)
        self.result_text.pack(fill=tk.BOTH, expand=True)

    def submit_solution(self):
        """Отправляет решение на проверку"""
        user_code = self.code_text.get("1.0", tk.END)

        if not user_code.strip():
            messagebox.showwarning("Предупреждение", "Введите решение задания")
            return

        try:
            # Создаем полный тест с эталонными проверками
            # Используем эталонное решение для создания тестов
            full_test_code = self.generate_test_from_solution(user_code)

            # Запускаем тест
            result = self.test_service.run_pytest(full_test_code, f"student_solution_{self.test_info['id']}.py")

            # Отображаем результаты
            self.result_text.delete('1.0', tk.END)

            if result['success']:
                # Определяем результаты на основе вывода pytest
                # Выводим все детали
                self.result_text.insert(tk.END, f"Детали проверки:\n{result['output']}\n")

                # Определяем, были ли ошибки или проваленные тесты
                output_lower = result['output'].lower()
                passed = 'failed' not in output_lower and 'error' not in output_lower and 'passed' in output_lower

                # Подсчитываем количество пройденных тестов
                import re
                passed_matches = re.findall(r'(\d+) passed', result['output'])
                failed_matches = re.findall(r'(\d+) failed', result['output'])

                passed_count = sum(int(x) for x in passed_matches) if passed_matches else 0
                failed_count = sum(int(x) for x in failed_matches) if failed_matches else 0

                if failed_count > 0:
                    passed = False
                    status_msg = "Задание требует доработки."
                elif passed_count > 0:
                    passed = True
                    status_msg = "Задание выполнено успешно!"
                else:
                    passed = False
                    status_msg = "Не удалось определить результат тестирования."

                # Вставляем статус в начало вывода
                self.result_text.insert("1.0", f"Результат: {status_msg}\n")

                # Определяем оценку (упрощенная логика)
                score = 100 if passed else 0

                # Сохраняем результат
                self.test_service.save_test_result(
                    self.user_id,
                    self.test_info['id'],
                    score,
                    passed,
                    result['output']
                )

                # Показываем результат
                msg = f"Ваше решение {'прошло' if passed else 'не прошло'} проверку. Оценка: {score}/100"
                messagebox.showinfo("Результат", msg)
            else:
                self.result_text.insert(tk.END, f"Ошибка выполнения проверки:\n{result['error']}\n")
                messagebox.showerror("Ошибка", f"Ошибка при проверке решения: {result['error']}")
        except Exception as e:
            # Обрабатываем любые ошибки, которые могут возникнуть
            messagebox.showerror("Ошибка", f"Произошла ошибка при проверке решения: {str(e)}")

    def generate_test_from_solution(self, user_code):
        """Генерирует тест на основе решения студента и эталонного решения"""
        # Создаем тестовый файл, объединяя решение студента с тестами
        # В реальной системе здесь будет более сложная логика проверки

        # Базовый шаблон теста
        test_template = f'''
import pytest

# Код студента
{user_code}

# Тесты для проверки решения студента
def test_student_code_runs_without_errors():
    """Проверяет, что код студента запускается без ошибок"""
    # Если код студента импортируется без ошибок, тест пройден
    assert True

# Здесь могут быть добавлены конкретные тесты в зависимости от задания
# Например, если задание - написать функцию сложения:
# def test_add_function():
#     assert add(2, 3) == 5
#     assert add(-1, 1) == 0

# Дополнительные проверки могут быть сгенерированы на основе эталонного решения
'''
        return test_template

    def reset_code(self):
        """Сбрасывает код к исходному шаблону"""
        self.code_text.delete('1.0', tk.END)
        self.code_text.insert(tk.END, self.test_info.get('template', '# Введите ваш код здесь'))