import React, { useState, useEffect } from 'react';
import { Button } from './ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from './ui/accordion';
import { Avatar, AvatarFallback, AvatarImage } from './ui/avatar';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Textarea } from './ui/textarea';
import { useToast } from '../hooks/use-toast';
import axios from 'axios';
import { 
  CheckCircle, 
  Star, 
  Shield, 
  Zap, 
  Leaf, 
  Copy, 
  ExternalLink,
  Facebook,
  Twitter,
  ChevronRight,
  Mail,
  User,
  MessageSquare,
  Phone
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const LandingPage = () => {
  const [copySuccess, setCopySuccess] = useState(false);
  const [newsletterEmail, setNewsletterEmail] = useState('');
  const [newsletterName, setNewsletterName] = useState('');
  const [isSubscribing, setIsSubscribing] = useState(false);
  const [contactForm, setContactForm] = useState({
    name: '',
    email: '',
    subject: '',
    message: '',
    phone: ''
  });
  const [isSubmittingContact, setIsSubmittingContact] = useState(false);
  const { toast } = useToast();
  
  const affiliateLink = "https://ecowisevitamins.com?sca_ref=9352853.Y5vSsQQ7SkUNY0";

  // Track page view on component mount
  useEffect(() => {
    trackEvent('page_view', window.location.href);
  }, []);

  const trackEvent = async (eventType, pageUrl, metadata = {}) => {
    try {
      await axios.post(`${API}/analytics/track`, {
        event_type: eventType,
        page_url: pageUrl,
        user_agent: navigator.userAgent,
        referrer: document.referrer,
        metadata
      });
    } catch (error) {
      console.error('Analytics tracking failed:', error);
    }
  };

  const handleCopyLink = async () => {
    try {
      await navigator.clipboard.writeText(affiliateLink);
      setCopySuccess(true);
      
      // Track copy event
      await trackEvent('copy_link', window.location.href, { affiliate_link: affiliateLink });
      
      toast({
        title: "Link Copied!",
        description: "Affiliate link has been copied to clipboard",
      });
      setTimeout(() => setCopySuccess(false), 2000);
    } catch (err) {
      console.error('Failed to copy: ', err);
      toast({
        title: "Copy Failed",
        description: "Please manually copy the link",
        variant: "destructive"
      });
    }
  };

  const handleCtaClick = async () => {
    // Track affiliate click before redirecting
    await trackEvent('affiliate_click', window.location.href, { affiliate_link: affiliateLink });
    
    window.open(affiliateLink, '_blank', 'noopener,noreferrer,nofollow');
  };

  const shareOnSocial = async (platform) => {
    const shareText = "Check out these amazing EcoWise Vitamins!";
    const shareUrl = affiliateLink;
    
    // Track social share
    await trackEvent('social_share', window.location.href, { platform, share_url: shareUrl });
    
    const urls = {
      twitter: `https://twitter.com/intent/tweet?text=${encodeURIComponent(shareText)}&url=${encodeURIComponent(shareUrl)}`,
      facebook: `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(shareUrl)}`
    };
    
    window.open(urls[platform], '_blank', 'noopener,noreferrer');
  };

  const handleNewsletterSubmit = async (e) => {
    e.preventDefault();
    if (!newsletterEmail) return;
    
    setIsSubscribing(true);
    try {
      const response = await axios.post(`${API}/leads/newsletter`, {
        email: newsletterEmail,
        name: newsletterName,
        consent: true
      });
      
      toast({
        title: "Success!",
        description: response.data.message,
      });
      
      setNewsletterEmail('');
      setNewsletterName('');
    } catch (error) {
      toast({
        title: "Subscription Failed",
        description: error.response?.data?.detail || "Please try again later",
        variant: "destructive"
      });
    } finally {
      setIsSubscribing(false);
    }
  };

  const handleContactSubmit = async (e) => {
    e.preventDefault();
    if (!contactForm.name || !contactForm.email || !contactForm.subject || !contactForm.message) {
      toast({
        title: "Missing Information",
        description: "Please fill in all required fields",
        variant: "destructive"
      });
      return;
    }
    
    setIsSubmittingContact(true);
    try {
      const response = await axios.post(`${API}/contact/`, contactForm);
      
      toast({
        title: "Message Sent!",
        description: response.data.message,
      });
      
      setContactForm({
        name: '',
        email: '',
        subject: '',
        message: '',
        phone: ''
      });
    } catch (error) {
      toast({
        title: "Send Failed",
        description: error.response?.data?.detail || "Please try again later",
        variant: "destructive"
      });
    } finally {
      setIsSubmittingContact(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-emerald-50 to-white">
      {/* Header */}
      <header className="border-b border-emerald-100 bg-white/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Leaf className="h-8 w-8 text-emerald-600" />
              <span className="text-2xl font-bold text-emerald-800">EcoWise Vitamins</span>
            </div>
            <Badge variant="secondary" className="bg-emerald-100 text-emerald-800">
              Premium Quality
            </Badge>
          </div>
        </div>
      </header>

      {/* Affiliate Disclosure - Top */}
      <div className="bg-emerald-100 border-emerald-200 border-b">
        <div className="container mx-auto px-4 py-2">
          <p className="text-sm text-emerald-700 text-center">
            <Shield className="inline h-4 w-4 mr-1" />
            Affiliate Disclosure: We may earn a commission from purchases made through our links at no additional cost to you.
          </p>
        </div>
      </div>

      {/* Hero Section */}
      <section className="py-16 lg:py-24">
        <div className="container mx-auto px-4">
          <div className="text-center max-w-4xl mx-auto">
            <h1 className="text-4xl lg:text-6xl font-bold text-gray-900 mb-6 leading-tight">
              Transform Your Health with
              <span className="text-emerald-600 block">Premium Natural Vitamins</span>
            </h1>
            <p className="text-xl text-gray-600 mb-8 leading-relaxed">
              Scientifically formulated, sustainably sourced vitamins that deliver real results. 
              Join thousands who've already transformed their wellness journey.
            </p>
            <Button 
              size="lg" 
              className="bg-emerald-600 hover:bg-emerald-700 text-white px-8 py-4 text-lg font-semibold transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-xl"
              onClick={handleCtaClick}
            >
              Get Your Premium Vitamins
              <ExternalLink className="ml-2 h-5 w-5" />
            </Button>
            <p className="text-sm text-gray-500 mt-4">
              Free shipping on orders over $50 • 60-day money-back guarantee
            </p>
          </div>
        </div>
      </section>

      {/* Product Benefits */}
      <section className="py-16 bg-white">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Why Choose EcoWise Vitamins?
          </h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {[
              {
                icon: <Zap className="h-8 w-8 text-emerald-600" />,
                title: "Advanced Absorption",
                description: "Bioavailable formulas designed for maximum nutrient uptake"
              },
              {
                icon: <Leaf className="h-8 w-8 text-emerald-600" />,
                title: "100% Natural",
                description: "Plant-based ingredients sourced from organic farms worldwide"
              },
              {
                icon: <Shield className="h-8 w-8 text-emerald-600" />,
                title: "Third-Party Tested",
                description: "Rigorous testing ensures purity, potency, and safety"
              },
              {
                icon: <CheckCircle className="h-8 w-8 text-emerald-600" />,
                title: "Proven Results",
                description: "Backed by clinical research and thousands of satisfied customers"
              }
            ].map((benefit, index) => (
              <Card key={index} className="text-center border-0 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2">
                <CardHeader>
                  <div className="mx-auto mb-4">
                    {benefit.icon}
                  </div>
                  <CardTitle className="text-xl text-gray-900">{benefit.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600">{benefit.description}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* How to Use */}
      <section className="py-16 bg-emerald-50">
        <div className="container mx-auto px-4">
          <div className="max-w-3xl mx-auto text-center">
            <h2 className="text-3xl font-bold text-gray-900 mb-12">Simple Steps to Better Health</h2>
            <div className="grid md:grid-cols-3 gap-8">
              {[
                {
                  step: "1",
                  title: "Choose Your Formula",
                  description: "Select from our range of targeted vitamin complexes"
                },
                {
                  step: "2", 
                  title: "Take Daily",
                  description: "Follow the recommended dosage with your morning routine"
                },
                {
                  step: "3",
                  title: "Feel the Difference",
                  description: "Experience increased energy and vitality within weeks"
                }
              ].map((step, index) => (
                <div key={index} className="text-center">
                  <div className="bg-emerald-600 text-white rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-4 text-xl font-bold">
                    {step.step}
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">{step.title}</h3>
                  <p className="text-gray-600">{step.description}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Customer Reviews */}
      <section className="py-16 bg-white">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            What Our Customers Say
          </h2>
          <div className="grid md:grid-cols-3 gap-8 max-w-6xl mx-auto">
            {[
              {
                name: "Sarah Johnson",
                avatar: "SJ",
                review: "I've been taking EcoWise vitamins for 3 months and feel more energetic than I have in years. The quality is outstanding!",
                rating: 5
              },
              {
                name: "Michael Chen",
                avatar: "MC",
                review: "Finally found vitamins that don't upset my stomach. The natural ingredients make all the difference.",
                rating: 5
              },
              {
                name: "Emily Davis",
                avatar: "ED",
                review: "My doctor noticed improvements in my blood work after just 2 months. These vitamins really work!",
                rating: 5
              }
            ].map((review, index) => (
              <Card key={index} className="border-0 shadow-lg">
                <CardContent className="p-6">
                  <div className="flex items-center mb-4">
                    <Avatar className="mr-4">
                      <AvatarFallback className="bg-emerald-100 text-emerald-600">
                        {review.avatar}
                      </AvatarFallback>
                    </Avatar>
                    <div>
                      <p className="font-semibold text-gray-900">{review.name}</p>
                      <div className="flex">
                        {[...Array(review.rating)].map((_, i) => (
                          <Star key={i} className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                        ))}
                      </div>
                    </div>
                  </div>
                  <p className="text-gray-600 italic">"{review.review}"</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Contact Form */}
      <section className="py-16 bg-emerald-50">
        <div className="container mx-auto px-4">
          <div className="max-w-2xl mx-auto">
            <h2 className="text-3xl font-bold text-center text-gray-900 mb-8">
              Have Questions? Get in Touch
            </h2>
            <Card className="border-0 shadow-lg">
              <CardContent className="p-8">
                <form onSubmit={handleContactSubmit} className="space-y-6">
                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <Label htmlFor="contact-name">Name *</Label>
                      <div className="relative">
                        <User className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
                        <Input
                          id="contact-name"
                          type="text"
                          placeholder="Your full name"
                          className="pl-10"
                          value={contactForm.name}
                          onChange={(e) => setContactForm({...contactForm, name: e.target.value})}
                          required
                        />
                      </div>
                    </div>
                    <div>
                      <Label htmlFor="contact-email">Email *</Label>
                      <div className="relative">
                        <Mail className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
                        <Input
                          id="contact-email"
                          type="email"
                          placeholder="your@email.com"
                          className="pl-10"
                          value={contactForm.email}
                          onChange={(e) => setContactForm({...contactForm, email: e.target.value})}
                          required
                        />
                      </div>
                    </div>
                  </div>
                  
                  <div className="grid md:grid-cols-2 gap-4">
                    <div>
                      <Label htmlFor="contact-subject">Subject *</Label>
                      <div className="relative">
                        <MessageSquare className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
                        <Input
                          id="contact-subject"
                          type="text"
                          placeholder="What's this about?"
                          className="pl-10"
                          value={contactForm.subject}
                          onChange={(e) => setContactForm({...contactForm, subject: e.target.value})}
                          required
                        />
                      </div>
                    </div>
                    <div>
                      <Label htmlFor="contact-phone">Phone (Optional)</Label>
                      <div className="relative">
                        <Phone className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
                        <Input
                          id="contact-phone"
                          type="tel"
                          placeholder="+1 (555) 123-4567"
                          className="pl-10"
                          value={contactForm.phone}
                          onChange={(e) => setContactForm({...contactForm, phone: e.target.value})}
                        />
                      </div>
                    </div>
                  </div>
                  
                  <div>
                    <Label htmlFor="contact-message">Message *</Label>
                    <Textarea
                      id="contact-message"
                      placeholder="Tell us more about your question or concern..."
                      className="min-h-[120px]"
                      value={contactForm.message}
                      onChange={(e) => setContactForm({...contactForm, message: e.target.value})}
                      required
                    />
                  </div>
                  
                  <Button 
                    type="submit" 
                    className="w-full bg-emerald-600 hover:bg-emerald-700"
                    disabled={isSubmittingContact}
                  >
                    {isSubmittingContact ? "Sending..." : "Send Message"}
                    <MessageSquare className="ml-2 h-4 w-4" />
                  </Button>
                </form>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="py-16 bg-white">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Frequently Asked Questions
          </h2>
          <div className="max-w-3xl mx-auto">
            <Accordion type="single" collapsible>
              <AccordionItem value="shipping">
                <AccordionTrigger className="text-left">
                  What are your shipping options and delivery times?
                </AccordionTrigger>
                <AccordionContent className="text-gray-600">
                  We offer free standard shipping on orders over $50, which typically takes 3-5 business days. 
                  Express shipping is available for $9.99 and arrives in 1-2 business days. International shipping is available to most countries.
                </AccordionContent>
              </AccordionItem>
              
              <AccordionItem value="returns">
                <AccordionTrigger className="text-left">
                  What is your return and refund policy?
                </AccordionTrigger>
                <AccordionContent className="text-gray-600">
                  We offer a 60-day money-back guarantee on all products. If you're not completely satisfied, 
                  return the unused portion for a full refund. No questions asked, no hassle returns.
                </AccordionContent>
              </AccordionItem>
              
              <AccordionItem value="safety">
                <AccordionTrigger className="text-left">
                  Are your vitamins safe and what ingredients do you use?
                </AccordionTrigger>
                <AccordionContent className="text-gray-600">
                  All our vitamins are made with premium, natural ingredients and are third-party tested for purity and potency. 
                  We use no artificial colors, preservatives, or fillers. Our facilities are FDA-registered and follow strict GMP guidelines.
                </AccordionContent>
              </AccordionItem>
            </Accordion>
          </div>
        </div>
      </section>

      {/* Newsletter Signup */}
      <section className="py-16 bg-emerald-600 text-white">
        <div className="container mx-auto px-4">
          <div className="max-w-2xl mx-auto text-center">
            <h2 className="text-3xl font-bold mb-4">Stay Updated on Health Tips</h2>
            <p className="text-xl text-emerald-100 mb-8">
              Get exclusive wellness content and special offers delivered to your inbox
            </p>
            <form onSubmit={handleNewsletterSubmit} className="flex flex-col sm:flex-row gap-4">
              <Input
                type="text"
                placeholder="Your name (optional)"
                className="flex-1 bg-white text-gray-900"
                value={newsletterName}
                onChange={(e) => setNewsletterName(e.target.value)}
              />
              <Input
                type="email"
                placeholder="Enter your email address"
                className="flex-1 bg-white text-gray-900"
                value={newsletterEmail}
                onChange={(e) => setNewsletterEmail(e.target.value)}
                required
              />
              <Button 
                type="submit" 
                className="bg-white text-emerald-600 hover:bg-emerald-50 px-8"
                disabled={isSubscribing}
              >
                {isSubscribing ? "Subscribing..." : "Subscribe"}
                <Mail className="ml-2 h-4 w-4" />
              </Button>
            </form>
          </div>
        </div>
      </section>

      {/* Copy Link Section */}
      <section className="py-12 bg-white border-t border-emerald-100">
        <div className="container mx-auto px-4">
          <div className="max-w-2xl mx-auto text-center">
            <h3 className="text-xl font-semibold text-gray-900 mb-4">Share This Amazing Deal</h3>
            <div className="flex gap-2 mb-4">
              <Input 
                value={affiliateLink}
                readOnly
                className="flex-1"
              />
              <Button 
                onClick={handleCopyLink}
                variant="outline"
                className="px-4"
              >
                <Copy className="h-4 w-4 mr-2" />
                {copySuccess ? 'Copied!' : 'Copy'}
              </Button>
            </div>
            <div className="flex justify-center gap-4">
              <Button 
                onClick={() => shareOnSocial('twitter')}
                variant="outline"
                size="sm"
                className="bg-blue-50 hover:bg-blue-100 text-blue-600 border-blue-200"
              >
                <Twitter className="h-4 w-4 mr-2" />
                Share on Twitter
              </Button>
              <Button 
                onClick={() => shareOnSocial('facebook')}
                variant="outline" 
                size="sm"
                className="bg-blue-50 hover:bg-blue-100 text-blue-600 border-blue-200"
              >
                <Facebook className="h-4 w-4 mr-2" />
                Share on Facebook
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="py-16 bg-emerald-600 text-white">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-3xl font-bold mb-4">Ready to Transform Your Health?</h2>
          <p className="text-xl text-emerald-100 mb-8">
            Join thousands who've already discovered the EcoWise difference
          </p>
          <Button 
            size="lg"
            className="bg-white text-emerald-600 hover:bg-emerald-50 px-8 py-4 text-lg font-semibold transition-all duration-300 transform hover:scale-105 shadow-lg"
            onClick={handleCtaClick}
          >
            Start Your Wellness Journey Today
            <ChevronRight className="ml-2 h-5 w-5" />
          </Button>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-8">
        <div className="container mx-auto px-4">
          <div className="text-center">
            <div className="flex items-center justify-center space-x-2 mb-4">
              <Leaf className="h-6 w-6 text-emerald-400" />
              <span className="text-xl font-bold">EcoWise Vitamins</span>
            </div>
            <p className="text-gray-400 mb-4">
              Premium natural vitamins for a healthier you
            </p>
            
            {/* Affiliate Disclosure - Bottom */}
            <div className="border-t border-gray-700 pt-4">
              <p className="text-sm text-gray-400">
                <Shield className="inline h-4 w-4 mr-1" />
                Affiliate Disclosure: We may earn a commission from purchases made through our links at no additional cost to you.
              </p>
              <p className="text-xs text-gray-500 mt-2">
                © 2025 EcoWise Vitamins Affiliate Partner. All rights reserved.
              </p>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;