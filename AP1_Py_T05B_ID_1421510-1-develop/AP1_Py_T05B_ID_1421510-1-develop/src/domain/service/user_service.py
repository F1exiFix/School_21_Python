import uuid
from datasource.repository.user_repository import UserRepository

class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def register(self, login: str, password: str) -> bool:
        if self.repo.find_by_login(login):
            return False
        self.repo.save(login, password)
        return True

    def authenticate(self, login: str, password: str) -> uuid.UUID | None:
        user = self.repo.find_by_login(login)
        if user and user.password == password:
            return user.id
        return None

    def get_by_id(self, user_id: uuid.UUID):
        return self.repo.find_by_id(user_id)