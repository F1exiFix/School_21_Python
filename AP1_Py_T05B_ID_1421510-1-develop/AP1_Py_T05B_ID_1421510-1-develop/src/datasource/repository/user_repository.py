import uuid
from datasource.model.base import SessionLocal
from datasource.model.user import UserModel

class UserRepository:
    def save(self, login: str, password: str) -> uuid.UUID:
        with SessionLocal() as s:
            u = UserModel(login=login, password=password)
            s.add(u); s.commit(); s.refresh(u)
            return u.id

    def find_by_login(self, login: str) -> UserModel | None:
        with SessionLocal() as s:
            return s.query(UserModel).filter_by(login=login).first()

    def find_by_id(self, user_id: uuid.UUID) -> UserModel | None:
        with SessionLocal() as s:
            return s.query(UserModel).get(user_id)