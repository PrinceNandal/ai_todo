from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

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
