from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('portfolio/', views.portfolio, name='portfolio'),
    path('portfolio/<slug:slug>/', views.project_detail, name='project_detail'),
    path('services/', views.services, name='services'),
    path('process/', views.process, name='process'),
    path('about/', views.about, name='about'),
    path('blog/', views.blog, name='blog'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('careers/', views.careers, name='careers'),
    path('careers/thank-you/', views.careers_thankyou, name='careers_thankyou'),
    path('contact/', views.contact, name='contact'),
    path('contact/thank-you/', views.contact_thankyou, name='contact_thankyou'),
]