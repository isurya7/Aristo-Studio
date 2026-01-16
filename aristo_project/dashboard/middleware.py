# dashboard/middleware.py
import time
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin
from aristo.models import WebsiteVisit, PageView, Event
import uuid

class AnalyticsMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Skip tracking for dashboard and admin pages
        if not request.path.startswith('/dashboard/') and not request.path.startswith('/admin/'):
            request.analytics_start_time = time.time()
            
            # Get or create session ID
            if 'session_id' not in request.session:
                request.session['session_id'] = str(uuid.uuid4())
                is_new_session = True
            else:
                is_new_session = False
            
            request.session_id = request.session['session_id']
            request.is_new_session = is_new_session
    
    def process_response(self, request, response):
        # Check if we should track this request
        if hasattr(request, 'analytics_start_time'):
            time_spent = int(time.time() - request.analytics_start_time)
            
            # Get client IP
            ip = self.get_client_ip(request)
            
            # Create or update visit record
            try:
                visit, created = WebsiteVisit.objects.update_or_create(
                    session_id=request.session_id,
                    defaults={
                        'ip_address': ip,
                        'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                        'referrer': request.META.get('HTTP_REFERER', ''),
                        'page_url': request.build_absolute_uri(),
                        'page_title': self.get_page_title(response),
                        'time_spent': time_spent,
                        'is_new_session': request.is_new_session,
                        'timestamp': timezone.now()
                    }
                )
                
                # Track page view
                PageView.objects.create(
                    visit=visit,
                    page_url=request.build_absolute_uri(),
                    page_title=self.get_page_title(response),
                    timestamp=timezone.now()
                )
            except Exception as e:
                # Log error but don't crash the app
                print(f"Analytics error: {e}")
        
        return response
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def get_page_title(self, response):
        # Extract title from HTML if possible
        if hasattr(response, 'content') and hasattr(response.content, 'decode'):
            try:
                content = response.content.decode('utf-8', errors='ignore')
                title_start = content.find('<title>')
                title_end = content.find('</title>')
                if title_start != -1 and title_end != -1:
                    return content[title_start + 7:title_end]
            except:
                pass
        return 'Untitled Page'