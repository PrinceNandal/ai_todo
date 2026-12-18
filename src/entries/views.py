import calendar
from datetime import date, time, timedelta
from urllib.parse import urlencode

from django.contrib import messages
from django.db import transaction
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.html import format_html
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from . import ai
from .ai import parse_quick_add
from .forms import EntryForm, SubtaskForm
from .models import Entry, Subtask, Tag


def _safe_next(request):
    candidate = request.POST.get('next') or request.GET.get('next')
    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return None


def _redirect_back(request):
    return redirect(_safe_next(request) or reverse('entry_list'))


def _redirect_edit(request, pk):
    url = reverse('entry_edit', args=[pk])
    next_url = _safe_next(request)
    if next_url:
        url = f'{url}?{urlencode({"next": next_url})}'
    return redirect(url)


@require_http_methods(['GET', 'HEAD', 'POST'])
def entry_list(request):
    """Home page: the add form and every saved entry (open first, newest first)."""
    if request.method == 'POST':
        form = EntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            # The user's own priority and tags always win: the AI only fills what was left open.
            ai_tags = _suggest_details(
                entry,
                priority=form.ai_chooses_priority,
                tags=not form.cleaned_data['tags'],
            )
            entry.save()
            form.save_m2m()  # tags can only be stored once the entry exists
            if ai_tags:
                entry.tags.set([Tag.objects.get_or_create(name=name)[0] for name in ai_tags])
            messages.success(request, f'Added "{entry.title}".')
            # Redirect so that refreshing the page does not add it twice.
            return _redirect_back(request)
    else:
        # S63: "Add for 12 Jan" in the calendar opens the form with that due date.
        form = EntryForm(initial={'due_date': _date_param(request.GET.get('due'))})
    q = request.GET.get('q', '').strip()
    show = request.GET.get('show')
    when = request.GET.get('when')
    today = timezone.localdate()
    entries = Entry.objects.prefetch_related('tags', 'subtasks')
    if q:
        entries = entries.filter(pk__in=_matching_ids(q))
    # Clicking a tag: ?tag=uni shows only entries with that tag.
    tag = request.GET.get('tag', '').strip().lower()
    if tag:
        entries = entries.filter(tags__name=tag)
    # Counted before the date and open/done filters: each pill says what it would show.
    counts = entries.aggregate(
        open_count=Count('pk', filter=Q(done=False)),
        done_count=Count('pk', filter=Q(done=True)),
        all_count=Count('pk'),
    )
    # Today and Upcoming hold open entries only.
    if when == 'today':
        entries = entries.filter(done=False, due_date__lte=today)
    elif when == 'upcoming':
        entries = entries.filter(
            done=False,
            due_date__gt=today,
            due_date__lte=today + timedelta(days=7),
        )
    else:
        when = ''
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
            '-pinned',
            F('due_date').asc(nulls_last=True),
            F('due_time').asc(nulls_last=True),
            '-created_at',
            '-id',
        )
    else:
        sort = 'newest'
    plan_entries = _get_plan_entries(request)
    context = {
        'form': form, 'entries': entries, 'show': show, 'sort': sort, 'q': q, 'tag': tag,
        # "Clear done" deletes all done entries, so the search must not hide it.
        'has_done': Entry.objects.filter(done=True).exists(),
        **counts,
        'when': when,
        'next_url': _safe_next(request) or request.get_full_path(),
        # Explain the "AI suggested" mark in visible text when one is shown (S38).
        'has_ai_marks': any(e.ai_priority or (e.ai_tags and e.tags.all()) for e in entries),
        **_progress(),
        'greeting': _greeting() if when == 'today' else None,
        'has_open_entries': Entry.objects.filter(done=False).exists(),
        'plan_entries': plan_entries,
    }
    # The examples are for a truly empty list; without a filter, all_count is every entry.
    context['show_examples'] = (
        context['all_count'] == 0 and not q and not tag and not when and show == 'all'
    )
    # "+ New note" (S55) opens the details form with the note field focused.
    # "+ New todo" (S59) does the same with the title field.
    new = request.GET.get('new')
    context['new_note'] = new in ('note', 'todo')
    context['new_field'] = 'id_note' if new == 'note' else 'id_title'
    # Today is the design-B dashboard (S55-S57); a search or tag shows the normal list.
    if when == 'today' and not q and not tag:
        context.update(_dashboard())
        return render(request, 'entries/today.html', context)
    # S59: Upcoming is a board of the next 7 days in the same style.
    if when == 'upcoming' and not q and not tag:
        context.update(_upcoming())
        return render(request, 'entries/upcoming.html', context)
    return render(request, 'entries/list.html', context)


