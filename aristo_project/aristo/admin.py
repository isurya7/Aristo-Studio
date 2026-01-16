from django.contrib import admin
from django.utils.html import format_html
from .models import *

class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1
    fields = ('image', 'caption', 'order')
    readonly_fields = ('image_preview',)
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 100px; max-width: 100px;" />', obj.image.url)
        return "-"
    image_preview.short_description = "Preview"

class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'client', 'year', 'style', 'room_type', 'is_featured', 'created_at')
    list_filter = ('style', 'room_type', 'year', 'is_featured')
    search_fields = ('title', 'client', 'description')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ProjectImageInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'client', 'location', 'year')
        }),
        ('Categorization', {
            'fields': ('style', 'room_type', 'is_featured')
        }),
        ('Content', {
            'fields': ('description', 'featured_image')
        }),
        ('Dates', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at',)

class LeadAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'project_type', 'budget', 'status', 'created_at')
    list_filter = ('status', 'project_type', 'budget', 'created_at')
    search_fields = ('name', 'email', 'message')
    readonly_fields = ('created_at',)  # REMOVED 'updated_at' - it doesn't exist in model
    list_editable = ('status',)
    
    fieldsets = (
        ('Client Information', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Project Details', {
            'fields': ('project_type', 'budget', 'message')
        }),
        ('Status & Tracking', {
            'fields': ('status', 'created_at')
        }),
    )

class CareerApplicationAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'job_type', 'applied_at')  # REMOVED 'years_experience' or keep if you added it
    list_filter = ('job_type', 'applied_at')
    search_fields = ('name', 'email', 'cover_letter')
    readonly_fields = ('applied_at', 'resume_preview')
    
    def resume_preview(self, obj):
        if obj.resume:
            return format_html('<a href="{}" target="_blank">View Resume</a>', obj.resume.url)
        return "-"
    resume_preview.short_description = "Resume"

class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'updated_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at')

class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'icon', 'order')
    list_editable = ('order',)

# Register all models
admin.site.register(Project, ProjectAdmin)
admin.site.register(Lead, LeadAdmin)
admin.site.register(CareerApplication, CareerApplicationAdmin)
admin.site.register(BlogPost, BlogPostAdmin)
admin.site.register(Service, ServiceAdmin)