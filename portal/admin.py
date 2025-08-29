# portal/admin.py
from django.contrib import admin
from .models import JobCategory, Job, SavedJob, Application, CustomUser

@admin.register(JobCategory)
class JobCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'location', 'category', 'posted_at')
    list_filter = ('category', 'location', 'posted_at')
    search_fields = ('title', 'company', 'location', 'description')

@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'saved_at')
    list_filter = ('saved_at',)

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'applied_at')
    list_filter = ('applied_at',)

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ["username", "email",'role','phone']
    list_filter = ('role',)
    search_fields = ('username','email')
