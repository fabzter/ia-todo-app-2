class User:
    """Pure domain entity - no framework dependencies."""

    def __init__(self, id: int, password_hash: str):
        self.id = id
        self.password_hash = password_hash

    def __eq__(self, other) -> bool:
        if not isinstance(other, User):
            return False
        return self.id == other.id

    def __repr__(self) -> str:
        return f"User(id={self.id})"
