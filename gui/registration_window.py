import tkinter as tk
from tkinter import ttk, messagebox


class RegistrationWindow:
    def __init__(self, parent, user_service, callback):
        self.parent = parent
        self.user_service = user_service
        self.callback = callback

        self.window = tk.Toplevel(parent)
        self.window.title("Регистрация пользователя")
        self.window.geometry("500x400")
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
        title_label = ttk.Label(frame, text="Регистрация пользователя", font=('Arial', 18, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 30))

        # Поля ввода
        ttk.Label(frame, text="Имя пользователя:", font=('Arial', 10)).grid(row=1, column=0, sticky='w', padx=(0, 10), pady=10)
        self.username_entry = ttk.Entry(frame, width=30, font=('Arial', 10))
        self.username_entry.grid(row=1, column=1, padx=(10, 0), pady=10)

        ttk.Label(frame, text="Email:", font=('Arial', 10)).grid(row=2, column=0, sticky='w', padx=(0, 10), pady=10)
        self.email_entry = ttk.Entry(frame, width=30, font=('Arial', 10))
        self.email_entry.grid(row=2, column=1, padx=(10, 0), pady=10)

        ttk.Label(frame, text="Пароль:", font=('Arial', 10)).grid(row=3, column=0, sticky='w', padx=(0, 10), pady=10)
        self.password_entry = ttk.Entry(frame, width=30, show="*", font=('Arial', 10))
        self.password_entry.grid(row=3, column=1, padx=(10, 0), pady=10)

        ttk.Label(frame, text="Подтверждение пароля:", font=('Arial', 10)).grid(row=4, column=0, sticky='w', padx=(0, 10), pady=10)
        self.confirm_password_entry = ttk.Entry(frame, width=30, show="*", font=('Arial', 10))
        self.confirm_password_entry.grid(row=4, column=1, padx=(10, 0), pady=10)

        # Выбор роли
        ttk.Label(frame, text="Роль:", font=('Arial', 10)).grid(row=5, column=0, sticky='w', padx=(0, 10), pady=10)
        self.role_var = tk.StringVar(value="student")
        role_frame = ttk.Frame(frame)
        role_frame.grid(row=5, column=1, padx=(10, 0), pady=10, sticky='w')
        
        student_radio = ttk.Radiobutton(role_frame, text="Студент", variable=self.role_var, value="student")
        teacher_radio = ttk.Radiobutton(role_frame, text="Преподаватель", variable=self.role_var, value="teacher")
        student_radio.pack(side=tk.LEFT, padx=(0, 10))
        teacher_radio.pack(side=tk.LEFT)

        # Кнопки
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=30)

        register_btn = ttk.Button(button_frame, text="Зарегистрироваться", command=self.register, width=20)
        register_btn.pack(side=tk.LEFT, padx=(0, 10))

        back_btn = ttk.Button(button_frame, text="Назад", command=self.go_back, width=20)
        back_btn.pack(side=tk.LEFT)

        # Фокус на первое поле ввода
        self.username_entry.focus()

    def register(self):
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        role = self.role_var.get()

        if not username:
            messagebox.showerror("Ошибка", "Введите имя пользователя")
            return

        if not email:
            messagebox.showerror("Ошибка", "Введите email")
            return

        if not password:
            messagebox.showerror("Ошибка", "Введите пароль")
            return

        if password != confirm_password:
            messagebox.showerror("Ошибка", "Пароли не совпадают")
            return

        if len(password) < 6:
            messagebox.showerror("Ошибка", "Пароль должен быть не менее 6 символов")
            return

        success, message = self.user_service.register_user(username, password, email, role)

        if success:
            messagebox.showinfo("Успех", message)
            self.window.destroy()
            self.callback()
        else:
            messagebox.showerror("Ошибка", message)

    def go_back(self):
        """Возвращается к окну входа"""
        self.window.destroy()
        from gui.login_window import LoginWindow
        LoginWindow(self.parent, self.user_service, self.callback)