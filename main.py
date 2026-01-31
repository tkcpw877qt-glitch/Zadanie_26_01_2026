import tkinter as tk
from tkinter import ttk
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.connection import DatabaseConnection
from services.user_service import UserService
from services.test_service import TestService
from gui.login_window import LoginWindow
from gui.admin_panel import AdminPanel
from gui.student_panel import StudentPanel
from gui.styles import setup_styles


class MainApplication:
    def __init__(self, root):
        self.root = root
        self.root.title("Test Manager")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f8f9fa")

        # Применяем стили
        setup_styles()

        self.db = DatabaseConnection()
        config = self.db.load_config()
        if config:
            self.db.connect(config['host'], config['database'], config['user'], config['password'], config['port'])
        else:
            print("Не удалось загрузить конфигурацию базы данных")

        self.user_service = UserService(self.db)
        self.test_service = TestService(self.db)

        self.setup_ui()

    def setup_ui(self):

        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выход", command=self.root.quit)

        account_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Аккаунт", menu=account_menu)
        account_menu.add_command(label="Выйти", command=self.logout)

        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.show_welcome_screen()

    def show_welcome_screen(self):
        self.clear_main_frame()

        # Стилизованный фрейм для главного экрана
        frame = ttk.Frame(self.main_frame)
        frame.pack(fill=tk.BOTH, expand=True)

        # Фоновый стиль для главного экрана
        canvas = tk.Canvas(frame, bg="#f8f9fa", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)

        # Внутренний фрейм с контентом
        content_frame = ttk.Frame(canvas, padding="60")
        content_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Заголовок
        title_label = ttk.Label(content_frame, text="Test Manager",
                                font=('Arial', 28, 'bold'), foreground="#2c3e50")
        title_label.pack(pady=(0, 10))

        subtitle_label = ttk.Label(content_frame, text="Система автоматизированного тестирования",
                                   font=('Arial', 14), foreground="#7f8c8d")
        subtitle_label.pack(pady=(0, 30))

        # Описание системы
        desc_label = ttk.Label(content_frame,
                               text="Платформа для создания, проведения и оценки тестов\nс использованием фреймворка Pytest",
                               font=('Arial', 12), foreground="#34495e", justify=tk.CENTER)
        desc_label.pack(pady=(0, 40))

        # Фрейм для кнопок
        button_frame = ttk.Frame(content_frame)
        button_frame.pack(pady=20)

        # Стилизованные кнопки
        login_btn = ttk.Button(button_frame, text="Вход в систему", width=20, command=self.show_login)
        login_btn.pack(pady=10)

    def show_login(self):
        LoginWindow(self.root, self.user_service, self.on_login_success)

    def show_register(self):
        from gui.registration_window import RegistrationWindow
        RegistrationWindow(self.root, self.user_service, lambda: None)

    def on_login_success(self):
        role = self.user_service.get_user_role()

        # Очищаем главное окно
        self.clear_main_frame()

        # Создаем панель в главном окне
        if role == 'admin' or role == 'teacher':
            AdminPanel(self.main_frame, self.db, self.user_service.current_user)
        else:
            StudentPanel(self.main_frame, self.test_service,
                         self.user_service.current_user['id'])

    def clear_main_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def logout(self):
        """Выход из аккаунта и возврат на главный экран"""
        try:
            # Очищаем информацию о текущем пользователе
            self.user_service.current_user = None

            # Закрываем все открытые окна/панели
            self.clear_main_frame()

            # Показываем главный экран
            self.show_welcome_screen()
        except Exception as e:
            print(f"Ошибка при выходе из аккаунта: {e}")
            # Восстанавливаем главное окно на случай, если что-то пошло не так
            self.clear_main_frame()
            self.show_welcome_screen()


if __name__ == "__main__":
    root = tk.Tk()
    app = MainApplication(root)
    root.mainloop()