from abc import ABC, abstractmethod
from typing import Dict


class TokenManagerInterface(ABC):
    @abstractmethod
    def create_token(self, data: Dict) -> str:
        pass

    @abstractmethod
    def decode_token(self, token: str) -> Dict:
        pass
