from django import forms

from .models import Entry


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ['title', 'note']
        widgets = {'note': forms.Textarea(attrs={'rows': 3})}
        error_messages = {'title': {'required': 'Please enter a title.'}}
