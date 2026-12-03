from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .ai import parse_quick_add
from .forms import EntryForm
from .models import Entry


@require_http_methods(['GET', 'HEAD', 'POST'])
def entry_list(request):
    """Home page: the add form and every saved entry (open first, newest first)."""
    if request.method == 'POST':
        form = EntryForm(request.POST)
        if form.is_valid():
            form.save()
            # Redirect so that refreshing the page does not add it twice.
            return redirect('entry_list')
    else:
        form = EntryForm()
    entries = Entry.objects.all()
    return render(request, 'entries/list.html', {'form': form, 'entries': entries})


@require_POST
def entry_quick_add(request):
    """Create an entry from natural language, falling back to the raw text."""
    text = request.POST.get('text', '').strip()
    if not text:
        messages.error(request, 'Please enter some text for quick add.')
        return redirect('entry_list')
    if len(text) > 200:
        messages.error(request, 'Quick-add text must be 200 characters or fewer.')
        return redirect('entry_list')

    parsed = parse_quick_add(text, timezone.localdate())
    if parsed is None:
        Entry.objects.create(title=text)
        messages.info(request, 'AI was not used; the text was saved as-is.')
    else:
        Entry.objects.create(
            title=parsed['title'],
            due_date=parsed['due_date'],
            due_time=parsed['due_time'],
        )
    return redirect('entry_list')


@require_http_methods(['GET', 'HEAD', 'POST'])
def entry_edit(request, pk):
    """Edit page: the add form filled with the entry's current values."""
    entry = get_object_or_404(Entry, pk=pk)
    if request.method == 'POST':
        form = EntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            return redirect('entry_list')
    else:
        form = EntryForm(instance=entry)
    return render(request, 'entries/edit.html', {'form': form, 'entry': entry})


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
