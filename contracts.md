# EcoWise Vitamins Landing Page - Backend Integration Contracts

## Current Frontend Implementation
- Fully functional React landing page with affiliate link promotion
- Copy-to-clipboard functionality (frontend-only)
- Social sharing (frontend-only)
- FAQ accordion (frontend-only)
- Static testimonials and product benefits

## Backend Features to Implement

### 1. Analytics Tracking API
**Endpoint**: `POST /api/analytics/track`
**Purpose**: Track affiliate link clicks and page interactions
**Request Body**:
```json
{
  "event_type": "affiliate_click" | "page_view" | "copy_link" | "social_share",
  "page_url": string,
  "user_agent": string,
  "referrer": string,
  "timestamp": datetime,
  "metadata": object (optional)
}
```

### 2. Lead Capture API
**Endpoint**: `POST /api/leads`
**Purpose**: Capture potential customer information
**Request Body**:
```json
{
  "email": string,
  "name": string (optional),
  "source": "newsletter" | "contact_form",
  "interests": array of strings (optional)
}
```

### 3. Newsletter Subscription
**Endpoint**: `POST /api/newsletter/subscribe`
**Purpose**: Email list building for marketing
**Request Body**:
```json
{
  "email": string,
  "consent": boolean
}
```

### 4. Contact Form Submission
**Endpoint**: `POST /api/contact`
**Purpose**: Handle customer inquiries
**Request Body**:
```json
{
  "name": string,
  "email": string,
  "subject": string,
  "message": string,
  "phone": string (optional)
}
```

### 5. Analytics Dashboard API
**Endpoint**: `GET /api/analytics/dashboard`
**Purpose**: Provide performance metrics
**Response**:
```json
{
  "total_page_views": number,
  "affiliate_clicks": number,
  "conversion_rate": number,
  "leads_captured": number,
  "top_referrers": array,
  "daily_stats": array
}
```

## Database Models

### Analytics Event
```python
{
  "_id": ObjectId,
  "event_type": str,
  "page_url": str,
  "user_agent": str,
  "referrer": str,
  "ip_address": str,
  "timestamp": datetime,
  "session_id": str,
  "metadata": dict
}
```

### Lead
```python
{
  "_id": ObjectId,
  "email": str,
  "name": str,
  "source": str,
  "interests": list,
  "created_at": datetime,
  "status": str ("active", "unsubscribed")
}
```

### Contact Submission
```python
{
  "_id": ObjectId,
  "name": str,
  "email": str,
  "subject": str,
  "message": str,
  "phone": str,
  "status": str ("new", "responded", "closed"),
  "created_at": datetime
}
```

## Frontend Integration Changes

### 1. Add Analytics Tracking
- Track affiliate link clicks before redirecting
- Track page views on component mount
- Track copy-to-clipboard events
- Track social share button clicks

### 2. Add Lead Capture Components
- Newsletter signup form in footer
- Optional popup/modal for lead capture
- Contact form in separate section

### 3. Add Admin Dashboard (Optional)
- Simple analytics overview page
- Lead management interface
- Contact form submissions view

## Implementation Priority
1. **High**: Analytics tracking for affiliate clicks
2. **Medium**: Newsletter subscription
3. **Medium**: Contact form
4. **Low**: Admin dashboard
5. **Low**: Advanced lead capture modals

## Notes
- All endpoints include proper error handling and validation
- Analytics data helps optimize conversion rates
- Lead capture builds email list for future marketing
- Contact form provides customer support channel
- Admin features help monitor performance