from fastapi import APIRouter, HTTPException, Request, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from datetime import datetime
from models import (
    ContactSubmission, ContactSubmissionCreate,
    ContactStatus, SuccessResponse
)
from database import get_database

router = APIRouter(prefix="/contact", tags=["contact"])

@router.post("/", response_model=SuccessResponse)
async def submit_contact_form(
    contact_data: ContactSubmissionCreate,
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Submit a contact form"""
    try:
        # Create contact submission
        contact = ContactSubmission(
            **contact_data.dict(),
            ip_address=request.client.host
        )
        
        await db.contact_submissions.insert_one(contact.dict())
        
        # Here you could add email notification logic
        # await send_notification_email(contact)
        
        return SuccessResponse(
            message="Your message has been sent successfully! We'll get back to you soon.",
            data={"submission_id": contact.id}
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit contact form: {str(e)}")

@router.get("/", response_model=List[ContactSubmission])
async def get_contact_submissions(
    limit: int = 50,
    skip: int = 0,
    status: Optional[ContactStatus] = None,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get contact submissions with optional filtering"""
    try:
        query = {}
        if status:
            query["status"] = status
        
        submissions = await db.contact_submissions.find(query)\
            .sort("created_at", -1)\
            .skip(skip)\
            .limit(limit)\
            .to_list(limit)
        
        return [ContactSubmission(**submission) for submission in submissions]
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get contact submissions: {str(e)}")

@router.get("/{submission_id}", response_model=ContactSubmission)
async def get_contact_submission(
    submission_id: str, 
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get a specific contact submission by ID"""
    try:
        submission = await db.contact_submissions.find_one({"id": submission_id})
        if not submission:
            raise HTTPException(status_code=404, detail="Contact submission not found")
        
        return ContactSubmission(**submission)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get contact submission: {str(e)}")

@router.put("/{submission_id}/status", response_model=SuccessResponse)
async def update_submission_status(
    submission_id: str,
    status: ContactStatus,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update contact submission status"""
    try:
        result = await db.contact_submissions.update_one(
            {"id": submission_id},
            {"$set": {"status": status.value}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Contact submission not found")
        
        return SuccessResponse(
            message=f"Status updated to {status.value}",
            data={"status": status.value}
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update status: {str(e)}")

@router.delete("/{submission_id}", response_model=SuccessResponse)
async def delete_contact_submission(
    submission_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Delete a contact submission"""
    try:
        result = await db.contact_submissions.delete_one({"id": submission_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Contact submission not found")
        
        return SuccessResponse(message="Contact submission deleted successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete contact submission: {str(e)}")