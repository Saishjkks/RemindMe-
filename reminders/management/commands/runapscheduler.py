from django.core.management.base import BaseCommand
from apscheduler.schedulers.blocking import BlockingScheduler
from django_apscheduler.jobstores import register_events
from reminders.tasks import check_due_reminders


class Command(BaseCommand):
    help = "Runs the RemindMe background scheduler"

    def handle(self, *args, **options):
        scheduler = BlockingScheduler()

        #scheduler.add_jobstore(DjangoJobStore(), "default")

        scheduler.add_job(
            check_due_reminders,
            trigger="interval",
            seconds=30,
            id="check_due_reminders",
            replace_existing=True,
            max_instances=1,
        )

        register_events(scheduler)

        self.stdout.write(
            self.style.SUCCESS("RemindMe scheduler started!")
        )

        try:
            scheduler.start()
        except KeyboardInterrupt:
            scheduler.shutdown()
            self.stdout.write("Scheduler stopped.")