# app/schemas/auth_schemas.py
from pydantic import BaseModel, Field, field_validator, model_validator, EmailStr
from typing import Optional
from datetime import datetime
from uuid import UUID
import re

class RegistrationRequest(BaseModel):
    """User registration schema - email OR phone required"""
    full_name: str = Field(..., min_length=2, max_length=100, description="User's full name")
    email: Optional[EmailStr] = Field(None, description="Email address (optional if phone provided)")
    phone_number: Optional[str] = Field(None, description="Phone number (optional if email provided)")
    occupation: Optional[str] = Field(None, max_length=100, description="User's occupation")
    password: str = Field(..., min_length=8, description="Password (min 8 chars, must have letters and numbers)")
    password_confirm: str = Field(..., description="Password confirmation")
    organization: Optional[str] = Field(None, max_length=200, description="Organization name")
    
    @model_validator(mode='after')
    def validate_contact_info(self):
        """Ensure at least one of email or phone is provided"""
        if not self.email and not self.phone_number:
            raise ValueError('Either email or phone number must be provided')
        return self
    
    @field_validator('phone_number')
    @classmethod
    def validate_phone(cls, v):
        """Validate phone number format"""
        if v:
            # Remove spaces, dashes, parentheses
            cleaned = re.sub(r'[\s\-\(\)]', '', v)
            # Check if it's a valid international format (starts with + and has 10-15 digits)
            if not re.match(r'^\+?[1-9]\d{9,14}$', cleaned):
                raise ValueError('Invalid phone number format. Use international format (e.g., +250788123456)')
            return cleaned
        return v
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Za-z]', v):
            raise ValueError('Password must contain at least one letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        return v
    
    @model_validator(mode='after')
    def passwords_match(self):
        """Ensure passwords match"""
        if self.password != self.password_confirm:
            raise ValueError('Passwords do not match')
        return self

class LoginRequest(BaseModel):
    """Login schema - accepts email OR phone"""
    identifier: str = Field(..., description="Email or phone number")
    password: str = Field(..., description="Password")

class TokenResponse(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600  # 1 hour in seconds
    refresh_token: Optional[str] = None
    user: "UserProfile"

class UserProfile(BaseModel):
    """Safe user profile (no sensitive data)"""
    id: UUID
    full_name: str
    username: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    occupation: Optional[str] = None
    organization: Optional[str] = None
    role: str
    is_verified: bool
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    model_config = {
        "from_attributes": True
    }

class PasswordChangeRequest(BaseModel):
    """Password change schema"""
    current_password: str
    new_password: str = Field(..., min_length=8)
    new_password_confirm: str
    
    @field_validator('new_password')
    @classmethod
    def validate_password(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Za-z]', v):
            raise ValueError('Password must contain at least one letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        return v
    
    @model_validator(mode='after')
    def passwords_match(self):
        """Ensure passwords match"""
        if self.new_password != self.new_password_confirm:
            raise ValueError('Passwords do not match')
        return self

# Update forward references
TokenResponse.model_rebuild()