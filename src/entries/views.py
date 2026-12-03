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
    # Filter from the links above the list: ?show=open, ?show=done, anything else = all.
    show = request.GET.get('show')
    entries = Entry.objects.all()
    if show == 'open':
        entries = entries.filter(done=False)
    elif show == 'done':
        entries = entries.filter(done=True)
    else:
        show = 'all'
    return render(
        request, 'entries/list.html', {'form': form, 'entries': entries, 'show': show}
    )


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