def _dashboard():
    """S55/S56: the Today columns: today's rows, two recent notes, one pinned entry."""
    today = timezone.localdate()
    rows = Entry.objects.filter(
        Q(done=False, due_date__lte=today) | Q(done=True, done_at__date=today)
    ).order_by(F('due_time').asc(nulls_last=True), 'created_at', 'id')
    today_rows = []
    for entry in rows:
        if entry.due_time:
            when = entry.due_time.strftime('%H:%M')
        elif entry.done:
            when = 'Done'
        elif entry.due_date < today:
            when = 'Overdue'
        else:
            when = '—'
        today_rows.append({'entry': entry, 'when': when})
    recent = Entry.objects.filter(done=False, pinned=False).exclude(note='')
    recent = recent.prefetch_related('tags').order_by('-created_at', '-id')[:2]
    return {
        'today_rows': today_rows,
        'recent_notes': [{'entry': e, 'label': _note_label(e, today)} for e in recent],
        'pinned_note': Entry.objects.filter(pinned=True).order_by('-created_at', '-id').first(),
    }


def _upcoming():
    """S59: one card per day for the next 7 days, open entries in time order."""
    today = timezone.localdate()
    entries = Entry.objects.filter(
        done=False, due_date__gt=today, due_date__lte=today + timedelta(days=7)
    ).order_by('due_date', F('due_time').asc(nulls_last=True), 'created_at', 'id')
    by_day = {}
    for entry in entries:
        when = entry.due_time.strftime('%H:%M') if entry.due_time else '—'
        by_day.setdefault(entry.due_date, []).append({'entry': entry, 'when': when})
    days = []
    for offset in range(1, 8):
        day = today + timedelta(days=offset)
        name = 'Tomorrow' if offset == 1 else f'{day:%a}'
        days.append({'label': f'{name} · {day.day} {day:%b}', 'rows': by_day.get(day, [])})
    total = len(entries)
    last = today + timedelta(days=7)
    if total == 0:
        status = 'Nothing planned this week.'
    else:
        number = NUMBER_WORDS[total] if total <= 10 else str(total)
        status = f"{number} thing{'s' if total != 1 else ''} this week."
    return {
        'days': days,
        'upcoming_label': f'{today + timedelta(days=1):%a} {(today + timedelta(days=1)).day} {today + timedelta(days=1):%b}'
                          f' – {last:%a} {last.day} {last:%b} · {total} open',
        'upcoming_status': status,
    }


@require_http_methods(['GET', 'HEAD'])
def calendar_month(request):
    """S62: one month as a Mon-Sun grid with each day's entries (?month=2026-12)."""
    today = timezone.localdate()
    first = _month_param(request.GET.get('month')) or today.replace(day=1)
    weeks = calendar.Calendar().monthdatescalendar(first.year, first.month)
    last = (first + timedelta(days=31)).replace(day=1) - timedelta(days=1)
    entries = Entry.objects.filter(due_date__range=(first, last)).order_by(
        'due_date', F('due_time').asc(nulls_last=True), 'created_at', 'id'
    )
    by_day = {}
    for entry in entries:
        by_day.setdefault(entry.due_date, []).append({
            'entry': entry,
            'when': entry.due_time.strftime('%H:%M') if entry.due_time else '',
            'overdue': entry.is_overdue,
        })
    grid = []
    for week in weeks:
        row = []
        for day in week:
            items = by_day.get(day, []) if day.month == first.month else []
            row.append({'date': day, 'in_month': day.month == first.month, 'is_today': day == today,
                        'rows': items[:CALENDAR_CELL_LIMIT], 'more': items[CALENDAR_CELL_LIMIT:]})
        grid.append(row)
    # S63: on phones the month is an agenda of the days that have entries, plus today.
    agenda = [
        {'date': day, 'label': f'{day:%a} · {day.day} {day:%b}', 'rows': by_day.get(day, [])}
        for week in weeks for day in week
        if day.month == first.month and (day in by_day or day == today)
    ]
    open_count = sum(1 for entry in entries if not entry.done)
    previous = (first - timedelta(days=1)).replace(day=1)
    following = last + timedelta(days=1)
    return render(request, 'entries/calendar.html', {
        'month': first,
        'weeks': grid,
        'agenda': agenda,
        'weekdays': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
        'has_entries': bool(by_day),
        'open_count': open_count,
        'previous': previous,
        'following': following,
        'this_month': today.replace(day=1),
        'next_url': request.get_full_path(),
    })


