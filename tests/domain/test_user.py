"""Unit tests for User domain entity."""

from domain.user import User


class TestUser:
    """Test cases for User domain entity."""

    def test_user_creation(self):
        """Test basic user creation."""
        user = User(id=1, password_hash="password_hash_123")

        assert user.id == 1
        assert user.password_hash == "password_hash_123"

    def test_user_equality(self):
        """Test user equality comparison."""
        user1 = User(id=1, password_hash="hash1")
        user2 = User(id=1, password_hash="hash2")  # Different password, same ID
        user3 = User(id=2, password_hash="hash1")

        assert user1 == user2  # Same ID means equal
        assert user1 != user3  # Different ID means not equal
        assert user1 != "not a user"

    def test_user_repr(self):
        """Test user string representation."""
        user = User(id=42, password_hash="secret_hash")

        expected = "User(id=42)"
        assert repr(user) == expected
