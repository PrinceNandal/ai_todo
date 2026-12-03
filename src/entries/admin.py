from django.contrib import admin

from .models import Entry


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'done', 'due_date', 'due_time', 'priority', 'created_at']
    list_filter = ['done', 'priority']
    search_fields = ['title', 'note']
