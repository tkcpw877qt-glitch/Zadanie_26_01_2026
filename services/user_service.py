import hashlib


class UserService:
    def __init__(self, db_connection):
        self.db = db_connection
        self.current_user = None

    def hash_password(self, password):
        return hashlib.md5(password.encode()).hexdigest()

    def register_user(self, username, password, email, role='student'):
        if len(password) < 3:
            return False, "Пароль слишком короткий"

        password_hash = self.hash_password(password)

        # Получаем следующий ID
        next_id_query = "SELECT COALESCE(MAX(id), 0) + 1 FROM users"
        result = self.db.execute_query(next_id_query, fetch=True)
        next_id = result[0][0] if result else 1

        query = "INSERT INTO users (id, username, password_hash, email, role, created_at) VALUES (%s, %s, %s, %s, %s, NOW())"

        try:
            self.db.execute_query(query, (next_id, username, password_hash, email, role))
            return True, "Регистрация успешна"
        except Exception as e:
            return False, str(e)

    def login(self, username, password):
        password_hash = self.hash_password(password)

        query = "SELECT id, role FROM users WHERE username = %s AND password_hash = %s"

        result = self.db.execute_query(query, (username, password_hash), fetch=True)

        if result:
            self.current_user = {
                'id': result[0][0],
                'username': username,
                'role': result[0][1]
            }
            return True, "Вход выполнен"

        return False, "Неверные учетные данные"

    def get_user_role(self):
        if not self.current_user:
            return None
        return self.current_user.get('role')