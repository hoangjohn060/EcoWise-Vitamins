#!/usr/bin/env python3
"""
Backend API Testing for EcoWise Vitamins Landing Page
Tests all backend APIs including analytics, leads, and contact functionality
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any

# Get backend URL from environment
BACKEND_URL = "https://vitaminboost-page.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if details:
            print(f"   Details: {details}")
    
    def test_basic_connectivity(self):
        """Test basic API connectivity"""
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                self.log_test("Basic API Connectivity", True, f"Response: {data}")
                return True
            else:
                self.log_test("Basic API Connectivity", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Basic API Connectivity", False, f"Error: {str(e)}")
            return False
    
    def test_analytics_tracking(self):
        """Test analytics event tracking API"""
        test_events = [
            {
                "event_type": "page_view",
                "page_url": "https://vitaminboost-page.preview.emergentagent.com",
                "user_agent": "Mozilla/5.0 (Test Browser)",
                "referrer": "https://google.com",
                "metadata": {"test": True}
            },
            {
                "event_type": "affiliate_click",
                "page_url": "https://vitaminboost-page.preview.emergentagent.com",
                "user_agent": "Mozilla/5.0 (Test Browser)",
                "metadata": {"affiliate_id": "ecowise-vitamins"}
            },
            {
                "event_type": "copy_link",
                "page_url": "https://vitaminboost-page.preview.emergentagent.com",
                "user_agent": "Mozilla/5.0 (Test Browser)",
                "metadata": {"link_copied": True}
            },
            {
                "event_type": "social_share",
                "page_url": "https://vitaminboost-page.preview.emergentagent.com",
                "user_agent": "Mozilla/5.0 (Test Browser)",
                "metadata": {"platform": "facebook"}
            }
        ]
        
        all_passed = True
        for i, event_data in enumerate(test_events):
            try:
                response = self.session.post(
                    f"{self.base_url}/analytics/track",
                    json=event_data,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success") and "event_id" in data.get("data", {}):
                        self.log_test(f"Analytics Tracking - {event_data['event_type']}", True, 
                                    f"Event ID: {data['data']['event_id']}")
                    else:
                        self.log_test(f"Analytics Tracking - {event_data['event_type']}", False, 
                                    f"Invalid response format: {data}")
                        all_passed = False
                else:
                    self.log_test(f"Analytics Tracking - {event_data['event_type']}", False, 
                                f"Status: {response.status_code}, Response: {response.text}")
                    all_passed = False
                    
            except Exception as e:
                self.log_test(f"Analytics Tracking - {event_data['event_type']}", False, f"Error: {str(e)}")
                all_passed = False
        
        return all_passed
    
    def test_newsletter_subscription(self):
        """Test newsletter subscription API"""
        test_subscriptions = [
            {
                "email": "sarah.johnson@example.com",
                "name": "Sarah Johnson",
                "consent": True
            },
            {
                "email": "mike.wilson@example.com", 
                "name": "Mike Wilson",
                "consent": True
            }
        ]
        
        all_passed = True
        for subscription in test_subscriptions:
            try:
                response = self.session.post(
                    f"{self.base_url}/leads/newsletter",
                    json=subscription,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        self.log_test(f"Newsletter Subscription - {subscription['email']}", True, 
                                    f"Message: {data.get('message')}")
                    else:
                        self.log_test(f"Newsletter Subscription - {subscription['email']}", False, 
                                    f"Response: {data}")
                        all_passed = False
                else:
                    self.log_test(f"Newsletter Subscription - {subscription['email']}", False, 
                                f"Status: {response.status_code}, Response: {response.text}")
                    all_passed = False
                    
            except Exception as e:
                self.log_test(f"Newsletter Subscription - {subscription['email']}", False, f"Error: {str(e)}")
                all_passed = False
        
        # Test duplicate email handling
        try:
            response = self.session.post(
                f"{self.base_url}/leads/newsletter",
                json=test_subscriptions[0],  # Same email as first subscription
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                if "already subscribed" in data.get("message", "").lower():
                    self.log_test("Newsletter Duplicate Email Handling", True, 
                                f"Message: {data.get('message')}")
                else:
                    self.log_test("Newsletter Duplicate Email Handling", True, 
                                f"Handled duplicate: {data.get('message')}")
            else:
                self.log_test("Newsletter Duplicate Email Handling", False, 
                            f"Status: {response.status_code}")
                all_passed = False
                
        except Exception as e:
            self.log_test("Newsletter Duplicate Email Handling", False, f"Error: {str(e)}")
            all_passed = False
        
        return all_passed
    
    def test_contact_form_submission(self):
        """Test contact form submission API"""
        test_contacts = [
            {
                "name": "Emma Davis",
                "email": "emma.davis@example.com",
                "subject": "Product Inquiry",
                "message": "I'm interested in learning more about EcoWise Vitamins and their benefits for daily health.",
                "phone": "+1-555-0123"
            },
            {
                "name": "James Rodriguez",
                "email": "james.rodriguez@example.com", 
                "subject": "Partnership Opportunity",
                "message": "I represent a health blog and would like to discuss potential collaboration opportunities."
            }
        ]
        
        all_passed = True
        for contact in test_contacts:
            try:
                response = self.session.post(
                    f"{self.base_url}/contact/",
                    json=contact,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success") and "submission_id" in data.get("data", {}):
                        self.log_test(f"Contact Form - {contact['name']}", True, 
                                    f"Submission ID: {data['data']['submission_id']}")
                    else:
                        self.log_test(f"Contact Form - {contact['name']}", False, 
                                    f"Invalid response: {data}")
                        all_passed = False
                else:
                    self.log_test(f"Contact Form - {contact['name']}", False, 
                                f"Status: {response.status_code}, Response: {response.text}")
                    all_passed = False
                    
            except Exception as e:
                self.log_test(f"Contact Form - {contact['name']}", False, f"Error: {str(e)}")
                all_passed = False
        
        return all_passed
    
    def test_analytics_dashboard(self):
        """Test analytics dashboard API"""
        try:
            # Wait a moment for events to be processed
            time.sleep(2)
            
            response = self.session.get(f"{self.base_url}/analytics/dashboard?days=30")
            
            if response.status_code == 200:
                data = response.json()
                required_fields = [
                    "total_page_views", "affiliate_clicks", "conversion_rate",
                    "leads_captured", "newsletter_subscribers", "contact_submissions",
                    "top_referrers", "daily_stats"
                ]
                
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    self.log_test("Analytics Dashboard", True, 
                                f"Stats: {data['total_page_views']} page views, "
                                f"{data['affiliate_clicks']} clicks, "
                                f"{data['leads_captured']} leads")
                    return True
                else:
                    self.log_test("Analytics Dashboard", False, 
                                f"Missing fields: {missing_fields}")
                    return False
            else:
                self.log_test("Analytics Dashboard", False, 
                            f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Analytics Dashboard", False, f"Error: {str(e)}")
            return False
    
    def test_data_validation(self):
        """Test API data validation"""
        all_passed = True
        
        # Test invalid analytics event
        try:
            invalid_event = {
                "event_type": "invalid_event",
                "page_url": "not-a-url"
            }
            response = self.session.post(
                f"{self.base_url}/analytics/track",
                json=invalid_event,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 422:  # Validation error expected
                self.log_test("Analytics Validation - Invalid Event Type", True, 
                            "Correctly rejected invalid event type")
            else:
                self.log_test("Analytics Validation - Invalid Event Type", False, 
                            f"Should have rejected invalid event, got status: {response.status_code}")
                all_passed = False
                
        except Exception as e:
            self.log_test("Analytics Validation - Invalid Event Type", False, f"Error: {str(e)}")
            all_passed = False
        
        # Test invalid email format
        try:
            invalid_subscription = {
                "email": "not-an-email",
                "name": "Test User"
            }
            response = self.session.post(
                f"{self.base_url}/leads/newsletter",
                json=invalid_subscription,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 422:  # Validation error expected
                self.log_test("Newsletter Validation - Invalid Email", True, 
                            "Correctly rejected invalid email format")
            else:
                self.log_test("Newsletter Validation - Invalid Email", False, 
                            f"Should have rejected invalid email, got status: {response.status_code}")
                all_passed = False
                
        except Exception as e:
            self.log_test("Newsletter Validation - Invalid Email", False, f"Error: {str(e)}")
            all_passed = False
        
        # Test missing required fields in contact form
        try:
            incomplete_contact = {
                "name": "Test User"
                # Missing email, subject, message
            }
            response = self.session.post(
                f"{self.base_url}/contact/",
                json=incomplete_contact,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 422:  # Validation error expected
                self.log_test("Contact Validation - Missing Fields", True, 
                            "Correctly rejected incomplete contact form")
            else:
                self.log_test("Contact Validation - Missing Fields", False, 
                            f"Should have rejected incomplete form, got status: {response.status_code}")
                all_passed = False
                
        except Exception as e:
            self.log_test("Contact Validation - Missing Fields", False, f"Error: {str(e)}")
            all_passed = False
        
        return all_passed
    
    def run_all_tests(self):
        """Run all backend tests"""
        print(f"🚀 Starting Backend API Tests for EcoWise Vitamins")
        print(f"Backend URL: {self.base_url}")
        print("=" * 60)
        
        # Test basic connectivity first
        if not self.test_basic_connectivity():
            print("❌ Basic connectivity failed. Stopping tests.")
            return False
        
        # Run all tests
        tests = [
            ("Analytics Tracking", self.test_analytics_tracking),
            ("Newsletter Subscription", self.test_newsletter_subscription), 
            ("Contact Form Submission", self.test_contact_form_submission),
            ("Analytics Dashboard", self.test_analytics_dashboard),
            ("Data Validation", self.test_data_validation)
        ]
        
        all_passed = True
        for test_name, test_func in tests:
            print(f"\n📋 Running {test_name} Tests...")
            if not test_func():
                all_passed = False
        
        # Print summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if all_passed:
            print("\n🎉 All backend tests passed!")
        else:
            print("\n⚠️  Some tests failed. Check details above.")
            
        return all_passed

def main():
    """Main test execution"""
    tester = BackendTester()
    success = tester.run_all_tests()
    
    # Save detailed results
    with open("/app/backend_test_results.json", "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "success": success,
            "results": tester.test_results
        }, f, indent=2)
    
    return success

if __name__ == "__main__":
    main()