CALENDAR_CELL_LIMIT = 3


def _date_param(value):
    """"2027-01-12" as a date; None for anything else."""
    try:
        return date.fromisoformat(value) if value and len(value) == 10 else None
    except ValueError:
        return None


def _month_param(value):
    """"2026-12" as the first day of that month; None for anything else."""
    try:
        year, month = (int(part) for part in (value or '').split('-'))
        # Years 1 and 9999 are left out: their previous or next month does not exist.
        return date(year, month, 1) if len(value) == 7 and 1 < year < 9999 else None
    except ValueError:
        return None


def _note_label(entry, today):
    """"Meeting · 10:30": first tag (or "Note") and when the note was written."""
    tags = list(entry.tags.all())
    kind = tags[0].name if tags else 'Note'
    made = timezone.localtime(entry.created_at)
    if made.date() == today:
        when = made.strftime('%H:%M')
    elif made.date() == today - timedelta(days=1):
        when = 'Yesterday'
    else:
        when = f'{made.day} {made:%b}'
    return f'{kind} · {when}'


NUMBER_WORDS = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten']


def _greeting():
    """S47: "Fri · 4 Dec · 2 of 5 done" and "Good afternoon." / "Three things left today."

    Left = open entries due today or earlier (the Today view); done = done today.
    """
    today = timezone.localdate()
    hour = timezone.localtime().hour
    part = 'morning' if hour < 12 else 'afternoon' if hour < 18 else 'evening'
    left = Entry.objects.filter(done=False, due_date__lte=today).count()
    done = Entry.objects.filter(done=True, done_at__date=today).count()
    if left == 0:
        status = 'Nothing left today.'
    else:
        number = NUMBER_WORDS[left] if left <= 10 else str(left)
        status = f"{number} thing{'s' if left != 1 else ''} left today."
    return {
        'label': f"{today:%a} · {today.day} {today:%b} · {done} of {left + done} done",
        'hello': f'Good {part}.',
        'status': status,
    }


def _progress():
    """How many entries were done today and since Monday, in local time."""
    today = timezone.localdate()
    monday = today - timedelta(days=today.weekday())
    done = Entry.objects.filter(done=True)
    return {
        'done_today': done.filter(done_at__date=today).count(),
        'done_this_week': done.filter(done_at__date__range=(monday, today)).count(),
    }


@require_http_methods(['GET', 'HEAD', 'POST'])
def entry_review(request):
    """The week looked back on; POST also asks the AI to write it up. Nothing is saved."""
    lists = _week_lists()
    context = dict(lists)
    if request.method == 'POST':
        context['asked'] = True
        context['review'] = ai.weekly_review(
            {name: [_review_item(entry) for entry in entries] for name, entries in lists.items()}
        )
    return render(request, 'entries/review.html', context)


def _week_lists():
    """Done since Monday, open and overdue, and open and due in the next calendar week."""
    now = timezone.localtime()
    today = now.date()
    monday = today - timedelta(days=today.weekday())
    open_entries = Entry.objects.filter(done=False).order_by(
        'due_date', F('due_time').asc(nulls_last=True), 'id'
    )
    return {
        'done': list(
            Entry.objects.filter(done=True, done_at__date__range=(monday, today))
            .order_by('done_at', 'id')
        ),
        'overdue': [
            entry for entry in open_entries.filter(due_date__lte=today) if entry.overdue_at(now)
        ],
        'next_week': list(
            open_entries.filter(
                due_date__range=(monday + timedelta(days=7), monday + timedelta(days=13))
            )
        ),
    }


