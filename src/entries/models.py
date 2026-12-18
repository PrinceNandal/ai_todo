from django.db import models
from django.utils import timezone


class Tag(models.Model):
    """A short lower-case label such as "uni" or "shopping" (S17)."""

    MAX_LENGTH = 30

    name = models.CharField(max_length=MAX_LENGTH, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Entry(models.Model):
    """One item in the list: a todo with an optional longer note."""

    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'

    class Repeat(models.TextChoices):
        NONE = 'none', 'Does not repeat'
        DAILY = 'daily', 'Daily'
        WEEKLY = 'weekly', 'Weekly'
        MONTHLY = 'monthly', 'Monthly'

    title = models.CharField(max_length=200)
    note = models.TextField(blank=True)
    summary = models.TextField(blank=True)  # AI summary of a long note (S14)
    done = models.BooleanField(default=False)
    # When it was marked done (S44); empty for open entries and those done before S44.
    done_at = models.DateTimeField(null=True, blank=True, editable=False)
    due_date = models.DateField(null=True, blank=True)
    due_time = models.TimeField(null=True, blank=True)
    pinned = models.BooleanField(default=False)
    repeat = models.CharField(
        max_length=10, choices=Repeat.choices, default=Repeat.NONE, blank=True
    )
    repeats_from = models.OneToOneField(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='next_occurrence',
    )
    priority = models.CharField(
        max_length=10, choices=Priority.choices, default=Priority.MEDIUM
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name='entries')
    # True while a value is the AI's choice and the user has not checked it (S22).
    ai_priority = models.BooleanField(default=False)
    ai_tags = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Open entries first, pinned open entries next, newest first;
        # id breaks ties when two entries share a timestamp.
        ordering = ['done', '-pinned', '-created_at', '-id']
        verbose_name_plural = 'entries'

    LONG_NOTE = 300  # notes at least this long can be summarized

    def set_done(self, done):
        """Mark done or open again and remember when; the caller saves the entry."""
        self.done = done
        self.done_at = timezone.now() if done else None

    @property
    def has_long_note(self):
        return len(self.note) >= self.LONG_NOTE

    def overdue_at(self, now):
        """True if the entry is open and its due date (and time) is before `now`.

        `now` is a local (Europe/Berlin) datetime. A date without a time counts
        as due at the end of that day.
        """
        if self.done or self.due_date is None:
            return False
        if self.due_date != now.date():
            return self.due_date < now.date()
        return self.due_time is not None and self.due_time < now.time()

    @property
    def is_overdue(self):
        return self.overdue_at(timezone.localtime())

    @property
    def due_label(self):
        """S60: the short Due column text: Today, Tomorrow, Mon, 7 Dec, Overdue or Done, plus the time."""
        if self.done:
            return 'Done'
        if not self.due_date:
            return '—'
        today = timezone.localdate()
        days = (self.due_date - today).days
        if self.is_overdue:
            label = 'Overdue'
        elif days == 0:
            label = 'Today'
        elif days == 1:
            label = 'Tomorrow'
        elif 1 < days < 7:
            label = f'{self.due_date:%a}'
        elif self.due_date.year == today.year:
            label = f'{self.due_date.day} {self.due_date:%b}'
        else:
            label = f'{self.due_date.day} {self.due_date:%b %Y}'
        if self.due_time and label != 'Overdue':
            label += f' · {self.due_time:%H:%M}'
        return label

    @property
    def subtask_progress(self):
        """Done steps out of all steps, such as "2/4"."""
        steps = self.subtasks.all()  # already loaded on the home page (prefetch)
        return f'{sum(step.done for step in steps)}/{len(steps)}'

    @property
    def can_suggest_steps(self):
        """The AI starts a checklist, or redoes one it wrote itself (S65): never on done
        entries or over steps the user typed."""
        return not self.done and all(step.ai for step in self.subtasks.all())

    def duplicate(self):
        """A new open copy: no due date, summary or AI marks; steps unticked (S53)."""
        suffix = ' (copy)'
        title_length = self._meta.get_field('title').max_length
        copy = Entry.objects.create(
            title=self.title[:title_length - len(suffix)].rstrip() + suffix,
            note=self.note,
            priority=self.priority,
        )
        copy.tags.set(self.tags.all())
        for step in self.subtasks.all():
            copy.subtasks.create(title=step.title, order=step.order)
        return copy

    def add_subtask(self, title, ai=False):
        """Put a new step at the end of the checklist."""
        last = self.subtasks.aggregate(models.Max('order'))['order__max'] or 0
        return self.subtasks.create(title=title, order=last + 1, ai=ai)

    def __str__(self):
        return self.title


class Subtask(models.Model):
    """One step in an entry's checklist (S29)."""

    MAX_LENGTH = 200

    entry = models.ForeignKey(Entry, on_delete=models.CASCADE, related_name='subtasks')
    title = models.CharField(max_length=MAX_LENGTH)
    done = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    ai = models.BooleanField(default=False)  # written by "Suggest steps", so it may be replaced

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title
