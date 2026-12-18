from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from datetime import datetime
from zoneinfo import ZoneInfo
from django.utils import timezone
from django.contrib.auth.decorators import login_required

from .models import Reminder, EmailHistory


@login_required
def dashboard(request):

    error_message = ''

    if request.method == 'POST':

        title = request.POST.get('title')
        description = request.POST.get('description')
        scheduled_at = request.POST.get('scheduled_at')
        repeat = request.POST.get('repeat')

        if not scheduled_at:
            error_message = "Please select a date and time."

        else:
            scheduled_time = datetime.fromisoformat(scheduled_at)
            scheduled_time = scheduled_time.replace(
                tzinfo=ZoneInfo('Asia/Kolkata')
            )

            if scheduled_time <= timezone.now():
                error_message = "Please select a future date and time."

            else:
                Reminder.objects.create(
                    user=request.user,
                    title=title,
                    description=description,
                    scheduled_at=scheduled_time,
                    next_run_at=scheduled_time,
                    repeat=repeat
                )

                return redirect('dashboard')

    # Get only logged-in user's reminders
    reminders = Reminder.objects.filter(user=request.user)

    # Search reminders
    search_query = request.GET.get('search', '')

    if search_query:
        reminders = reminders.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Filter by status
    status_filter = request.GET.get('status', '')

    if status_filter == 'active':
        reminders = reminders.filter(is_active=True)

    elif status_filter == 'paused':
        reminders = reminders.filter(
            is_active=False
        ).exclude(
            repeat='once',
            last_sent_at__isnull=False
        )

    elif status_filter == 'completed':
        reminders = reminders.filter(
            repeat='once',
            is_active=False,
            last_sent_at__isnull=False
        )

    # Filter by repeat type
    repeat_filter = request.GET.get('repeat', '')

    if repeat_filter:
        reminders = reminders.filter(repeat=repeat_filter)

    reminders = reminders.order_by('-is_active', 'next_run_at')

    # Dashboard Analytics
    user_reminders = Reminder.objects.filter(user=request.user)

    total_reminders = user_reminders.count()

    active_reminders = user_reminders.filter(
        is_active=True
    ).count()

    completed_reminders = user_reminders.filter(
        repeat='once',
        is_active=False,
        last_sent_at__isnull=False
    ).count()

    successful_emails = EmailHistory.objects.filter(
        reminder__user=request.user,
        status='Success'
    ).count()

    context = {
        'reminders': reminders,
        'total_reminders': total_reminders,
        'active_reminders': active_reminders,
        'completed_reminders': completed_reminders,
        'successful_emails': successful_emails,
        'search_query': search_query,
        'status_filter': status_filter,
        'repeat_filter': repeat_filter,
        'error_message': error_message,
    }

    return render(request, 'reminders/dashboard.html', context)


@login_required
def delete_reminder(request, reminder_id):

    if request.method == 'POST':

        reminder = get_object_or_404(
            Reminder,
            id=reminder_id,
            user=request.user
        )

        reminder.delete()

    return redirect('dashboard')


@login_required
def toggle_reminder(request, reminder_id):

    if request.method == 'POST':

        reminder = get_object_or_404(
            Reminder,
            id=reminder_id,
            user=request.user
        )

        # Prevent completed one-time reminders from being resumed
        if (
            not reminder.is_active
            and reminder.repeat == 'once'
            and reminder.last_sent_at
        ):
            return redirect('dashboard')

        reminder.is_active = not reminder.is_active
        reminder.save()

    return redirect('dashboard')


@login_required
def edit_reminder(request, reminder_id):

    reminder = get_object_or_404(
        Reminder,
        id=reminder_id,
        user=request.user
    )

    error_message = ''

    if request.method == 'POST':

        title = request.POST.get('title')
        description = request.POST.get('description')
        scheduled_at = request.POST.get('scheduled_at')
        repeat = request.POST.get('repeat')

        if not scheduled_at:
            error_message = "Please select a date and time."

        else:
            scheduled_time = datetime.fromisoformat(scheduled_at)
            scheduled_time = scheduled_time.replace(
                tzinfo=ZoneInfo('Asia/Kolkata')
            )

            if scheduled_time <= timezone.now():
                error_message = "Please select a future date and time."

            else:
                reminder.title = title
                reminder.description = description
                reminder.scheduled_at = scheduled_time
                reminder.next_run_at = scheduled_time
                reminder.repeat = repeat

                reminder.save()

                return redirect('dashboard')

    return render(
        request,
        'reminders/edit_reminder.html',
        {
            'reminder': reminder,
            'error_message': error_message
        }
    )


@login_required
def email_history(request):

    history = EmailHistory.objects.filter(
        reminder__user=request.user
    ).order_by('-sent_at')

    return render(
        request,
        'reminders/email_history.html',
        {'history': history}
    )