def _review_item(entry):
    """What the AI is told about one entry: no note."""
    return {
        'title': entry.title,
        'priority': entry.priority,
        'due_date': entry.due_date.isoformat() if entry.due_date else None,
    }


def _suggest_details(entry, priority, tags):
    """Ask the AI once for the parts left open; return its tags, or None.

    Sets the AI's priority (and marks) on the unsaved entry; the caller saves it
    and stores the returned tags afterwards. No call when nothing is open.
    """
    if not (priority or tags):
        return None
    details = ai.suggest_details(entry.title, entry.note)
    if details is None:
        return None
    if priority and details['priority']:
        entry.priority = details['priority']
        entry.ai_priority = True
    if tags and details['tags']:
        entry.ai_tags = True
        return details['tags']
    return None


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
        return _redirect_back(request)
    if len(text) > 200:
        messages.error(request, 'Quick-add text must be 200 characters or fewer.')
        return _redirect_back(request)

    today = timezone.localdate()
    parsed = parse_quick_add(text, today)
    if parsed is None:
        Entry.objects.create(title=text)
        messages.info(request, 'AI was not used; the text was saved as-is.')
    else:
        due_date, due_time = parsed['due_date'], parsed['due_time']
        # A time without a date is dropped (S36): the AI may have misread it.
        if due_date is None:
            due_time = None
        # "Monday" can come back as last Monday: such an entry would be overdue at once.
        in_the_past = due_date is not None and date.fromisoformat(due_date) < today
        # "31 February" must not become another day (#184): no date, and say so.
        impossible = parsed.get('date_impossible', False)
        if in_the_past or impossible:
            due_date = due_time = None
        entry = Entry(
            title=parsed['title'],
            # Keep the user's own words when the AI rewrote them.
            note=text if parsed['title'] != text else '',
            due_date=due_date,
            due_time=due_time,
        )
        # The one quick-add answer already holds priority and tags: no extra calls.
        if parsed.get('priority'):
            entry.priority = parsed['priority']
            entry.ai_priority = True
        entry.ai_tags = bool(parsed.get('tags'))
        entry.save()
        if entry.ai_tags:
            entry.tags.set([Tag.objects.get_or_create(name=n)[0] for n in parsed['tags']])
        messages.success(request, _quick_add_message(entry, due_date, due_time, in_the_past, impossible))
    return _redirect_back(request)


def _quick_add_message(entry, due_date, due_time, in_the_past, impossible=False):
    """Say what the AI made, with a link to correct it."""
    due = []
    if due_date:
        due.append(date_format(date.fromisoformat(due_date), 'D j M'))
    if due_time:
        due.append(due_time)
    return format_html(
        'Added "{}"{} (AI).{}{} <a href="{}">Edit</a>',
        entry.title,
        f', due {" ".join(due)}' if due else '',
        ' The AI gave a date in the past, so no date was set.' if in_the_past else '',
        ' That date does not exist, so no date was set.' if impossible else '',
        reverse('entry_edit', args=[entry.pk]),
    )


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
            messages.success(request, f'Saved "{entry.title}".')
            return _redirect_back(request)
    else:
        form = EntryForm(instance=entry)
    return _edit_page(request, entry, form)


def _edit_page(request, entry, form, **extra):
    context = {
        'form': form,
        'entry': entry,
        'found': _found_todos(request, entry),
        'next_url': _safe_next(request) or reverse('entry_list'),
        **extra,
    }
    return render(request, 'entries/edit.html', context)


@require_POST
def entry_duplicate(request, pk):
    """Copy an entry and open the copy, so a similar todo needs no retyping."""
    entry = get_object_or_404(Entry, pk=pk)
    with transaction.atomic():
        copy = entry.duplicate()
    messages.success(request, f'Copied "{entry.title}".')
    return redirect('entry_edit', pk=copy.pk)


