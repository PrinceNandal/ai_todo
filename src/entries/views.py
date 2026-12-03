from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import EntryForm


@require_http_methods(['GET', 'HEAD', 'POST'])
def entry_list(request):
    """Home page with the add form. S4 (#5) adds the list of entries."""
    if request.method == 'POST':
        form = EntryForm(request.POST)
        if form.is_valid():
            form.save()
            # Redirect so that refreshing the page does not add it twice.
            return redirect('entry_list')
    else:
        form = EntryForm()
    return render(request, 'entries/list.html', {'form': form})
