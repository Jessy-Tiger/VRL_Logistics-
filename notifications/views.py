from rest_framework import viewsets, status  # type: ignore
from rest_framework.decorators import action  # type: ignore
from rest_framework.response import Response  # type: ignore
from rest_framework.permissions import IsAuthenticated  # type: ignore
from django.conf import settings
from django.core.cache import cache
import os
import time
import random
import requests  # type: ignore
from typing import Any, Dict, Optional, List, cast

# Try to import new google.genai library, fall back to old one
genai = None
use_new_genai: Optional[bool] = None
try:
    import google.genai as _genai  # type: ignore
    genai = _genai
    use_new_genai = True
except Exception:
    try:
        import google.generativeai as _genai  # type: ignore
        genai = _genai
        use_new_genai = False
    except Exception:
        genai = None
        use_new_genai = None

from notifications.models import Notification, ChatHistory
from notifications.serializers import NotificationSerializer, ChatHistorySerializer

# Rate limiting configuration
RATE_LIMIT_REQUESTS_PER_MINUTE = 10  # Max requests per user per minute
RATE_LIMIT_REQUESTS_PER_HOUR = 100  # Max requests per user per hour
REQUEST_TIMEOUT = 30  # Seconds
RETRY_ATTEMPTS = 2  # Number of retries for failed requests
RETRY_DELAY = 1  # Initial retry delay in seconds

# Free API Configuration
HUGGINGFACE_API_KEY = os.getenv('HUGGINGFACE_API_KEY', '')
TOGETHER_API_KEY = os.getenv('TOGETHER_API_KEY', '')
GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self) -> Any:
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')
    
    @action(detail=True, methods=['patch'])
    def mark_as_read(self, request: Any, pk: Optional[int] = None) -> Response:
        """Mark notification as read"""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        
        return Response(
            NotificationSerializer(notification).data,
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request: Any) -> Response:
        """Get count of unread notifications"""
        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        
        return Response(
            {'unread_count': count},
            status=status.HTTP_200_OK
        )


