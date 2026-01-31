import subprocess
import os
import tempfile


class TestService:
    def __init__(self, db_connection):
        self.db = db_connection
        self.test_dir = "student_tests"

    def run_pytest(self, test_code, test_name="student_test.py"):

        # Проверяем имя файла на безопасность
        import re
        if not re.match(r'^[\w\-.]+\.py$', test_name):
            return {
                'success': False,
                'error': 'Недопустимое имя файла'
            }

        try:
            # Запускаем тест в изолированном процессе
            import subprocess
            import sys
            import json

            # Подготовим аргументы для запуска изолированного теста
            cmd = [
                sys.executable,
                'run_test_isolated.py',
                test_code,
                test_name
            ]

            # Запускаем изолированный процесс
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=20,  # Увеличиваем таймаут
                cwd=os.path.dirname(os.path.abspath(__file__)) + '/../'  # Указываем правильную директорию
            )

            # Разбираем результат
            try:
                result_data = json.loads(result.stdout.strip())
                return result_data
            except json.JSONDecodeError:
                # Если не удалось распознать JSON, возвращаем ошибку
                return {
                    'success': False,
                    'passed': False,
                    'output': '',
                    'error': f'Ошибка разбора результата: {result.stdout}'
                }

        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Таймаут выполнения'
            }
        except Exception as e:
            # Возвращаем безопасный результат в случае ошибки
            return {
                'success': False,
                'passed': False,
                'output': '',
                'error': f'Ошибка выполнения теста: {str(e)}'
            }

    def save_test_result(self, user_id, test_id, score, passed, output):

        # Получаем следующий ID
        next_id_query = "SELECT COALESCE(MAX(id), 0) + 1 FROM results"
        result = self.db.execute_query(next_id_query, fetch=True)
        next_id = result[0][0] if result else 1

        query = """
            INSERT INTO results (id, student_id, test_id, passed, score, execution_time, executed_at)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """

        # Используем 0.0 как значение по умолчанию для execution_time
        params = (next_id, user_id, test_id, passed, score, 0.0)

        return self.db.execute_query(query, params)