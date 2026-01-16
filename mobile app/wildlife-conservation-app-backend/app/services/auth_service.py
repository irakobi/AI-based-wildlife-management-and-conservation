# app/services/auth_service.py
from datetime import datetime, timedelta
from typing import Optional, Union
from sqlalchemy.orm import Session
from sqlalchemy import or_
from passlib.context import CryptContext
from jose import JWTError, jwt
import uuid
import logging

from app.models.submission_models import User
from app.schemas.auth_schemas import RegistrationRequest, LoginRequest, UserProfile
from app.config import settings

logger = logging.getLogger(__name__)

# Password hashing configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=6)

# JWT configuration
SECRET_KEY = settings.secret_key if hasattr(settings, 'secret_key') else "laRIPfMoL0cHNv8cjNVGutuDzxyRjZ19wRhkqV7nAkM"
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60  # 1 hour
REFRESH_TOKEN_EXPIRE_DAYS = 7  # 7 days


class AuthService:
    def __init__(self, db: Session):
        self.db = db
    
    def register_user(self, registration_data: RegistrationRequest) -> User:
        """Register a new user"""
        try:
            # Check if user already exists
            existing_user = None
            if registration_data.email:
                existing_user = self.db.query(User).filter(User.email == registration_data.email).first()
                if existing_user:
                    raise ValueError("Email already registered")
            
            if registration_data.phone_number:
                existing_user = self.db.query(User).filter(User.phone_number == registration_data.phone_number).first()
                if existing_user:
                    raise ValueError("Phone number already registered")
            
            # Generate username from email or phone
            username = self._generate_username(registration_data.email, registration_data.phone_number)
            
            # Ensure username is unique
            username = self._ensure_unique_username(username)
            
            # Hash password
            password_hash = self.hash_password(registration_data.password)
            
            # Create new user
            new_user = User(
                full_name=registration_data.full_name,
                username=username,
                email=registration_data.email,
                phone_number=registration_data.phone_number,
                occupation=registration_data.occupation,
                organization=registration_data.organization,
                password_hash=password_hash,
                is_verified=False,
                is_active=True,
                role="field_user"
            )
            
            self.db.add(new_user)
            self.db.commit()
            self.db.refresh(new_user)
            
            logger.info(f"User registered: {new_user.username}")
            return new_user
            
        except ValueError as e:
            raise e
        except Exception as e:
            self.db.rollback()
            logger.error(f"Registration failed: {e}")
            raise ValueError(f"Registration failed: {str(e)}")
    
    def authenticate_user(self, login_data: LoginRequest) -> Optional[User]:
        """Authenticate user with email/phone and password"""
        try:
            # Find user by email or phone
            user = self.db.query(User).filter(
                or_(
                    User.email == login_data.identifier,
                    User.phone_number == login_data.identifier,
                    User.username == login_data.identifier
                )
            ).first()
            
            if not user:
                # Hash password anyway to prevent timing attacks
                self.hash_password(login_data.password)
                return None
            
            # Check if account is locked
            if user.account_locked_until and user.account_locked_until > datetime.utcnow():
                raise ValueError(f"Account locked until {user.account_locked_until.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Verify password
            if not self.verify_password(login_data.password, user.password_hash):
                # Increment failed login attempts
                user.failed_login_attempts += 1
                
                # Lock account after 5 failed attempts
                if user.failed_login_attempts >= 5:
                    user.account_locked_until = datetime.utcnow() + timedelta(minutes=30)
                    logger.warning(f"Account locked: {user.username}")
                
                self.db.commit()
                return None
            
            # Check if user is active
            if not user.is_active:
                raise ValueError("Account is inactive. Please contact support.")
            
            # Successful login - reset failed attempts and update last login
            user.failed_login_attempts = 0
            user.account_locked_until = None
            user.last_login = datetime.utcnow()
            self.db.commit()
            
            logger.info(f"User logged in: {user.username}")
            return user
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return None
    
    def create_access_token(self, user: User) -> str:
        """Create JWT access token"""
        expires_delta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        expire = datetime.utcnow() + expires_delta
        
        to_encode = {
            "sub": str(user.id),
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "exp": expire,
            "type": "access"
        }
        
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=JWT_ALGORITHM)
        return encoded_jwt
    
    def create_refresh_token(self, user: User) -> str:
        """Create JWT refresh token"""
        expires_delta = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        expire = datetime.utcnow() + expires_delta
        
        to_encode = {
            "sub": str(user.id),
            "exp": expire,
            "type": "refresh"
        }
        
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=JWT_ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """Verify JWT token and return payload"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
            return payload
        except JWTError as e:
            logger.error(f"Token verification failed: {e}")
            return None
    
    def get_current_user(self, token: str) -> Optional[User]:
        """Get current user from JWT token"""
        payload = self.verify_token(token)
        if not payload:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        user = self.db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        return user
    
    def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        return pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def _generate_username(self, email: Optional[str], phone: Optional[str]) -> str:
        """Generate username from email or phone"""
        if email:
            # Use email prefix as username
            return email.split('@')[0].lower()
        elif phone:
            # Use phone number as username
            return f"user_{phone.replace('+', '')}"
        else:
            # Fallback to random username
            return f"user_{uuid.uuid4().hex[:8]}"
    
    def _ensure_unique_username(self, username: str) -> str:
        """Ensure username is unique by appending number if needed"""
        original_username = username
        counter = 1
        
        while self.db.query(User).filter(User.username == username).first():
            username = f"{original_username}{counter}"
            counter += 1
        
        return username
    
    def change_password(self, user: User, current_password: str, new_password: str) -> bool:
        """Change user password"""
        try:
            # Verify current password
            if not self.verify_password(current_password, user.password_hash):
                raise ValueError("Current password is incorrect")
            
            # Hash and update new password
            user.password_hash = self.hash_password(new_password)
            user.updated_at = datetime.utcnow()
            self.db.commit()
            
            logger.info(f"Password changed: {user.username}")
            return True
            
        except ValueError as e:
            raise e
        except Exception as e:
            self.db.rollback()
            logger.error(f"Password change failed: {e}")
            raise ValueError(f"Password change failed: {str(e)}")