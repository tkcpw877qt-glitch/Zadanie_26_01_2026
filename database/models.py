class User:
    def __init__(self, username, email, role='student'):
        self.username = username
        self.email = email
        self.role = role

    def to_dict(self):
        return {
            'username': self.username,
            'email': self.email,
            'role': self.role
        }


class Test:
    def __init__(self, title, description, code, difficulty):
        self.title = title
        self.description = description
        self.code = code
        self.difficulty = difficulty


class TestResult:
    def __init__(self, test_id, student_id, score, passed):
        self.test_id = test_id
        self.student_id = student_id
        self.score = score
        self.passed = passed
