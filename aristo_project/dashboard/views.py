from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse, HttpResponse
from django.db.models import Count, Sum, Avg, Q, F
from django.db.models.functions import TruncDate, TruncMonth, TruncWeek, ExtractHour
from django.utils import timezone
from django.core.paginator import Paginator
from aristo.models import Lead, CareerApplication, Project, BlogPost, WebsiteVisit, PageView, Event, Conversion
import json
from datetime import datetime, timedelta
from django.urls import reverse
from django.views.decorators.http import require_POST
import csv
from django.db.models.functions import TruncDate, TruncMonth, TruncWeek

@login_required
def dashboard_home(request):
    total_leads = Lead.objects.count()
    new_leads = Lead.objects.filter(status='new').count()
    total_applications = CareerApplication.objects.count()
    total_projects = Project.objects.count()
    
    recent_leads = Lead.objects.order_by('-created_at')[:5]
    recent_applications = CareerApplication.objects.order_by('-applied_at')[:5]
    
    # Notification counts for all pages
    new_leads_count = Lead.objects.filter(status='new').count()
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    context = {
        'total_leads': total_leads,
        'new_leads': new_leads,
        'total_applications': total_applications,
        'total_projects': total_projects,
        'recent_leads': recent_leads,
        'recent_applications': recent_applications,
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
    }
    
    # Store in session for base template
    request.session['new_leads_count'] = new_leads_count
    request.session['new_applications_count'] = new_applications_count
    
    return render(request, 'dashboard/index.html', context)

def dashboard_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard_home')
        else:
            return render(request, 'dashboard/login.html', {'error': 'Invalid credentials'})
    
    return render(request, 'dashboard/login.html')

@login_required
def dashboard_logout(request):
    logout(request)
    return redirect('dashboard_login')

