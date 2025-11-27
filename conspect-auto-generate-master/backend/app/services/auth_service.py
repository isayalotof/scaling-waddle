"""Authentication service for user management."""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
import bcrypt

from app.models.user import User, UserRepository


class PasswordManager:
    """Password hashing and verification."""

    def __init__(self):
        """Initialize password context."""
        self._pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def _truncate_password_bytes(self, password: str, max_bytes: int = 72) -> bytes:
        """
        Safely truncate password to max_bytes as UTF-8 bytes.
        
        Args:
            password: Password string
            max_bytes: Maximum bytes allowed (default 72 for bcrypt)
            
        Returns:
            Truncated password as bytes
        """
        password_bytes = password.encode('utf-8')
        if len(password_bytes) <= max_bytes:
            return password_bytes
        
        # Truncate to max_bytes
        truncated = password_bytes[:max_bytes]
        
        # Remove any incomplete UTF-8 sequences at the end
        # UTF-8 continuation bytes start with 10xxxxxx (0x80-0xBF)
        while truncated and (truncated[-1] & 0xC0) == 0x80:
            truncated = truncated[:-1]
        
        return truncated

    def hash_password(self, password: str) -> str:
        """
        Hash a password.
        
        Note: bcrypt has a 72-byte limit. UTF-8 characters may use multiple bytes,
        so we truncate the password to 72 bytes before hashing.

        Args:
            password: Plain text password

        Returns:
            Hashed password (bcrypt format string)
        """
        # Truncate to 72 bytes (bcrypt limit) and get as bytes
        truncated_bytes = self._truncate_password_bytes(password, 72)
        
        # Use bcrypt directly to hash the bytes
        # bcrypt.hashpw returns bytes, we decode to string for storage
        salt = bcrypt.gensalt()
        hashed_bytes = bcrypt.hashpw(truncated_bytes, salt)
        return hashed_bytes.decode('utf-8')

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify a password against a hash.
        
        Note: bcrypt has a 72-byte limit. We truncate the password to 72 bytes
        before verification to match the hashing behavior.

        Args:
            plain_password: Plain text password
            hashed_password: Hashed password

        Returns:
            True if password matches
        """
        # Truncate to 72 bytes (bcrypt limit) - same as in hash_password
        truncated_bytes = self._truncate_password_bytes(plain_password, 72)
        
        # Use bcrypt directly to verify
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(truncated_bytes, hashed_bytes)


class TokenManager:
    """JWT token management."""

    def __init__(self, secret_key: str):
        """
        Initialize token manager.

        Args:
            secret_key: JWT secret key
        """
        self._secret_key = secret_key
        self._algorithm = "HS256"
        self._access_token_expire_minutes = 60 * 24 * 7  # 7 days

    def create_access_token(
        self, 
        data: dict, 
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create JWT access token.

        Args:
            data: Data to encode in token
            expires_delta: Token expiration time

        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=self._access_token_expire_minutes
            )
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode, 
            self._secret_key, 
            algorithm=self._algorithm
        )
        return encoded_jwt

    def decode_token(self, token: str) -> Optional[dict]:
        """
        Decode JWT token.

        Args:
            token: JWT token string

        Returns:
            Decoded token data or None if invalid
        """
        try:
            payload = jwt.decode(
                token, 
                self._secret_key, 
                algorithms=[self._algorithm]
            )
            return payload
        except JWTError:
            return None


class AuthService:
    """Authentication service for user operations."""

    def __init__(
        self, 
        user_repository: UserRepository,
        password_manager: PasswordManager,
        token_manager: TokenManager
    ):
        """
        Initialize auth service.

        Args:
            user_repository: UserRepository instance
            password_manager: PasswordManager instance
            token_manager: TokenManager instance
        """
        self._repository = user_repository
        self._password_manager = password_manager
        self._token_manager = token_manager

    def register_user(
        self, 
        email: str, 
        username: str, 
        password: str
    ) -> User:
        """
        Register a new user.

        Args:
            email: User email
            username: Username
            password: Plain text password

        Returns:
            Created User instance

        Raises:
            ValueError: If user already exists
        """
        # Determine if user should be admin
        # First user always becomes admin
        user_count = self._repository.count_users()
        is_admin = (user_count == 0)
        
        # Check if user exists
        existing_user = self._repository.get_by_email(email)
        if existing_user:
            raise ValueError("User with this email already exists")

        existing_username = self._repository.get_by_username(username)
        if existing_username:
            raise ValueError("Username already taken")

        # Hash password
        hashed_password = self._password_manager.hash_password(password)

        # Create user
        user = User(
            email=email,
            username=username,
            hashed_password=hashed_password,
            is_active=True,
            is_admin=is_admin
        )

        created_user = self._repository.create(user)
        return created_user

    def authenticate_user(
        self, 
        email: str, 
        password: str
    ) -> Optional[User]:
        """
        Authenticate user with email and password.

        Args:
            email: User email
            password: Plain text password

        Returns:
            User instance if authenticated, None otherwise
        """
        user = self._repository.get_by_email(email)
        if not user:
            return None

        if not user.is_active:
            return None

        if not self._password_manager.verify_password(
            password, 
            user.hashed_password
        ):
            return None

        return user

    def create_user_token(self, user: User) -> str:
        """
        Create access token for user.

        Args:
            user: User instance

        Returns:
            JWT access token
        """
        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "username": user.username
        }
        return self._token_manager.create_access_token(token_data)

    def get_user_from_token(self, token: str) -> Optional[User]:
        """
        Get user from JWT token.

        Args:
            token: JWT token string

        Returns:
            User instance or None if invalid
        """
        payload = self._token_manager.decode_token(token)
        if not payload:
            return None

        user_id = payload.get("sub")
        if not user_id:
            return None

        try:
            return self._repository.get_by_id(int(user_id))
        except (ValueError, TypeError):
            return None

    def validate_token(self, token: str) -> bool:
        """
        Validate JWT token.

        Args:
            token: JWT token string

        Returns:
            True if valid, False otherwise
        """
        payload = self._token_manager.decode_token(token)
        return payload is not None

