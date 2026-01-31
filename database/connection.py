import psycopg2
from psycopg2 import sql
import json
import os


class DatabaseConnection:
    def __init__(self):
        self.connection = None
        self.config_file = 'db_config.json'
    def load_config(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return None
    def connect(self, host, database, user, password, port=5432):
        try:
            self.connection = psycopg2.connect(
                host=host,
                dbname=database,
                user=user,
                password=password,
                port=port
            )
            return True
        except Exception as e:
            print(f"Ошибка подключения: {e}")
            return False
    def execute_query(self, query, params=None, fetch=False):
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            if fetch:
                result = cursor.fetchall()
                cursor.close()
                return result
            self.connection.commit()
            cursor.close()
            return True
        except Exception as e:
            print(f"Ошибка запроса: {e}")
            return False
    def close(self):
        if self.connection:
            self.connection.close()