@require_POST
def entry_improve_title(request, pk):
    """Suggest a clearer title for what is in the form now; nothing is saved.

    The page is shown again with the typed values, so unsaved changes survive.
    """
    entry = get_object_or_404(Entry, pk=pk)
    # A second copy: showing the bound form writes the typed values onto its instance.
    form = EntryForm(request.POST, instance=Entry.objects.get(pk=entry.pk))
    title = request.POST.get('title', '').strip()[:200]
    suggestion = None
    if not title:
        messages.info(request, 'Enter a title first.')
    else:
        suggestion = ai.improve_title(title)
        if suggestion is None:
            messages.info(request, 'Not available right now.')
    return _edit_page(request, entry, form, suggestion=suggestion)


@require_POST
def entry_find_todos(request, pk):
    """Ask the AI which todos hide in a long note; nothing is saved yet."""
    entry = get_object_or_404(Entry, pk=pk)
    if entry.has_long_note:
        todos = ai.find_todos(entry.note)
        found = request.session.get('found_todos', {})
        if todos is None:
            found.pop(str(entry.pk), None)
            messages.info(request, 'Not available right now.')
        else:
            # Kept in the session until "Add them"; the note shows if it changed since.
            found[str(entry.pk)] = {'note': entry.note, 'titles': todos}
        request.session['found_todos'] = found
    return _redirect_edit(request, entry.pk)


@require_POST
def entry_add_todos(request, pk):
    """Create one open entry for each todo found in this entry's note."""
    entry = get_object_or_404(Entry, pk=pk)
    titles = _found_todos(request, entry)
    if not titles:
        messages.info(request, 'Nothing to add. Find the todos again.')
        return _redirect_edit(request, entry.pk)
    # Forget them first, so a second click cannot add them twice.
    found = request.session['found_todos']
    del found[str(entry.pk)]
    request.session['found_todos'] = found
    with transaction.atomic():
        for title in titles:
            # The "From:" line shows where the entry came from: the AI worded it.
            Entry.objects.create(title=title, note=f'From: {entry.title} (found by AI)')
    messages.success(request, f'Added {len(titles)} todo{"" if len(titles) == 1 else "s"}.')
    return _redirect_edit(request, entry.pk)


def _found_todos(request, entry):
    """The titles found for this entry's current note; None if not asked or outdated."""
    item = request.session.get('found_todos', {}).get(str(entry.pk))
    if item is None or item['note'] != entry.note or not entry.has_long_note:
        return None
    return item['titles']


@require_POST
def entry_snooze(request, pk):
    """Move an open entry's due date to tomorrow or next Monday; the time is kept (S50)."""
    entry = get_object_or_404(Entry, pk=pk)
    today = timezone.localdate()
    new_date = {
        'tomorrow': today + timedelta(days=1),
        'next-week': today + timedelta(days=7 - today.weekday()),
    }.get(request.POST.get('to'))
    if new_date and not entry.done:
        entry.due_date = new_date
        entry.save(update_fields=['due_date', 'updated_at'])
        messages.success(request, f'Moved "{entry.title}" to {date_format(new_date, "D j M")}.')
    return _redirect_edit(request, entry.pk)


@require_POST
def entry_toggle(request, pk):
    """Toggle one entry's done state. POST only, so GET never changes it."""
    entry = get_object_or_404(Entry, pk=pk)
    was_done = entry.done
    with transaction.atomic():
        entry.set_done(not entry.done)
        entry.save(update_fields=['done', 'done_at', 'updated_at'])
        if not was_done and entry.done:
            _create_next_occurrence(entry)
    state = 'done' if entry.done else 'open again'
    messages.success(request, f'Marked "{entry.title}" as {state}.')
    return _redirect_back(request)


@require_POST
def entry_pin(request, pk):
    """Toggle pinning for one entry; pins only affect open-entry ordering."""
    entry = get_object_or_404(Entry, pk=pk)
    entry.pinned = not entry.pinned
    entry.save(update_fields=['pinned', 'updated_at'])
    state = 'pinned' if entry.pinned else 'unpinned'
    messages.success(request, f'{entry.title} was {state}.')
    return _redirect_back(request)


def _create_next_occurrence(entry):
    if entry.repeat == Entry.Repeat.NONE or entry.due_date is None:
        return None

    next_date = _next_repeat_date(entry.due_date, entry.repeat)
    if next_date is None:
        return None

    next_entry, created = Entry.objects.get_or_create(
        repeats_from=entry,
        defaults={
            'title': entry.title,
            'note': entry.note,
            'due_date': next_date,
            'due_time': entry.due_time,
            'priority': entry.priority,
            'repeat': entry.repeat,
            'done': False,
        },
    )
    if created:
        next_entry.tags.set(entry.tags.all())
    return next_entry