# Free API Helper Methods
def call_huggingface_api(prompt: str) -> Optional[str]:
    """Call HuggingFace Inference API (free tier)"""
    if not HUGGINGFACE_API_KEY:
        return None
    
    try:
        url = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"
        headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
        payload: Dict[str, Any] = {
            "inputs": prompt,
            "parameters": {"max_length": 200, "temperature": 0.7}
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=REQUEST_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:  # type: ignore
                dlist: List[Dict[str, Any]] = cast(List[Dict[str, Any]], data)
                return dlist[0].get('generated_text', '').strip()
        return None
    except Exception as e:
        print(f"[HUGGINGFACE_ERROR] {str(e)}")
        return None


def call_together_api(prompt: str) -> Optional[str]:
    """Call Together AI API (free credits)"""
    if not TOGETHER_API_KEY:
        return None
    
    try:
        url = "https://api.together.xyz/inference"
        headers = {
            "Authorization": f"Bearer {TOGETHER_API_KEY}",
            "Content-Type": "application/json"
        }
        payload: Dict[str, Any] = {
            "model": "mistralai/Mistral-7B-Instruct-v0.1",
            "prompt": prompt,
            "max_tokens": 200,
            "temperature": 0.7
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=REQUEST_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            output = cast(Dict[str, Any], data).get('output', {})
            if isinstance(output, dict):
                return cast(Dict[str, Any], output).get('choices', [{}])[0].get('text', '').strip()
        return None
    except Exception as e:
        print(f"[TOGETHER_ERROR] {str(e)}")
        return None


def call_groq_api(prompt: str) -> Optional[str]:
    """Call Groq API (free tier, very fast)"""
    if not GROQ_API_KEY:
        return None
    
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        payload: Dict[str, Any] = {
            "model": "mixtral-8x7b-32768",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 200,
            "temperature": 0.7
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=REQUEST_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict):
                choices = cast(List[Dict[str, Any]], data.get('choices', []))  # type: ignore
            else:
                choices = []
            if choices:
                return choices[0].get('message', {}).get('content', '').strip()  # type: ignore
        return None
    except Exception as e:
        print(f"[GROQ_ERROR] {str(e)}")
        return None


class ChatbotViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    
    def _check_rate_limit(self, user: Any) -> tuple[bool, Optional[str]]:
        """Check if user has exceeded rate limits"""
        user_id = user.id
        
        # Check per-minute limit
        minute_key = f"chatbot_requests_minute_{user_id}"
        minute_count = cache.get(minute_key, 0)
        if minute_count >= RATE_LIMIT_REQUESTS_PER_MINUTE:
            return False, "You've reached the maximum requests per minute. Please wait a moment before sending another message."
        
        # Check per-hour limit
        hour_key = f"chatbot_requests_hour_{user_id}"
        hour_count = cache.get(hour_key, 0)
        if hour_count >= RATE_LIMIT_REQUESTS_PER_HOUR:
            return False, "You've reached the maximum requests per hour. Please try again later."
        
        # Increment counters
        cache.set(minute_key, minute_count + 1, 60)  # Expire in 60 seconds
        cache.set(hour_key, hour_count + 1, 3600)  # Expire in 1 hour
        
        return True, None
    
    @action(detail=False, methods=['post'])
    def chat(self, request: Any) -> Response:
        """Send message to Gemini chatbot and get response"""
        message = request.data.get('message')  # type: ignore
        
        if not message:
            return Response(
                {'error': 'message is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check rate limits
        allowed, error_msg = self._check_rate_limit(request.user)
        if not allowed:
            return Response(
                {'error': error_msg},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        
        # Save user message to history
        ChatHistory.objects.create(
            user=request.user,
            message=message,
            sender='user'
        )
        
        # Get chat history for context (last 10 messages)
        all_history = ChatHistory.objects.filter(
            user=request.user
        ).order_by('timestamp')
        # Use list slicing instead of queryset negative indexing
        chat_history = list(all_history[max(0, all_history.count()-10):])
        
        # Build context from chat history
        context = "You are a helpful VRL Logistics customer support assistant. Help with: order tracking, delivery questions, complaints, pickup status. Be helpful and concise.\n\n"
        for chat in chat_history:
            if chat.sender == 'user':
                context += f"Customer: {chat.message}\n"
            else:
                context += f"Support: {chat.message}\n"
        
        context += f"Customer: {message}\nSupport:"
        
        # Generate response with intelligent fallback chain
        # Priority: Free APIs → Gemini → Mock
        ai_response = None
        source = 'mock'
        
        # Try free APIs first (Groq > Together > HuggingFace)
        if GROQ_API_KEY:
            print("[TRYING_GROQ] Attempting Groq API (fastest free option)...")
            ai_response = call_groq_api(context)
            if ai_response:
                source = 'groq'
                print("[SUCCESS_GROQ] Got response from Groq")
        
        if not ai_response and TOGETHER_API_KEY:
            print("[TRYING_TOGETHER] Attempting Together AI API...")
            ai_response = call_together_api(context)
            if ai_response:
                source = 'together'
                print("[SUCCESS_TOGETHER] Got response from Together AI")
        
        if not ai_response and HUGGINGFACE_API_KEY:
            print("[TRYING_HUGGINGFACE] Attempting HuggingFace API...")
            ai_response = call_huggingface_api(context)
            if ai_response:
                source = 'huggingface'
                print("[SUCCESS_HUGGINGFACE] Got response from HuggingFace")
        
        # Fall back to Gemini if free APIs unavailable
        if not ai_response and settings.GEMINI_API_KEY:
            print("[TRYING_GEMINI] Attempting Gemini API...")
            for attempt in range(RETRY_ATTEMPTS + 1):
                try:
                    ai_response = self._call_gemini_api(context)
                    if ai_response:
                        source = 'gemini'
                        print("[SUCCESS_GEMINI] Got response from Gemini")
                        break
                except Exception as e:
                    error_str = str(e)
                    print(f"Gemini API error (attempt {attempt + 1}/{RETRY_ATTEMPTS + 1}): {error_str}")
                    
                    # Check if it's a quota error
                    if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                        print("[QUOTA_EXHAUSTED] Gemini quota exceeded, using mock")
                        break
                    
                    # For other errors, retry with exponential backoff
                    if attempt < RETRY_ATTEMPTS:
                        wait_time = RETRY_DELAY * (2 ** attempt) + random.uniform(0, 1)
                        time.sleep(wait_time)
        
        # Final fallback to mock response
        if not ai_response:
            print("[USING_MOCK] All AI APIs unavailable, using intelligent mock response")
            ai_response = self._get_mock_response(message)
            source = 'mock'
        
        # Ensure we have a response
        if not ai_response:
            ai_response = "I apologize, but I'm experiencing technical difficulties. Please try again later or contact support@vrllogistics.com"
        
        # Save AI response to history
        chat_entry = ChatHistory.objects.create(
            user=request.user,
            message=ai_response,
            sender='gemini'
        )
        
        return Response(
            {
                'message': message,
                'response': ai_response,
                'timestamp': chat_entry.timestamp.isoformat(),
                'source': source
            },
            status=status.HTTP_200_OK
        )
    
    def _call_gemini_api(self, context: str) -> Optional[str]:
        """Call Gemini API with new or old library with timeout and retry logic"""
        if not genai or not settings.GEMINI_API_KEY:
            return None
        
        try:
            if use_new_genai:
                # New google.genai library - ignore types for dynamic client
                client = genai.Client(api_key=settings.GEMINI_API_KEY)  # type: ignore
                response = client.models.generate_content(  # type: ignore
                    model='gemini-2.0-flash',
                    contents=context
                )  # type: ignore
                return response.text.strip()  # type: ignore
            else:
                # Old google.generativeai library - ignore types for dynamic model
                genai.configure(api_key=settings.GEMINI_API_KEY)  # type: ignore
                model = genai.GenerativeModel('gemini-pro')  # type: ignore
                response = model.generate_content(context)  # type: ignore
                return response.text.strip()  # type: ignore
        except Exception as e:
            error_msg = str(e)
            # Log detailed error information
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                print(f"[QUOTA_EXHAUSTED] Gemini API quota exceeded. Falling back to mock responses.")
            elif "timeout" in error_msg.lower():
                print(f"[TIMEOUT] Gemini API request timeout. Retrying...")
            else:
                print(f"[API_ERROR] Gemini API error: {error_msg[:200]}")
            raise Exception(f"Gemini API error: {error_msg}")
    
    def _get_mock_response(self, user_message: str) -> str:
        """Generate mock response for testing and fallback"""
        user_msg_lower = user_message.lower()  # type: ignore
        
        # Order tracking responses
        if any(word in user_msg_lower for word in ['track', 'order', 'pickup', 'status', 'where']):
            return "Thank you for your inquiry! To track your order, I'll need your order number. Could you please provide your pickup request ID? You can find it in your confirmation email or in the 'My Pickups' section of your dashboard."
        
        # Delivery/delivery time responses
        elif any(word in user_msg_lower for word in ['deliver', 'time', 'when', 'arrive', 'schedule']):
            return "Delivery timing depends on your location and current queue. Typically, pickups are scheduled within 24-48 hours. You can see your estimated pickup time in the 'My Pickups' section. Would you like help with anything else?"
        
        # Complaints/issues
        elif any(word in user_msg_lower for word in ['problem', 'issue', 'complaint', 'wrong', 'damaged', 'lost']):
            return "I'm sorry to hear you're experiencing an issue. Please provide details about what happened, and I'll help you resolve it. If needed, I can escalate your case to our support team. What specifically went wrong?"
        
        # General help/greeting
        elif any(word in user_msg_lower for word in ['hello', 'hi', 'help', 'can you', 'how', 'what']):
            return "Hello! Welcome to VRL Logistics customer support. I'm here to help with tracking orders, delivery questions, scheduling pickups, and resolving any issues. How can I assist you today?"
        
        # Default response
        else:
            return f"Thank you for your message. I understand you're asking about: '{user_message}'. For specific inquiries, please provide more details or contact our support team at support@vrllogistics.com. What can I help you with?"
    
    @action(detail=False, methods=['get'])
    def history(self, request: Any) -> Response:
        """Get chat history for current user"""
        chat_history = ChatHistory.objects.filter(
            user=request.user
        ).order_by('timestamp')
        
        serializer = ChatHistorySerializer(chat_history, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
