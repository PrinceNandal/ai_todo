from django.contrib import messages
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from . import ai
from .ai import parse_quick_add
from .forms import EntryForm
from .models import Entry, Tag


@require_http_methods(['GET', 'HEAD', 'POST'])
def entry_list(request):
    """Home page: the add form and every saved entry (open first, newest first)."""
    if request.method == 'POST':
        form = EntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            # Medium is the preselected default: only then may the AI suggest.
            if entry.priority == Entry.Priority.MEDIUM:
                _suggest_priority(entry, entry.note)
            entry.save()
            form.save_m2m()  # tags can only be stored once the entry exists
            # The user's own tags always win: the AI only fills an empty field.
            if not form.cleaned_data['tags']:
                _suggest_tags(entry, entry.note)
            # Redirect so that refreshing the page does not add it twice.
            return redirect('entry_list')
    else:
        form = EntryForm()
    q = request.GET.get('q', '').strip()
    show = request.GET.get('show')
    entries = Entry.objects.prefetch_related('tags')
    if q:
        entries = entries.filter(pk__in=_matching_ids(q))
    # Clicking a tag: ?tag=uni shows only entries with that tag.
    tag = request.GET.get('tag', '').strip().lower()
    if tag:
        entries = entries.filter(tags__name=tag)
    # Counted before the open/done filter: each link says what it would show.
    counts = entries.aggregate(
        open_count=Count('pk', filter=Q(done=False)),
        done_count=Count('pk', filter=Q(done=True)),
        all_count=Count('pk'),
    )
    if show == 'open':
        entries = entries.filter(done=False)
    elif show == 'done':
        entries = entries.filter(done=True)
    else:
        show = 'all'
    # ?sort=due: earliest due first, undated last; anything else = newest first.
    sort = request.GET.get('sort')
    if sort == 'due':
        entries = entries.order_by(
            'done',
            F('due_date').asc(nulls_last=True),
            F('due_time').asc(nulls_last=True),
            '-created_at',
            '-id',
        )
    else:
        sort = 'newest'
    context = {
        'form': form, 'entries': entries, 'show': show, 'sort': sort, 'q': q, 'tag': tag,
        # "Clear done" deletes all done entries, so the search must not hide it.
        'has_done': Entry.objects.filter(done=True).exists(),
        **counts,
    }
    return render(request, 'entries/list.html', context)


def _suggest_priority(entry, context):
    """Take the AI's priority if it has one; the caller saves the entry."""
    suggestion = ai.suggest_priority(entry.title, context)
    if suggestion:
        entry.priority = suggestion
        entry.ai_priority = True


def _suggest_tags(entry, context):
    """Give a saved entry the AI's tags, if it has any."""
    names = ai.suggest_tags(entry.title, context)
    if names:
        entry.tags.set([Tag.objects.get_or_create(name=name)[0] for name in names])
        entry.ai_tags = True
        entry.save(update_fields=['ai_tags', 'updated_at'])


def _matching_ids(q):
    """Ids of the entries whose title, note or a tag contains q, ignoring case.

    Compared in Python: SQLite's LIKE ignores case for ASCII only ("über" != "Über").
    """
    needle = q.casefold()
    return [
        entry.pk
        for entry in Entry.objects.prefetch_related('tags')
        if any(
            needle in text.casefold()
            for text in (entry.title, entry.note, *(tag.name for tag in entry.tags.all()))
        )
    ]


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
        entry = Entry(
            title=parsed['title'],
            due_date=parsed['due_date'],
            due_time=parsed['due_time'],
        )
        # The typed text is the context: the short title may drop words like "urgent".
        _suggest_priority(entry, text)
        entry.save()
        _suggest_tags(entry, text)
    return redirect('entry_list')


@require_http_methods(['GET', 'HEAD', 'POST'])
def entry_edit(request, pk):
    """Edit page: the add form filled with the entry's current values."""
    entry = get_object_or_404(Entry, pk=pk)
    if request.method == 'POST':
        old_note = entry.note
        form = EntryForm(request.POST, instance=entry)
        if form.is_valid():
            # Spaces and line endings (\r\n from the browser) do not count as a change.
            if old_note.split() != form.cleaned_data['note'].split():
                form.instance.summary = ''  # old summary no longer fits the note
            # Saving the edit page means the user has checked the AI's choices.
            form.instance.ai_priority = False
            form.instance.ai_tags = False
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
def entry_summarize(request, pk):
    """Ask the AI for a short summary of a long note and store it."""
    entry = get_object_or_404(Entry, pk=pk)
    if entry.has_long_note:
        summary = ai.summarize_note(entry.note)
        if summary is None:
            messages.info(request, 'Summary not available right now. Please try again later.')
        else:
            entry.summary = summary
            entry.save(update_fields=['summary', 'updated_at'])
    return redirect('entry_list')


@require_POST
def entry_delete(request, pk):
    """Delete one entry. POST only, so opening the URL never deletes anything."""
    get_object_or_404(Entry, pk=pk).delete()
    return redirect('entry_list')


@require_POST
def entry_clear_done(request):
    """Delete every done entry. POST only, so opening the URL never deletes anything."""
    _, deleted = Entry.objects.filter(done=True).delete()
    # The total would also count tag links, so take the entries only.
    count = deleted.get('entries.Entry', 0)
    messages.success(request, f'Deleted {count} done entries.')
    return redirect('entry_list')