def _next_repeat_date(current, repeat):
    if repeat == Entry.Repeat.DAILY:
        return current + timedelta(days=1)
    if repeat == Entry.Repeat.WEEKLY:
        return current + timedelta(days=7)
    if repeat == Entry.Repeat.MONTHLY:
        if current.month == 12:
            year, month = current.year + 1, 1
        else:
            year, month = current.year, current.month + 1
        day = min(current.day, calendar.monthrange(year, month)[1])
        return date(year, month, day)
    return None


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
            messages.success(request, f'Summarized "{entry.title}".')
    return _redirect_back(request)


@require_POST
def entry_delete(request, pk):
    """Delete one entry. POST only, so opening the URL never deletes anything."""
    entry = get_object_or_404(Entry, pk=pk)
    entry.delete()
    messages.success(request, f'Deleted "{entry.title}".')
    return _redirect_back(request)


@require_POST
def entry_bulk(request):
    """Mark the checked entries done, or delete them, in one request."""
    # Anything that is not a plausible id is ignored (huge numbers would break SQLite).
    ids = [int(i) for i in request.POST.getlist('ids') if i.isdecimal() and len(i) < 19]
    entries = Entry.objects.filter(pk__in=ids)
    action = request.POST.get('action')
    if not entries or action not in ('done', 'delete'):
        messages.info(request, 'No entries selected.')
    elif action == 'delete':
        _, deleted = entries.delete()
        messages.success(request, f'Deleted {_entries(deleted.get("entries.Entry", 0))}.')
    else:
        still_open = [entry for entry in entries if not entry.done]
        with transaction.atomic():
            for entry in still_open:
                entry.set_done(True)
                entry.save(update_fields=['done', 'done_at', 'updated_at'])
                _create_next_occurrence(entry)  # repeating entries continue, as with Done (S31)
        if still_open:
            messages.success(request, f'Marked {_entries(len(still_open))} as done.')
        else:
            messages.info(request, 'The selected entries are already done.')
    return _redirect_back(request)


def _entries(count):
    return f'{count} {"entry" if count == 1 else "entries"}'


@require_POST
def entry_clear_done(request):
    """Delete every done entry. POST only, so opening the URL never deletes anything."""
    _, deleted = Entry.objects.filter(done=True).delete()
    # The total would also count tag links, so take the entries only.
    count = deleted.get('entries.Entry', 0)
    if count:
        messages.success(request, f'Deleted {count} done {"entry" if count == 1 else "entries"}.')
    else:
        messages.info(request, 'No done entries to delete.')
    return _redirect_back(request)


@require_POST
def entry_suggest_steps(request, pk):
    """Let the AI start an open entry's checklist."""
    entry = get_object_or_404(Entry, pk=pk)
    if entry.can_suggest_steps:
        steps = ai.suggest_steps(entry.title, entry.note)
        if steps is None:
            messages.info(request, 'Steps not available right now.')
        else:
            with transaction.atomic():
                # The AI takes seconds: do not touch steps the user typed meanwhile.
                if entry.can_suggest_steps:
                    entry.subtasks.filter(ai=True).delete()
                    for title in steps:
                        entry.add_subtask(title, ai=True)
    return _redirect_back(request)


@require_POST
def subtask_add(request, pk):
    """Add a step to an entry's checklist, from the edit page."""
    entry = get_object_or_404(Entry, pk=pk)
    form = SubtaskForm(request.POST)
    if form.is_valid():
        entry.add_subtask(form.cleaned_data['title'])
    else:
        messages.error(request, ' '.join(form.errors['title']))
    return _redirect_edit(request, entry.pk)


@require_POST
def subtask_toggle(request, pk):
    """Tick or untick one step; go back to the page the click came from."""
    step = get_object_or_404(Subtask, pk=pk)
    step.done = not step.done
    step.save(update_fields=['done'])
    if request.POST.get('from') == 'edit':
        return _redirect_edit(request, step.entry_id)
    return _redirect_back(request)


