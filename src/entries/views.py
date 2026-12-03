from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from . import ai
from .forms import EntryForm
from .models import Entry


@require_http_methods(['GET', 'HEAD', 'POST'])
def entry_list(request):
    """Home page: the add form and every saved entry (open first, newest first)."""
    if request.method == 'POST':
        form = EntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            # Medium is the preselected default: only then may the AI suggest.
            if entry.priority == Entry.Priority.MEDIUM:
                suggestion = ai.suggest_priority(entry.title, entry.note)
                entry.priority = suggestion or entry.priority
            entry.save()
            # Redirect so that refreshing the page does not add it twice.
            return redirect('entry_list')
    else:
        form = EntryForm()
    entries = Entry.objects.all()
    return render(request, 'entries/list.html', {'form': form, 'entries': entries})


@require_POST
def entry_toggle(request, pk):
    """Toggle one entry's done state. POST only, so GET never changes it."""
    entry = get_object_or_404(Entry, pk=pk)
    entry.done = not entry.done
    entry.save()
    return redirect('entry_list')


@require_POST
def entry_delete(request, pk):
    """Delete one entry. POST only, so opening the URL never deletes anything."""
    get_object_or_404(Entry, pk=pk).delete()
    return redirect('entry_list')
