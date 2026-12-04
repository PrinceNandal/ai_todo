from django.contrib import admin

from .models import Entry, Subtask, Tag


class SubtaskInline(admin.TabularInline):
    model = Subtask
    extra = 0


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'done', 'due_date', 'due_time', 'priority', 'created_at']
    list_filter = ['done', 'priority', 'tags']
    search_fields = ['title', 'note']
    inlines = [SubtaskInline]

    def save_model(self, request, obj, form, change):
        if 'done' in form.changed_data:
            obj.set_done(obj.done)
        super().save_model(request, obj, form, change)


admin.site.register(Tag)