@require_POST
def entry_plan(request):
    """Create an AI day plan, with a deterministic fallback when unavailable."""
    open_entries = list(Entry.objects.filter(done=False))
    if not open_entries:
        request.session['day_plan'] = []
        messages.info(request, 'Nothing to plan yet.')
        return _redirect_back(request)

    candidates = [
        {
            'id': entry.pk,
            'title': entry.title,
            'note': entry.note,
            'due_date': entry.due_date.isoformat() if entry.due_date else None,
            'due_time': entry.due_time.isoformat(timespec='minutes') if entry.due_time else None,
            'priority': entry.priority,
        }
        for entry in open_entries
    ]
    suggested = ai.plan_day(candidates)
    plan = _normalise_plan(suggested, open_entries)
    if plan:
        messages.success(request, 'Your day plan is ready.')
    else:
        plan = _fallback_plan(open_entries)
        messages.info(request, 'AI not used; a simple plan was created.')
    request.session['day_plan'] = plan
    return _redirect_back(request)


@require_POST
def subtask_delete(request, pk):
    """Delete one step, from the edit page."""
    step = get_object_or_404(Subtask, pk=pk)
    entry_id = step.entry_id
    step.delete()
    return _redirect_edit(request, entry_id)


@require_POST
def entry_plan_clear(request):
    request.session.pop('day_plan', None)
    messages.success(request, 'Day plan cleared.')
    return _redirect_back(request)


def _normalise_plan(plan, open_entries):
    if not isinstance(plan, list):
        return []
    open_by_id = {entry.pk: entry for entry in open_entries}
    cleaned = []
    seen = set()
    for item in plan:
        if not isinstance(item, dict):
            continue
        entry_id = item.get('id')
        reason = item.get('reason')
        if (
            type(entry_id) is not int
            or entry_id not in open_by_id
            or entry_id in seen
            or not isinstance(reason, str)
            or not reason.strip()
        ):
            continue
        cleaned.append({'id': entry_id, 'reason': reason.strip()[:200]})
        seen.add(entry_id)
        if len(cleaned) == 3:
            break
    return cleaned


def _fallback_plan(entries):
    now = timezone.localtime()
    priority_order = {
        Entry.Priority.HIGH: 0,
        Entry.Priority.MEDIUM: 1,
        Entry.Priority.LOW: 2,
    }
    ordered = sorted(
        entries,
        key=lambda entry: (
            not entry.overdue_at(now),
            entry.due_date is None,
            entry.due_date or date.max,
            entry.due_time is None,
            entry.due_time or time.max,
            priority_order[entry.priority],
            entry.created_at,
            entry.pk,
        ),
    )
    plan = []
    for entry in ordered[:3]:
        if entry.overdue_at(now):
            reason = 'Overdue'
        elif entry.due_date == timezone.localdate():
            reason = 'Due today'
        elif entry.due_date:
            reason = f'Due {entry.due_date.isoformat()}'
        elif entry.priority == Entry.Priority.HIGH:
            reason = 'High priority'
        else:
            reason = 'Open task'
        plan.append({'id': entry.pk, 'reason': reason})
    return plan


def _get_plan_entries(request):
    raw_plan = request.session.get('day_plan', [])
    if not isinstance(raw_plan, list):
        raw_plan = []
    ids = [
        item.get('id')
        for item in raw_plan
        if isinstance(item, dict) and type(item.get('id')) is int
    ]
    entries = Entry.objects.filter(pk__in=ids, done=False).in_bulk()
    plan_entries = []
    cleaned = []
    seen = set()
    for item in raw_plan:
        if not isinstance(item, dict):
            continue
        entry_id = item.get('id')
        reason = item.get('reason')
        entry = entries.get(entry_id)
        if (
            entry is None
            or entry_id in seen
            or not isinstance(reason, str)
            or not reason.strip()
        ):
            continue
        normalized = {'id': entry_id, 'reason': reason.strip()[:200]}
        cleaned.append(normalized)
        plan_entries.append({'entry': entry, 'reason': normalized['reason']})
        seen.add(entry_id)
    if cleaned != raw_plan:
        request.session['day_plan'] = cleaned
    return plan_entries
