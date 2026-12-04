from django import forms
from django.utils import timezone

from .models import Entry, Subtask, Tag


class EntryForm(forms.ModelForm):
    note = forms.CharField(
        required=False,
        strip=False,
        max_length=5000,
        widget=forms.Textarea(attrs={'rows': 3}),
        error_messages={
            'max_length': 'Notes can have at most 5000 characters.',
        },
    )
    # Typed as text ("uni, shopping"), stored as Tag rows; see clean_tags and _save_m2m.
    tags = forms.CharField(
        required=False,
        max_length=300,
        help_text='Comma-separated, for example: uni, shopping',
    )

    class Meta:
        model = Entry
        fields = ['title', 'note', 'due_date', 'due_time', 'repeat', 'priority']
        widgets = {
            'note': forms.Textarea(attrs={'rows': 3}),
            # Browser pickers only accept ISO values, so set the format explicitly.
            'due_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'due_time': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
        }
        error_messages = {'title': {'required': 'Please enter a title.'}}

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('label_suffix', '')
        super().__init__(*args, **kwargs)
        self.fields['priority'].required = False
        self.fields['repeat'].required = False
        # True after cleaning when a new entry's priority was left to the AI.
        self.ai_chooses_priority = False
        if self.instance.pk:
            self.initial['tags'] = ', '.join(t.name for t in self.instance.tags.all())
        else:
            # Add form only: a blank first choice, so an explicit Medium stays Medium.
            priority = self.fields['priority']
            priority.choices = [('', 'Let AI choose'), *priority.choices]
            self.initial['priority'] = ''

    def clean_priority(self):
        # Nothing sent: keep what the entry has (Medium for a new one).
        priority = self.cleaned_data['priority']
        if not priority and not self.instance.pk:
            self.ai_chooses_priority = True
        return priority or self.instance.priority

    def clean_repeat(self):
        return self.cleaned_data['repeat'] or Entry.Repeat.NONE

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('due_date') is None and cleaned_data.get('due_time') is not None:
            cleaned_data['due_date'] = timezone.localdate()
        repeat = cleaned_data.get('repeat')
        if repeat and repeat != Entry.Repeat.NONE and cleaned_data.get('due_date') is None:
            self.add_error('due_date', 'Add a due date for a repeating entry.')
        return cleaned_data

    def clean_tags(self):
        """'Uni, shopping,, uni' -> ['uni', 'shopping']: lower case, no empties, no duplicates."""
        names = []
        for part in self.cleaned_data['tags'].split(','):
            name = part.strip().lower()
            if len(name) > Tag.MAX_LENGTH:
                raise forms.ValidationError(
                    f'Each tag can have at most {Tag.MAX_LENGTH} characters.'
                )
            if name and name not in names:
                names.append(name)
        return names

    def _save_m2m(self):
        # Runs on form.save(), or on form.save_m2m() after save(commit=False).
        super()._save_m2m()
        tags = [Tag.objects.get_or_create(name=name)[0] for name in self.cleaned_data['tags']]
        self.instance.tags.set(tags)


class SubtaskForm(forms.ModelForm):
    class Meta:
        model = Subtask
        fields = ['title']
        error_messages = {'title': {'required': 'Please enter a step.'}}
