from django.contrib import admin
from .models import Dataset


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'user', 'uploaded_at')
    list_filter = ('user', 'uploaded_at')
    search_fields = ('file_name', 'user__username')
    readonly_fields = ('uploaded_at', 'summary')
    ordering = ('-uploaded_at',)
