from datetime import datetime, timedelta, timezone
from typing import Dict

from jose import jwt

from application.security.token_manager_interface import TokenManagerInterface
from infrastructure.config import settings


class TokenManager(TokenManagerInterface):
    SECRET_KEY = settings.JWT_SECRET_KEY
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_YEARS = 10

    def create_token(self, data: Dict) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(
            days=365 * self.ACCESS_TOKEN_EXPIRE_YEARS
        )
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM)
        return encoded_jwt

    def decode_token(self, token: str) -> Dict:
        payload = jwt.decode(token, self.SECRET_KEY, algorithms=[self.ALGORITHM])
        return payload