@login_required
def leads_list(request):
    # Get filter parameters
    status_filter = request.GET.get('status', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    # Start with all leads
    leads = Lead.objects.all().order_by('-created_at')
    
    # Apply filters
    if status_filter:
        leads = leads.filter(status=status_filter)
    
    if date_from:
        leads = leads.filter(created_at__date__gte=date_from)
    
    if date_to:
        leads = leads.filter(created_at__date__lte=date_to)
    
    # Pagination
    paginator = Paginator(leads, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Handle delete action
    if request.method == 'POST' and 'delete_id' in request.POST:
        lead_id = request.POST.get('delete_id')
        lead = get_object_or_404(Lead, id=lead_id)
        lead.delete()
        return redirect('leads_list')
    
    # Notification counts
    new_leads_count = Lead.objects.filter(status='new').count()
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    context = {
        'leads': page_obj,
        'status_filter': status_filter,
        'date_from': date_from,
        'date_to': date_to,
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
    }
    
    request.session['new_leads_count'] = new_leads_count
    request.session['new_applications_count'] = new_applications_count
    
    return render(request, 'dashboard/leads.html', context)

@login_required
def lead_detail(request, id):
    lead = get_object_or_404(Lead, id=id)
    
    if request.method == 'POST':
        if 'update_status' in request.POST:
            status = request.POST.get('status')
            notes = request.POST.get('notes', '')
            lead.status = status
            lead.save()
            
            # Store notes in session (in a real app, you'd save this to a model)
            request.session[f'lead_{id}_notes'] = notes
            
            return redirect('lead_detail', id=id)
        elif 'delete' in request.POST:
            lead.delete()
            return redirect('leads_list')
    
    # Get saved notes
    notes = request.session.get(f'lead_{id}_notes', '')
    
    # Notification counts
    new_leads_count = Lead.objects.filter(status='new').count()
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    context = {
        'lead': lead,
        'notes': notes,
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
    }
    
    request.session['new_leads_count'] = new_leads_count
    request.session['new_applications_count'] = new_applications_count
    
    return render(request, 'dashboard/lead_detail.html', context)

@login_required
def applications_list(request):
    # Get filter parameters
    job_type_filter = request.GET.get('job_type', '')
    experience_filter = request.GET.get('experience', '')
    date_from = request.GET.get('date_from', '')
    
    # Start with all applications
    applications = CareerApplication.objects.all().order_by('-applied_at')
    
    # Apply filters
    if job_type_filter:
        applications = applications.filter(job_type=job_type_filter)
    
    if experience_filter:
        if experience_filter == '0-2':
            applications = applications.filter(years_experience__lte=2)
        elif experience_filter == '3-5':
            applications = applications.filter(years_experience__gte=3, years_experience__lte=5)
        elif experience_filter == '6-10':
            applications = applications.filter(years_experience__gte=6, years_experience__lte=10)
        elif experience_filter == '10+':
            applications = applications.filter(years_experience__gte=10)
    
    if date_from:
        applications = applications.filter(applied_at__date__gte=date_from)
    
    # Pagination
    paginator = Paginator(applications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Handle delete action
    if request.method == 'POST' and 'delete_id' in request.POST:
        app_id = request.POST.get('delete_id')
        application = get_object_or_404(CareerApplication, id=app_id)
        application.delete()
        return redirect('applications_list')
    
    # Notification counts
    new_leads_count = Lead.objects.filter(status='new').count()
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    context = {
        'applications': page_obj,
        'job_type_filter': job_type_filter,
        'experience_filter': experience_filter,
        'date_from': date_from,
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
    }
    
    request.session['new_leads_count'] = new_leads_count
    request.session['new_applications_count'] = new_applications_count
    
    return render(request, 'dashboard/applications.html', context)

@login_required
def application_detail(request, id):
    application = get_object_or_404(CareerApplication, id=id)
    
    if request.method == 'POST':
        if 'save_notes' in request.POST:
            notes = request.POST.get('notes', '')
            # Store notes in session (in a real app, you'd save this to a model)
            request.session[f'app_{id}_notes'] = notes
            return redirect('application_detail', id=id)
        elif 'delete' in request.POST:
            application.delete()
            return redirect('applications_list')
    
    # Get saved notes
    notes = request.session.get(f'app_{id}_notes', '')
    
    # Notification counts
    new_leads_count = Lead.objects.filter(status='new').count()
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    context = {
        'application': application,
        'notes': notes,
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
    }
    
    request.session['new_leads_count'] = new_leads_count
    request.session['new_applications_count'] = new_applications_count
    
    return render(request, 'dashboard/application_detail.html', context)

@login_required
def download_resume(request, id):
    application = get_object_or_404(CareerApplication, id=id)
    response = HttpResponse(application.resume.read(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{application.name}_resume.pdf"'
    return response

@login_required
def projects_manage(request):
    projects = Project.objects.all().order_by('-created_at')
    
    # Notification counts
    new_leads_count = Lead.objects.filter(status='new').count()
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    context = {
        'projects': projects,
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
    }
    
    request.session['new_leads_count'] = new_leads_count
    request.session['new_applications_count'] = new_applications_count
    
    return render(request, 'dashboard/projects_manage.html', context)

@login_required
def blog_manage(request):
    posts = BlogPost.objects.all().order_by('-created_at')
    
    # Notification counts
    new_leads_count = Lead.objects.filter(status='new').count()
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    context = {
        'posts': posts,
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
    }
    
    request.session['new_leads_count'] = new_leads_count
    request.session['new_applications_count'] = new_applications_count
    
    return render(request, 'dashboard/blog_manage.html', context)

@login_required
def analytics_dashboard(request):
    # Date ranges
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    year_ago = today - timedelta(days=365)
    
    # Basic metrics
    total_visits = WebsiteVisit.objects.count()
    unique_visitors = WebsiteVisit.objects.values('session_id').distinct().count()
    avg_time_on_site = WebsiteVisit.objects.aggregate(avg=Avg('time_spent'))['avg'] or 0
    
    # Calculate bounce rate (single page visits)
    single_page_visits = WebsiteVisit.objects.annotate(
        page_count=Count('page_views')
    ).filter(page_count=1).count()
    bounce_rate = (single_page_visits / total_visits * 100) if total_visits > 0 else 0
    
    # Traffic sources
    traffic_sources = WebsiteVisit.objects.exclude(referrer='').values('referrer').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Add direct/unknown source
    direct_visits = WebsiteVisit.objects.filter(Q(referrer='') | Q(referrer__isnull=True)).count()
    if direct_visits > 0:
        traffic_sources = list(traffic_sources)
        traffic_sources.insert(0, {'referrer': 'Direct/Unknown', 'count': direct_visits})
    
    # Popular pages (last 30 days)
    popular_pages = PageView.objects.filter(
        timestamp__date__gte=month_ago
    ).values('page_title', 'page_url').annotate(
        views=Count('id')
    ).order_by('-views')[:10]
    
    # Conversions
    conversions_by_type = Conversion.objects.values('conversion_type').annotate(
        count=Count('id'),
        total_revenue=Sum('revenue')
    )
    
    # Lead conversion rate
    total_leads = Lead.objects.count()
    converted_leads = Lead.objects.filter(status='converted').count()
    lead_conversion_rate = (converted_leads / total_leads * 100) if total_leads > 0 else 0
    
    # Time-based data for charts
    visits_by_date = WebsiteVisit.objects.filter(
        timestamp__date__gte=week_ago
    ).annotate(
        date=TruncDate('timestamp')
    ).values('date').annotate(
        count=Count('id')
    ).order_by('date')
    
    conversions_by_date = Conversion.objects.filter(
        timestamp__date__gte=week_ago
    ).annotate(
        date=TruncDate('timestamp')
    ).values('date').annotate(
        count=Count('id')
    ).order_by('date')
    
    # Top referring domains
    def extract_domain(url):
        if not url or url == 'Direct/Unknown':
            return 'Direct/Unknown'
        from urllib.parse import urlparse
        parsed = urlparse(url)
        return parsed.netloc.replace('www.', '') if parsed.netloc else 'Unknown'
    
    referring_domains = {}
    for source in traffic_sources:
        domain = extract_domain(source['referrer'])
        if domain in referring_domains:
            referring_domains[domain] += source['count']
        else:
            referring_domains[domain] = source['count']
    
    # Notification counts
    new_leads_count = Lead.objects.filter(status='new').count()
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    # Prepare context
    context = {
        'total_visits': total_visits,
        'unique_visitors': unique_visitors,
        'avg_time_on_site': int(avg_time_on_site),
        'bounce_rate': round(bounce_rate, 1),
        'traffic_sources': traffic_sources,
        'popular_pages': popular_pages,
        'conversions_by_type': conversions_by_type,
        'total_leads': total_leads,
        'converted_leads': converted_leads,
        'lead_conversion_rate': round(lead_conversion_rate, 1),
        'visits_by_date': list(visits_by_date),
        'conversions_by_date': list(conversions_by_date),
        'referring_domains': sorted(referring_domains.items(), key=lambda x: x[1], reverse=True)[:10],
        'today': today,
        'week_ago': week_ago,
        'month_ago': month_ago,
        'year_ago': year_ago,
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
    }
    
    request.session['new_leads_count'] = new_leads_count
    request.session['new_applications_count'] = new_applications_count
    
    return render(request, 'dashboard/analytics.html', context)

@login_required
def analytics_data(request, period='7d'):
    """API endpoint for chart data"""
    today = timezone.now().date()
    
    if period == '7d':
        start_date = today - timedelta(days=7)
        trunc_func = TruncDate
        date_format = '%Y-%m-%d'
    elif period == '30d':
        start_date = today - timedelta(days=30)
        trunc_func = TruncDate
        date_format = '%Y-%m-%d'
    elif period == '90d':
        start_date = today - timedelta(days=90)
        trunc_func = TruncWeek
        date_format = 'Week %W'
    elif period == '1y':
        start_date = today - timedelta(days=365)
        trunc_func = TruncMonth
        date_format = '%b %Y'
    else:
        start_date = today - timedelta(days=7)
        trunc_func = TruncDate
        date_format = '%Y-%m-%d'
    
    # Visits data
    visits_data = WebsiteVisit.objects.filter(
        timestamp__date__gte=start_date
    ).annotate(
        period=trunc_func('timestamp')
    ).values('period').annotate(
        visits=Count('id'),
        unique_visitors=Count('session_id', distinct=True),
        avg_time=Avg('time_spent')
    ).order_by('period')
    
    # Conversions data
    conversions_data = Conversion.objects.filter(
        timestamp__date__gte=start_date
    ).annotate(
        period=trunc_func('timestamp')
    ).values('period').annotate(
        conversions=Count('id'),
        revenue=Sum('revenue')
    ).order_by('period')
    
    # Lead data
    lead_data = Lead.objects.filter(
        created_at__date__gte=start_date
    ).annotate(
        period=trunc_func('created_at')
    ).values('period').annotate(
        leads=Count('id'),
        converted=Count('id', filter=Q(status='converted'))
    ).order_by('period')
    
    # Format dates for JSON
    def format_period(data, date_format):
        formatted_data = []
        for item in data:
            if item['period']:
                if date_format == 'Week %W':
                    week_num = item['period'].strftime('%W')
                    item['period'] = f"Week {week_num}"
                elif date_format == '%b %Y':
                    item['period'] = item['period'].strftime('%b %Y')
                else:
                    item['period'] = item['period'].strftime('%Y-%m-%d')
            else:
                item['period'] = 'Unknown'
            formatted_data.append(item)
        return formatted_data
    
    # Get conversions by type for pie chart
    conversions_by_type = Conversion.objects.filter(
        timestamp__date__gte=start_date
    ).values('conversion_type').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Get lead status for pie chart
    lead_status = Lead.objects.values('status').annotate(
        count=Count('id')
    ).order_by('-count')
    
    response_data = {
        'visits': format_period(list(visits_data), date_format),
        'conversions': format_period(list(conversions_data), date_format),
        'leads': format_period(list(lead_data), date_format),
        'conversions_by_type': list(conversions_by_type),
        'lead_status': list(lead_status),
        'period': period,
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': today.strftime('%Y-%m-%d'),
    }
    
    return JsonResponse(response_data)

@login_required
def analytics_realtime(request):
    """Real-time analytics data"""
    now = timezone.now()
    five_minutes_ago = now - timedelta(minutes=5)
    today = now.date()
    
    # Current active users (last 5 minutes)
    active_users = WebsiteVisit.objects.filter(
        timestamp__gte=five_minutes_ago
    ).count()
    
    # Today's stats
    today_visits = WebsiteVisit.objects.filter(
        timestamp__date=today
    ).count()
    
    today_conversions = Conversion.objects.filter(
        timestamp__date=today
    ).count()
    
    today_leads = Lead.objects.filter(
        created_at__date=today
    ).count()
    
    # Current visitors by page (last 5 minutes)
    current_pages = PageView.objects.filter(
        timestamp__gte=five_minutes_ago
    ).values('page_title').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Recent events (last 10 minutes)
    recent_events = Event.objects.filter(
        timestamp__gte=now - timedelta(minutes=10)
    ).order_by('-timestamp')[:10]
    
    data = {
        'active_users': active_users,
        'today_visits': today_visits,
        'today_conversions': today_conversions,
        'today_leads': today_leads,
        'recent_events': [
            {
                'type': event.get_event_type_display(),
                'time': event.timestamp.strftime('%H:%M:%S'),
                'data': event.event_data
            }
            for event in recent_events
        ],
        'current_pages': [
            {
                'page_title': page['page_title'] or 'Unknown Page',
                'count': page['count']
            }
            for page in current_pages
        ],
        'server_time': now.strftime('%H:%M:%S'),
    }
    
    return JsonResponse(data)

@login_required
def analytics_export(request, format='json'):
    """Export analytics data"""
    if format == 'json':
        # Get date range from request or use default (last 30 days)
        days = int(request.GET.get('days', 30))
        start_date = timezone.now().date() - timedelta(days=days)
        
        data = {
            'summary': {
                'total_visits': WebsiteVisit.objects.count(),
                'total_conversions': Conversion.objects.count(),
                'total_revenue': Conversion.objects.aggregate(total=Sum('revenue'))['total'] or 0,
                'avg_session_duration': WebsiteVisit.objects.aggregate(avg=Avg('time_spent'))['avg'] or 0,
                'unique_visitors': WebsiteVisit.objects.values('session_id').distinct().count(),
            },
            'time_period': {
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': timezone.now().date().strftime('%Y-%m-%d'),
                'days': days
            },
            'traffic_sources': list(WebsiteVisit.objects.filter(
                timestamp__date__gte=start_date
            ).values('referrer').annotate(
                count=Count('id')
            ).order_by('-count')[:20]),
            'popular_pages': list(PageView.objects.filter(
                timestamp__date__gte=start_date
            ).values('page_title', 'page_url').annotate(
                views=Count('id')
            ).order_by('-views')[:20]),
            'conversions': list(Conversion.objects.filter(
                timestamp__date__gte=start_date
            ).values(
                'conversion_type', 'revenue', 'timestamp'
            ).order_by('-timestamp')),
        }
        return JsonResponse(data)
    elif format == 'csv':
        # Create CSV response
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="analytics_export.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Date', 'Visits', 'Unique Visitors', 'Conversions', 'Leads'])
        
        # Get data for last 30 days
        start_date = timezone.now().date() - timedelta(days=30)
        
        # Generate daily data
        for i in range(30):
            date = start_date + timedelta(days=i)
            
            visits = WebsiteVisit.objects.filter(timestamp__date=date).count()
            unique = WebsiteVisit.objects.filter(timestamp__date=date).values('session_id').distinct().count()
            conversions = Conversion.objects.filter(timestamp__date=date).count()
            leads = Lead.objects.filter(created_at__date=date).count()
            
            writer.writerow([date.strftime('%Y-%m-%d'), visits, unique, conversions, leads])
        
        return response
    
    return JsonResponse({'error': 'Format not supported'}, status=400)

@login_required
def get_notifications(request):
    """Get notifications for the dashboard"""
    # New leads in last 7 days
    new_leads_count = Lead.objects.filter(status='new').count()
    
    # New applications in last 7 days
    new_applications_count = CareerApplication.objects.filter(
        applied_at__gte=timezone.now() - timedelta(days=7)
    ).count()
    
    # Recent notifications
    recent_leads = Lead.objects.filter(status='new').order_by('-created_at')[:5]
    recent_applications = CareerApplication.objects.order_by('-applied_at')[:5]
    
    notifications = []
    
    # Add lead notifications
    for lead in recent_leads:
        notifications.append({
            'type': 'lead',
            'message': f'New lead from {lead.name}',
            'time': lead.created_at.strftime('%Y-%m-%d %H:%M'),
            'url': reverse('lead_detail', args=[lead.id])
        })
    
    # Add application notifications
    for app in recent_applications:
        notifications.append({
            'type': 'application',
            'message': f'New application from {app.name}',
            'time': app.applied_at.strftime('%Y-%m-%d %H:%M'),
            'url': reverse('application_detail', args=[app.id])
        })
    
    return JsonResponse({
        'new_leads_count': new_leads_count,
        'new_applications_count': new_applications_count,
        'total_notifications': new_leads_count + new_applications_count,
        'notifications': notifications[:10]  # Limit to 10
    })