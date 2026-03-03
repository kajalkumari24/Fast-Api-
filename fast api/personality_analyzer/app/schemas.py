"""
Pydantic Schemas for Request/Response Validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ==================== User Schemas ====================

class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User creation schema"""
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    """User update schema"""
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    full_name: Optional[str] = None
    password: Optional[str] = Field(None, min_length=6)


class UserResponse(UserBase):
    """User response schema"""
    id: int
    is_active: bool
    is_admin: bool
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Auth Schemas ====================

class Token(BaseModel):
    """JWT token schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token payload data"""
    user_id: Optional[int] = None
    username: Optional[str] = None


class LoginRequest(BaseModel):
    """Login request schema"""
    email: EmailStr
    password: str


# ==================== Resume Schemas ====================

class ResumeBase(BaseModel):
    """Base resume schema"""
    filename: str
    file_path: str


class ResumeCreate(ResumeBase):
    """Resume creation schema"""
    extracted_text: Optional[str] = None
    file_size: Optional[int] = None


class ResumeResponse(ResumeBase):
    """Resume response schema"""
    id: int
    user_id: int
    extracted_text: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== Analysis Schemas ====================

class AnalysisRequest(BaseModel):
    """Analysis request schema"""
    text: str = Field(..., min_length=50, description="Text to analyze (minimum 50 characters)")
    resume_id: Optional[int] = None


class FeatureScores(BaseModel):
    """Feature scores schema"""
    leadership_score: float
    analytical_score: float
    social_score: float
    creativity_score: float


class AnalysisResponse(BaseModel):
    """Analysis response schema"""
    id: int
    openness: float
    conscientiousness: float
    extraversion: float
    agreeableness: float
    neuroticism: float
    communication_style: str
    recommended_roles: List[str]
    model_version: str
    feature_scores: FeatureScores
    created_at: datetime
    
    class Config:
        from_attributes = True


class AnalysisResult(BaseModel):
    """Analysis result without DB ID"""
    openness: float
    conscientiousness: float
    extraversion: float
    agreeableness: float
    neuroticism: float
    communication_style: str
    recommended_roles: List[str]
    model_version: str = "v1"
    feature_scores: FeatureScores


# ==================== Message Schemas ====================

class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool = True
