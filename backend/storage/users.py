from passlib.context import CryptContext
from typing import Dict, Optional


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class _Users:
    def __init__(self):
        self._users: Dict[str, Dict] = {}

    def get_user(self, user_id: str) -> Optional[Dict]:
        return self._users.get(user_id)

    def create_user(self, user_id: str, password: str):
        password_hash = pwd_context.hash(password)
        self._users[user_id] = {"user_id": user_id, "password_hash": password_hash}

    def verify_password(self, password: str, password_hash: str) -> bool:
        return pwd_context.verify(password, password_hash)


users = _Users()

