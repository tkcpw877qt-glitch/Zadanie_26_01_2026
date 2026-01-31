import tkinter as tk
from tkinter import ttk, messagebox


class LoginWindow:
    def __init__(self, parent, user_service, callback):
        self.parent = parent
        self.user_service = user_service
        self.callback = callback

        self.window = tk.Toplevel(parent)
        self.window.title("Вход в систему")
        self.window.geometry("450x350")
        self.window.resizable(False, False)

        # Центрируем окно на экране родителя
        self.center_window()

        self.create_widgets()

    def center_window(self):
        """Центрирует окно на экране"""
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (self.window.winfo_width() // 2)
        y = (self.window.winfo_screenheight() // 2) - (self.window.winfo_height() // 2)
        self.window.geometry(f"+{x}+{y}")

    def create_widgets(self):

        # Главный фрейм с увеличенными отступами
        frame = ttk.Frame(self.window, padding="40")
        frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(frame, text="Вход в систему", font=('Arial', 18, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 30))

        # Поля ввода
        ttk.Label(frame, text="Имя пользователя:", font=('Arial', 10)).grid(row=1, column=0, sticky='w', padx=(0, 10), pady=10)
        self.username_entry = ttk.Entry(frame, width=30, font=('Arial', 10))
        self.username_entry.grid(row=1, column=1, padx=(10, 0), pady=10)

        ttk.Label(frame, text="Пароль:", font=('Arial', 10)).grid(row=2, column=0, sticky='w', padx=(0, 10), pady=10)
        self.password_entry = ttk.Entry(frame, width=30, show="*", font=('Arial', 10))
        self.password_entry.grid(row=2, column=1, padx=(10, 0), pady=10)

        # Кнопки
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=30)

        login_button = ttk.Button(button_frame, text="Войти", command=self.login, width=20)
        login_button.pack(side=tk.LEFT, padx=(0, 10))

        register_button = ttk.Button(button_frame, text="Регистрация", command=self.show_registration_form, width=20)
        register_button.pack(side=tk.LEFT)

        # Фокус на первое поле ввода
        self.username_entry.focus()

    def login(self):

        username = self.username_entry.get()
        password = self.password_entry.get()


        if not username:
            messagebox.showerror("Ошибка", "Введите имя пользователя")
            return

        success, message = self.user_service.login(username, password)

        if success:
            self.window.destroy()
            self.callback()
        else:

            messagebox.showerror("Ошибка", message)

    def show_registration_form(self):
        """Открывает форму регистрации"""
        self.window.destroy()
        from gui.registration_window import RegistrationWindow
        RegistrationWindow(self.parent, self.user_service, self.callback)