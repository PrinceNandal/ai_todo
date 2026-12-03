from django.shortcuts import render


def entry_list(request):
    """Home page. For now a placeholder; S4 (#5) adds the list of entries."""
    return render(request, 'entries/list.html')
