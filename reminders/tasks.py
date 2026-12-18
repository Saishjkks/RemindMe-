
import os

from datetime import timedelta
from calendar import monthrange

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import Reminder, EmailHistory


def send_reminder_email(reminder):

    sender_email = os.getenv("EMAIL_HOST_USER")

    if not reminder.user or not reminder.user.email:
        raise ValueError(
            "Reminder owner does not have an email address."
        )

    recipient_email = reminder.user.email

    subject = f"RemindMe: {reminder.title}"

    message = f"""
Hello {reminder.user.username}!

This is your scheduled reminder.

Reminder: {reminder.title}

Description:
{reminder.description}

Regards,
RemindMe
"""

    sent = send_mail(
        subject=subject,
        message=message,
        from_email=sender_email,
        recipient_list=[recipient_email],
        fail_silently=False,
    )

    if sent != 1:
        raise Exception("Email was not sent successfully.")

    return recipient_email, subject


def calculate_next_run(reminder, now):

    next_run = reminder.next_run_at

    if reminder.repeat == 'once':
        return None

    elif reminder.repeat == 'daily':

        while next_run <= now:
            next_run += timedelta(days=1)

    elif reminder.repeat == 'weekly':

        while next_run <= now:
            next_run += timedelta(weeks=1)

    elif reminder.repeat == 'monthly':

        while next_run <= now:

            month = next_run.month + 1
            year = next_run.year

            if month > 12:
                month = 1
                year += 1

            day = min(
                next_run.day,
                monthrange(year, month)[1]
            )

            next_run = next_run.replace(
                year=year,
                month=month,
                day=day
            )

    return next_run


def check_due_reminders():

    now = timezone.now()

    due_reminder_ids = list(
        Reminder.objects.filter(
            is_active=True,
            next_run_at__lte=now
        ).values_list('id', flat=True)
    )

    for reminder_id in due_reminder_ids:

        try:

            with transaction.atomic():

                reminder = (
                    Reminder.objects
                    .select_for_update()
                    .get(
                        id=reminder_id,
                        is_active=True,
                        next_run_at__lte=timezone.now()
                    )
                )

                recipient_email, subject = send_reminder_email(
                    reminder
                )

                reminder.last_sent_at = timezone.now()

                next_run = calculate_next_run(
                    reminder,
                    timezone.now()
                )

                if next_run is None:

                    reminder.is_active = False

                else:

                    reminder.next_run_at = next_run

                reminder.save()

                EmailHistory.objects.create(
                    reminder=reminder,
                    subject=subject,
                    status='Success'
                )

                print(
                    f"Email sent successfully to "
                    f"{recipient_email}: {reminder.title}"
                )

        except Reminder.DoesNotExist:
            # Another process may have already handled it.
            continue

        except Exception as error:

            EmailHistory.objects.create(
                reminder_id=reminder_id,
                subject="Reminder delivery failed",
                status='Failed',
                error_message=str(error)
            )

            print(
                f"Reminder failed: {reminder_id}: {error}"
            )
