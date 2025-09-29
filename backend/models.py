from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from enum import Enum

class EventType(str, Enum):
    AFFILIATE_CLICK = "affiliate_click"
    PAGE_VIEW = "page_view"
    COPY_LINK = "copy_link"
    SOCIAL_SHARE = "social_share"
    NEWSLETTER_SIGNUP = "newsletter_signup"

class LeadSource(str, Enum):
    NEWSLETTER = "newsletter"
    CONTACT_FORM = "contact_form"
    POPUP = "popup"

class ContactStatus(str, Enum):
    NEW = "new"
    RESPONDED = "responded"
    CLOSED = "closed"

class LeadStatus(str, Enum):
    ACTIVE = "active"
    UNSUBSCRIBED = "unsubscribed"

# Analytics Models
class AnalyticsEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: EventType
    page_url: str
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    ip_address: Optional[str] = None
    session_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None

class AnalyticsEventCreate(BaseModel):
    event_type: EventType
    page_url: str
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

# Lead Models
class Lead(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    name: Optional[str] = None
    source: LeadSource
    interests: Optional[List[str]] = []
    status: LeadStatus = LeadStatus.ACTIVE
    created_at: datetime = Field(default_factory=datetime.utcnow)
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None

class LeadCreate(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    source: LeadSource = LeadSource.NEWSLETTER
    interests: Optional[List[str]] = []
    utm_source: Optional[str] = None
    utm_medium: Optional[str] = None
    utm_campaign: Optional[str] = None

class NewsletterSubscribe(BaseModel):
    email: EmailStr
    consent: bool = True
    name: Optional[str] = None

# Contact Models
class ContactSubmission(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    subject: str
    message: str
    phone: Optional[str] = None
    status: ContactStatus = ContactStatus.NEW
    created_at: datetime = Field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None

class ContactSubmissionCreate(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str
    phone: Optional[str] = None

# Dashboard Models
class DashboardStats(BaseModel):
    total_page_views: int
    affiliate_clicks: int
    conversion_rate: float
    leads_captured: int
    newsletter_subscribers: int
    contact_submissions: int
    top_referrers: List[Dict[str, Any]]
    daily_stats: List[Dict[str, Any]]

class DailyStats(BaseModel):
    date: str
    page_views: int
    affiliate_clicks: int
    leads: int
    conversion_rate: float

# Response Models
class SuccessResponse(BaseModel):
    success: bool = True
    message: str
    data: Optional[Dict[str, Any]] = None

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[str] = None