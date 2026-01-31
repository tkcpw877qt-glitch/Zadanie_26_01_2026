#!/bin/bash
# Скрипт для запуска комплексного тестирования системы Test Manager

echo "==========================================="
echo "ЗАПУСК КОМПЛЕКСНОГО ТЕСТИРОВАНИЯ СИСТЕМЫ"
echo "==========================================="
echo "Время запуска: $(date)"
echo ""

# Проверяем, что мы в правильной директории
if [ ! -f "comprehensive_test.py" ]; then
    echo "Ошибка: Файл comprehensive_test.py не найден в текущей директории"
    echo "Пожалуйста, перейдите в директорию /Users/mihail/Desktop/Zadanie_26_01_2026"
    exit 1
fi

# Запускаем тест
echo "Запускаем комплексное тестирование..."
echo ""

PYTHONPATH=/Users/mihail/Desktop/Zadanie_26_01_2026 .venv_new/bin/python comprehensive_test.py

TEST_RESULT=$?

echo ""
echo "==========================================="
if [ $TEST_RESULT -eq 0 ]; then
    echo "ТЕСТИРОВАНИЕ ЗАВЕРШЕНО УСПЕШНО!"
else
    echo "ТЕСТИРОВАНИЕ ЗАВЕРШЕНО С ОШИБКАМИ!"
fi
echo "Время окончания: $(date)"
echo "==========================================="

exit $TEST_RESULT