from django.db import models
from django.conf import settings

class Reminder(models.Model):
    user = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='reminders'
    )

    REPEAT_CHOICES = [
        ('once', 'Once'),
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    scheduled_at = models.DateTimeField()
    next_run_at = models.DateTimeField()

    repeat = models.CharField(
        max_length=20,
        choices=REPEAT_CHOICES,
        default='once'
    )

    is_active = models.BooleanField(default=True)

    last_sent_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class EmailHistory(models.Model):

    reminder = models.ForeignKey(
        Reminder,
        on_delete=models.CASCADE,
        related_name='email_history'
    )

    subject = models.CharField(max_length=255)

    sent_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(max_length=20)

    error_message = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.subject} - {self.status}"