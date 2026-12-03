from django import forms

from .models import Entry


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ['title', 'note', 'due_date', 'due_time', 'priority']
        widgets = {
            'note': forms.Textarea(attrs={'rows': 3}),
            # Browser pickers only accept ISO values, so set the format explicitly.
            'due_date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'due_time': forms.TimeInput(format='%H:%M', attrs={'type': 'time'}),
        }
        error_messages = {'title': {'required': 'Please enter a title.'}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['priority'].required = False

    def clean_priority(self):
        # Nothing sent: keep what the entry has (Medium for a new one).
        return self.cleaned_data['priority'] or self.instance.priority
