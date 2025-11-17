"""
Database Schemas for ELOYA

Each Pydantic model represents a MongoDB collection. The collection name is the
lowercased class name. Example: Provider -> "provider"
"""
from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr

# ========== Public Collections ==========

class Provider(BaseModel):
    name: str = Field(..., description="Business name")
    category: str = Field(..., description="Service category (planner, photographer, dj, venue, caterer)")
    description: Optional[str] = Field(None, description="Short bio/description")
    city: Optional[str] = Field(None, description="City or area served")
    region: Optional[str] = Field("Île-de-France", description="Region served")
    min_budget: Optional[int] = Field(None, ge=0, description="Minimum budget in EUR")
    max_budget: Optional[int] = Field(None, ge=0, description="Maximum budget in EUR")
    photo_url: Optional[str] = Field(None, description="Primary photo URL")
    video_url: Optional[str] = Field(None, description="Showcase video URL")
    rating: Optional[float] = Field(4.9, ge=0, le=5)
    tags: Optional[List[str]] = Field(default_factory=list)

class Testimonial(BaseModel):
    couple_names: str = Field(..., description="Names displayed, e.g., Emma & Lucas")
    message: str = Field(..., description="Short emotional feedback")
    photo_url: Optional[str] = Field(None, description="Avatar photo")
    city: Optional[str] = Field(None)

class CoupleInquiry(BaseModel):
    names: Optional[str] = None
    email: Optional[EmailStr] = None
    date: Optional[str] = Field(None, description="Wedding date (YYYY-MM-DD)")
    city: Optional[str] = None
    budget: Optional[int] = Field(None, ge=0)
    categories: Optional[List[str]] = Field(default_factory=list)
    style: Optional[str] = Field(None, description="Keywords like moderne, chic, bohème")

# Simple auth model (demo)
class User(BaseModel):
    role: str = Field(..., description="couple | provider | admin")
    email: EmailStr
    password: str
