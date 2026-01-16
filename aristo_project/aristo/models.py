from django.db import models
from django.utils.text import slugify
from django.utils import timezone
import uuid

class WebsiteVisit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    referrer = models.URLField(max_length=500, blank=True, null=True)
    page_url = models.URLField(max_length=500)
    page_title = models.CharField(max_length=200, blank=True)
    time_spent = models.IntegerField(default=0) 
    timestamp = models.DateTimeField(default=timezone.now)
    is_new_session = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"Visit at {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

class PageView(models.Model):
    visit = models.ForeignKey(WebsiteVisit, on_delete=models.CASCADE, related_name='page_views')
    page_url = models.URLField(max_length=500)
    page_title = models.CharField(max_length=200)
    timestamp = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-timestamp']

class Event(models.Model):
    EVENT_TYPES = [
        ('form_submit', 'Form Submission'),
        ('project_view', 'Project View'),
        ('service_click', 'Service Click'),
        ('download', 'File Download'),
        ('cta_click', 'CTA Click'),
    ]
    
    visit = models.ForeignKey(WebsiteVisit, on_delete=models.CASCADE, related_name='events')
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    event_data = models.JSONField(default=dict)  # Store additional event data
    timestamp = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.get_event_type_display()} at {self.timestamp}"

class Conversion(models.Model):
    CONVERSION_TYPES = [
        ('lead', 'Lead Form'),
        ('application', 'Career Application'),
        ('contact', 'Contact Form'),
        ('newsletter', 'Newsletter Signup'),
    ]
    
    visit = models.ForeignKey(WebsiteVisit, on_delete=models.SET_NULL, null=True, blank=True, related_name='conversions')
    conversion_type = models.CharField(max_length=50, choices=CONVERSION_TYPES)
    conversion_data = models.JSONField(default=dict)
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    timestamp = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.get_conversion_type_display()} - ${self.revenue}"

class Project(models.Model):
    STYLE_CHOICES = [
        ('modern', 'Modern'),
        ('contemporary', 'Contemporary'),
        ('rustic', 'Rustic'),
        ('scandinavian', 'Scandinavian'),
        ('industrial', 'Industrial'),
        ('traditional', 'Traditional'),
    ]
    
    ROOM_CHOICES = [
        ('living', 'Living Room'),
        ('kitchen', 'Kitchen'),
        ('bedroom', 'Bedroom'),
        ('bathroom', 'Bathroom'),
        ('office', 'Home Office'),
        ('dining', 'Dining Room'),
    ]
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    client = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    year = models.IntegerField()
    style = models.CharField(max_length=20, choices=STYLE_CHOICES)
    room_type = models.CharField(max_length=20, choices=ROOM_CHOICES)
    description = models.TextField()
    featured_image = models.ImageField(upload_to='projects/featured/')
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.title}-{self.year}")
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title

class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='projects/gallery/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['order']

class Lead(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('converted', 'Converted'),
        ('lost', 'Lost'),
    ]
    
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    project_type = models.CharField(max_length=50)
    budget = models.CharField(max_length=50)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)
    session_id = models.CharField(max_length=100, blank=True, null=True)
    conversion = models.OneToOneField(Conversion, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} - {self.project_type}"

class CareerApplication(models.Model):
    JOB_CHOICES = [
        ('designer', 'Interior Designer'),
        ('visualizer', '3D Visualizer'),
        ('intern', 'Design Intern'),
        ('freelance', 'Freelance Collaboration'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    job_type = models.CharField(max_length=20, choices=JOB_CHOICES)
    portfolio_link = models.URLField(blank=True)
    resume = models.FileField(upload_to='resumes/')
    cover_letter = models.TextField()
    years_experience = models.IntegerField(default=0)
    linkedin_profile = models.URLField(blank=True)
    additional_info = models.TextField(blank=True)   
    applied_at = models.DateTimeField(auto_now_add=True)
    session_id = models.CharField(max_length=100, blank=True, null=True)
    conversion = models.OneToOneField(Conversion, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} - {self.job_type}"

class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    content = models.TextField()
    excerpt = models.TextField(max_length=300)
    featured_image = models.ImageField(upload_to='blog/')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title

class Service(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50, default='fas fa-home')
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return self.title