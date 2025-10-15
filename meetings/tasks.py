from celery import shared_task
from django.utils import timezone
from .models import Meeting
from django.core.mail import send_mail

@shared_task
def send_upcoming_meeting_reminders(days_before=1):
    """
    Send email reminders for meetings scheduled in `days_before`.
    Schedule this task via celery beat daily.
    """
    target_date = timezone.localdate() + timezone.timedelta(days=days_before)
    meetings = Meeting.objects.filter(meeting_date=target_date)
    for m in meetings:
        # example: send mail to the meeting creator & their email field
        subject = f"Reminder: Meeting with {m.client_name} on {m.meeting_date}"
        body = f"Hi {m.user},\n\nThis is a reminder for your meeting:\nClient: {m.client_name}\nDate: {m.meeting_date}\nTime: {m.start_time}\nPlace: {m.visit_place}\n\nRegards"
        try:
            send_mail(subject, body, "no-reply@example.com", [m.user.email, m.email])
        except Exception as e:
            # log exception in real app
            print("Mail error:", e)
