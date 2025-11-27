"""User model and database operations."""

from typing import Optional, Dict, Any
from datetime import datetime

from app.database import DatabaseManager


class User:
    """User entity representing an authenticated user."""

    def __init__(
        self,
        id: Optional[int] = None,
        email: str = "",
        username: str = "",
        hashed_password: str = "",
        is_active: bool = True,
        is_admin: bool = False,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        """
        Initialize User instance.

        Args:
            id: User ID
            email: User email
            username: Username
            hashed_password: Hashed password
            is_active: Whether user is active
            is_admin: Whether user is admin
            created_at: Creation timestamp
            updated_at: Last update timestamp
        """
        self.id = id
        self.email = email
        self.username = username
        self.hashed_password = hashed_password
        self.is_active = is_active
        self.is_admin = is_admin
        self.created_at = created_at
        self.updated_at = updated_at

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "User":
        """
        Create User instance from dictionary.

        Args:
            data: Dictionary with user data

        Returns:
            User instance
        """
        return cls(
            id=data.get("id"),
            email=data.get("email", ""),
            username=data.get("username", ""),
            hashed_password=data.get("hashed_password", ""),
            is_active=data.get("is_active", True),
            is_admin=data.get("is_admin", False),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert User to dictionary (without password).

        Returns:
            Dictionary representation of User
        """
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class UserRepository:
    """Repository for User database operations."""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize repository.

        Args:
            db_manager: DatabaseManager instance
        """
        self._db = db_manager

    def create(self, user: User) -> User:
        """
        Create new user in database.

        Args:
            user: User instance to create

        Returns:
            Created User with ID and timestamps
        """
        query = """
            INSERT INTO users (email, username, hashed_password, is_active, is_admin)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, email, username, hashed_password, is_active, is_admin, created_at, updated_at;
        """
        result = self._db.execute_query(
            query,
            (user.email, user.username, user.hashed_password, user.is_active, user.is_admin),
            fetch_one=True
        )
        return User.from_dict(dict(result))

    def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User ID

        Returns:
            User instance or None if not found
        """
        query = """
            SELECT id, email, username, hashed_password, is_active, is_admin, created_at, updated_at
            FROM users
            WHERE id = %s;
        """
        result = self._db.execute_query(query, (user_id,), fetch_one=True)
        return User.from_dict(dict(result)) if result else None

    def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.

        Args:
            email: User email

        Returns:
            User instance or None if not found
        """
        query = """
            SELECT id, email, username, hashed_password, is_active, is_admin, created_at, updated_at
            FROM users
            WHERE email = %s;
        """
        result = self._db.execute_query(query, (email,), fetch_one=True)
        return User.from_dict(dict(result)) if result else None

    def get_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username.

        Args:
            username: Username

        Returns:
            User instance or None if not found
        """
        query = """
            SELECT id, email, username, hashed_password, is_active, is_admin, created_at, updated_at
            FROM users
            WHERE username = %s;
        """
        result = self._db.execute_query(query, (username,), fetch_one=True)
        return User.from_dict(dict(result)) if result else None

    def update(self, user: User) -> Optional[User]:
        """
        Update existing user.

        Args:
            user: User instance with updated data

        Returns:
            Updated User or None if not found
        """
        query = """
            UPDATE users
            SET email = %s,
                username = %s,
                hashed_password = %s,
                is_active = %s,
                is_admin = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING id, email, username, hashed_password, is_active, is_admin, created_at, updated_at;
        """
        result = self._db.execute_query(
            query,
            (user.email, user.username, user.hashed_password, user.is_active, user.is_admin, user.id),
            fetch_one=True
        )
        return User.from_dict(dict(result)) if result else None

    def delete(self, user_id: int) -> bool:
        """
        Delete user by ID.

        Args:
            user_id: User ID

        Returns:
            True if deleted, False if not found
        """
        query = "DELETE FROM users WHERE id = %s;"
        self._db.execute_query(query, (user_id,), fetch_all=False)
        return True

    def has_admin(self) -> bool:
        """
        Check if any admin user exists.

        Returns:
            True if at least one admin exists
        """
        query = "SELECT COUNT(*) as count FROM users WHERE is_admin = TRUE;"
        result = self._db.execute_query(query, fetch_one=True)
        return dict(result)["count"] > 0 if result else False

    def count_users(self) -> int:
        """
        Get total count of users.

        Returns:
            Total number of users
        """
        query = "SELECT COUNT(*) as count FROM users;"
        result = self._db.execute_query(query, fetch_one=True)
        return dict(result)["count"] if result else 0

    def get_all(self, limit: Optional[int] = None) -> list:
        """
        Get all users.

        Args:
            limit: Maximum number of users to return

        Returns:
            List of User instances
        """
        query = """
            SELECT id, email, username, hashed_password, is_active, is_admin,
                   created_at, updated_at
            FROM users
            ORDER BY created_at ASC
        """
        if limit:
            query += f" LIMIT {limit}"
        query += ";"

        results = self._db.execute_query(query, fetch_all=True)
        return [User.from_dict(dict(row)) for row in results] if results else []

