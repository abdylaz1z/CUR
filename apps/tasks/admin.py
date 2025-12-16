from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title','company','status','assigned_driver','eta')
    list_filter = ('status',)
