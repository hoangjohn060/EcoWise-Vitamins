from fastapi import APIRouter, HTTPException, Request, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from datetime import datetime
from models import (
    Lead, LeadCreate, NewsletterSubscribe, 
    LeadSource, EventType, SuccessResponse,
    AnalyticsEvent
)
from database import get_database

router = APIRouter(prefix="/leads", tags=["leads"])

@router.post("/newsletter", response_model=SuccessResponse)
async def subscribe_newsletter(
    subscription: NewsletterSubscribe,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Subscribe to newsletter and track the event"""
    try:
        # Check if email already exists
        existing_lead = await db.leads.find_one({"email": subscription.email})
        
        if existing_lead:
            # Update existing lead if unsubscribed
            if existing_lead.get("status") == "unsubscribed":
                await db.leads.update_one(
                    {"email": subscription.email},
                    {
                        "$set": {
                            "status": "active",
                            "created_at": datetime.utcnow(),
                            "name": subscription.name or existing_lead.get("name")
                        }
                    }
                )
                message = "Welcome back! You've been resubscribed to our newsletter."
            else:
                message = "You're already subscribed to our newsletter."
        else:
            # Create new lead
            lead = Lead(
                email=subscription.email,
                name=subscription.name,
                source=LeadSource.NEWSLETTER
            )
            
            await db.leads.insert_one(lead.dict())
            message = "Successfully subscribed to newsletter!"
        
        # Track analytics event
        analytics_event = AnalyticsEvent(
            event_type=EventType.NEWSLETTER_SIGNUP,
            page_url=request.headers.get("referer", ""),
            user_agent=request.headers.get("user-agent"),
            referrer=request.headers.get("referer"),
            ip_address=request.client.host,
            metadata={"email": subscription.email}
        )
        
        await db.analytics_events.insert_one(analytics_event.dict())
        
        return SuccessResponse(
            message=message,
            data={"email": subscription.email}
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Newsletter subscription failed: {str(e)}")

@router.post("/", response_model=SuccessResponse)
async def create_lead(
    lead_data: LeadCreate,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create a new lead"""
    try:
        # Check if email already exists
        existing_lead = await db.leads.find_one({"email": lead_data.email})
        
        if existing_lead:
            return SuccessResponse(
                message="Lead already exists",
                data={"lead_id": existing_lead["id"]}
            )
        
        # Create new lead
        lead = Lead(**lead_data.dict())
        await db.leads.insert_one(lead.dict())
        
        return SuccessResponse(
            message="Lead created successfully",
            data={"lead_id": lead.id}
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create lead: {str(e)}")

@router.get("/", response_model=List[Lead])
async def get_leads(
    limit: int = 100,
    skip: int = 0,
    source: Optional[LeadSource] = None,
    status: Optional[str] = None,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get leads with optional filtering"""
    try:
        query = {}
        if source:
            query["source"] = source
        if status:
            query["status"] = status
        
        leads = await db.leads.find(query)\
            .sort("created_at", -1)\
            .skip(skip)\
            .limit(limit)\
            .to_list(limit)
        
        return [Lead(**lead) for lead in leads]
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get leads: {str(e)}")

@router.get("/{lead_id}", response_model=Lead)
async def get_lead(lead_id: str, db: AsyncIOMotorDatabase = Depends(get_database)):
    """Get a specific lead by ID"""
    try:
        lead = await db.leads.find_one({"id": lead_id})
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        
        return Lead(**lead)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get lead: {str(e)}")

@router.put("/{lead_id}/unsubscribe", response_model=SuccessResponse)
async def unsubscribe_lead(lead_id: str, db: AsyncIOMotorDatabase = Depends(get_database)):
    """Unsubscribe a lead"""
    try:
        result = await db.leads.update_one(
            {"id": lead_id},
            {"$set": {"status": "unsubscribed"}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Lead not found")
        
        return SuccessResponse(message="Lead unsubscribed successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to unsubscribe lead: {str(e)}")

@router.delete("/{lead_id}", response_model=SuccessResponse)
async def delete_lead(lead_id: str, db: AsyncIOMotorDatabase = Depends(get_database)):
    """Delete a lead (GDPR compliance)"""
    try:
        result = await db.leads.delete_one({"id": lead_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Lead not found")
        
        return SuccessResponse(message="Lead deleted successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete lead: {str(e)}")