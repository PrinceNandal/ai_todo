from django.db import models


class Entry(models.Model):
    """One item in the list: a todo with an optional longer note."""

    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'

    title = models.CharField(max_length=200)
    note = models.TextField(blank=True)
    summary = models.TextField(blank=True)  # AI summary of a long note (S14)
    done = models.BooleanField(default=False)
    due_date = models.DateField(null=True, blank=True)
    due_time = models.TimeField(null=True, blank=True)
    priority = models.CharField(
        max_length=10, choices=Priority.choices, default=Priority.MEDIUM
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Open entries first (done=False sorts before True), newest first;
        # id breaks ties when two entries share a timestamp.
        ordering = ['done', '-created_at', '-id']
        verbose_name_plural = 'entries'

    LONG_NOTE = 300  # notes at least this long can be summarized

    @property
    def has_long_note(self):
        return len(self.note) >= self.LONG_NOTE

    def __str__(self):
        return self.title
