from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from .models import Project, Lead, CareerApplication, BlogPost, Service
import random

def home(request):
    featured_projects = Project.objects.filter(is_featured=True)[:3]
    services = Service.objects.all()[:3]
    return render(request, 'aristo/index.html', {
        'featured_projects': featured_projects,
        'services': services,
    })

def portfolio(request):
    projects = Project.objects.all()
    return render(request, 'aristo/portfolio.html', {'projects': projects})

def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    return render(request, 'aristo/portfolio_detail.html', {'project': project})

def services(request):
    services = Service.objects.all()
    return render(request, 'aristo/services.html', {'services': services})

def process(request):
    return render(request, 'aristo/process.html')

def about(request):
    return render(request, 'aristo/about.html')

def blog(request):
    posts = BlogPost.objects.all()
    return render(request, 'aristo/blog.html', {'posts': posts})

def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    return render(request, 'aristo/blog_detail.html', {'post': post})

def careers(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        job_type = request.POST.get('job_type')
        portfolio_link = request.POST.get('portfolio_link')
        resume = request.FILES.get('resume')
        cover_letter = request.POST.get('cover_letter')
        years_experience = request.POST.get('years_experience', 0)
        linkedin = request.POST.get('linkedin', '')
        additional_info = request.POST.get('additional_info', '')
        
        # Save application
        application = CareerApplication.objects.create(
            name=name,
            email=email,
            phone=phone,
            job_type=job_type,
            portfolio_link=portfolio_link,
            resume=resume,
            cover_letter=cover_letter,
            years_experience=years_experience,
        )
        
        # Store application ID in session for thank you page
        request.session['application_id'] = application.id
        
        # You could also send an email notification here
        
        return redirect('careers_thankyou')
    
    return render(request, 'aristo/careers.html')

def careers_thankyou(request):
    return render(request, 'aristo/careers_thankyou.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        project_type = request.POST.get('project_type')
        budget = request.POST.get('budget')
        timeline = request.POST.get('timeline')
        message = request.POST.get('message')
        how_found = request.POST.get('how_found')
        
        Lead.objects.create(
            name=name,
            email=email,
            phone=phone,
            project_type=project_type,
            budget=budget,
            message=f"Timeline: {timeline}\nHow found: {how_found}\n\nMessage: {message}",
        )
        return redirect('contact_thankyou')
    
    return render(request, 'aristo/contact.html')

def contact_thankyou(request):
    return render(request, 'aristo/contact_thankyou.html')