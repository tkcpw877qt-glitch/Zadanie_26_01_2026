import tkinter as tk
from tkinter import ttk


def setup_styles():
    """Настраивает стили для приложения"""
    style = ttk.Style()

    # Настройка темы
    style.theme_use('clam')  # Используем тему clam для более современного вида

    # Настройка стиля вкладок
    style.configure("TNotebook.Tab",
                    padding=(20, 10),
                    font=('Arial', 11, 'bold'),
                    background='#ecf0f1',
                    foreground='#2c3e50')

    style.map("TNotebook.Tab",
              background=[('selected', '#3498db'), ('active', '#5dade2')],
              foreground=[('selected', 'white'), ('active', 'white')])

    # Настройка кнопок
    style.configure("Accent.TButton",
                    background="#3498db",
                    foreground="white",
                    font=('Arial', 10, 'bold'),
                    padding=(12, 6))

    style.map("Accent.TButton",
              background=[('pressed', '#2980b9'), ('active', '#5ca8db')],
              foreground=[('pressed', 'white'), ('active', 'white')])

    # Настройка кнопок успеха
    style.configure("Success.TButton",
                    background="#2ecc71",
                    foreground="white",
                    font=('Arial', 10, 'bold'),
                    padding=(12, 6))

    style.map("Success.TButton",
              background=[('pressed', '#27ae60'), ('active', '#58d68d')],
              foreground=[('pressed', 'white'), ('active', 'white')])

    # Настройка кнопок ошибки
    style.configure("Danger.TButton",
                    background="#e74c3c",
                    foreground="white",
                    font=('Arial', 10, 'bold'),
                    padding=(12, 6))

    style.map("Danger.TButton",
              background=[('pressed', '#c0392b'), ('active', '#ec7063')],
              foreground=[('pressed', 'white'), ('active', 'white')])

    # Настройка фреймов
    style.configure("Card.TFrame",
                    background="#ffffff",
                    relief="flat",
                    borderwidth=1)

    # Настройка заголовков
    style.configure("Title.TLabel",
                    font=('Arial', 16, 'bold'),
                    foreground="#2c3e50")

    # Настройка обычных меток
    style.configure("Subtitle.TLabel",
                    font=('Arial', 10),
                    foreground="#7f8c8d")

    # Настройка заголовков вкладок
    style.configure("Header.TLabel",
                    font=('Arial', 14, 'bold'),
                    foreground="#34495e")

    # Настройка текстовых полей
    style.configure("Custom.TEntry",
                    fieldbackground="white",
                    foreground="#2c3e50")

    # Настройка текстовых полей с прокруткой
    style.configure("Custom.TCombobox",
                    fieldbackground="white",
                    foreground="#2c3e50")