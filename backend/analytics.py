from fastapi import APIRouter, HTTPException, Request, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from datetime import datetime, timedelta
import os
from models import (
    AnalyticsEvent, AnalyticsEventCreate, 
    DashboardStats, DailyStats, SuccessResponse
)
from database import get_database

router = APIRouter(prefix="/analytics", tags=["analytics"])

def get_client_ip(request: Request) -> str:
    """Extract client IP address from request"""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host

@router.post("/track", response_model=SuccessResponse)
async def track_event(
    event_data: AnalyticsEventCreate,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Track analytics events like affiliate clicks, page views, etc."""
    try:
        # Create analytics event with additional metadata
        event = AnalyticsEvent(
            **event_data.dict(),
            ip_address=get_client_ip(request),
            session_id=request.headers.get("x-session-id", "anonymous")
        )
        
        # Insert into database
        await db.analytics_events.insert_one(event.dict())
        
        return SuccessResponse(
            message="Event tracked successfully",
            data={"event_id": event.id}
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to track event: {str(e)}")

@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    days: int = 30,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get dashboard analytics for the specified number of days"""
    try:
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Get total page views
        total_page_views = await db.analytics_events.count_documents({
            "event_type": "page_view",
            "timestamp": {"$gte": start_date, "$lte": end_date}
        })
        
        # Get affiliate clicks
        affiliate_clicks = await db.analytics_events.count_documents({
            "event_type": "affiliate_click",
            "timestamp": {"$gte": start_date, "$lte": end_date}
        })
        
        # Calculate conversion rate
        conversion_rate = (affiliate_clicks / total_page_views * 100) if total_page_views > 0 else 0.0
        
        # Get leads captured
        leads_captured = await db.leads.count_documents({
            "created_at": {"$gte": start_date, "$lte": end_date}
        })
        
        # Get newsletter subscribers
        newsletter_subscribers = await db.leads.count_documents({
            "source": "newsletter",
            "created_at": {"$gte": start_date, "$lte": end_date}
        })
        
        # Get contact submissions
        contact_submissions = await db.contact_submissions.count_documents({
            "created_at": {"$gte": start_date, "$lte": end_date}
        })
        
        # Get top referrers
        top_referrers_pipeline = [
            {
                "$match": {
                    "timestamp": {"$gte": start_date, "$lte": end_date},
                    "referrer": {"$exists": True, "$ne": None, "$ne": ""}
                }
            },
            {
                "$group": {
                    "_id": "$referrer",
                    "count": {"$sum": 1}
                }
            },
            {"$sort": {"count": -1}},
            {"$limit": 5},
            {
                "$project": {
                    "referrer": "$_id",
                    "visits": "$count",
                    "_id": 0
                }
            }
        ]
        
        top_referrers = await db.analytics_events.aggregate(top_referrers_pipeline).to_list(5)
        
        # Get daily stats
        daily_stats_pipeline = [
            {
                "$match": {
                    "timestamp": {"$gte": start_date, "$lte": end_date}
                }
            },
            {
                "$group": {
                    "_id": {
                        "date": {
                            "$dateToString": {
                                "format": "%Y-%m-%d",
                                "date": "$timestamp"
                            }
                        },
                        "event_type": "$event_type"
                    },
                    "count": {"$sum": 1}
                }
            },
            {
                "$group": {
                    "_id": "$_id.date",
                    "events": {
                        "$push": {
                            "event_type": "$_id.event_type",
                            "count": "$count"
                        }
                    }
                }
            },
            {"$sort": {"_id": 1}}
        ]
        
        daily_events = await db.analytics_events.aggregate(daily_stats_pipeline).to_list(days)
        
        # Process daily stats
        daily_stats = []
        for day_data in daily_events:
            date = day_data["_id"]
            events = {event["event_type"]: event["count"] for event in day_data["events"]}
            
            page_views = events.get("page_view", 0)
            clicks = events.get("affiliate_click", 0)
            day_conversion_rate = (clicks / page_views * 100) if page_views > 0 else 0.0
            
            daily_stats.append({
                "date": date,
                "page_views": page_views,
                "affiliate_clicks": clicks,
                "leads": events.get("newsletter_signup", 0),
                "conversion_rate": round(day_conversion_rate, 2)
            })
        
        return DashboardStats(
            total_page_views=total_page_views,
            affiliate_clicks=affiliate_clicks,
            conversion_rate=round(conversion_rate, 2),
            leads_captured=leads_captured,
            newsletter_subscribers=newsletter_subscribers,
            contact_submissions=contact_submissions,
            top_referrers=top_referrers,
            daily_stats=daily_stats
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard stats: {str(e)}")

@router.get("/events", response_model=List[AnalyticsEvent])
async def get_recent_events(
    limit: int = 100,
    event_type: Optional[str] = None,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get recent analytics events with optional filtering"""
    try:
        query = {}
        if event_type:
            query["event_type"] = event_type
        
        events = await db.analytics_events.find(query)\
            .sort("timestamp", -1)\
            .limit(limit)\
            .to_list(limit)
        
        return [AnalyticsEvent(**event) for event in events]
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get events: {str(e)}")

@router.delete("/events", response_model=SuccessResponse)
async def clear_old_events(
    days_to_keep: int = 90,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Clear analytics events older than specified days"""
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
        
        result = await db.analytics_events.delete_many({
            "timestamp": {"$lt": cutoff_date}
        })
        
        return SuccessResponse(
            message=f"Deleted {result.deleted_count} old analytics events",
            data={"deleted_count": result.deleted_count}
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear old events: {str(e)}")