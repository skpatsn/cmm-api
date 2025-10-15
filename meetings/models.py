

# meetings/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator

class Meeting(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_COMPLETED = "COMPLETED"
    STATUS_CANCELLED = "CANCELLED"
    STATUS_CHOICES = (
        (STATUS_PENDING, "Pending"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    )

    APPROVAL_PENDING = "PENDING"
    APPROVAL_APPROVED = "APPROVED"
    APPROVAL_REJECTED = "REJECTED"
    APPROVAL_CHOICES = (
        (APPROVAL_PENDING, "Pending"),
        (APPROVAL_APPROVED, "Approved"),
        (APPROVAL_REJECTED, "Rejected"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="meetings",
        help_text="User who scheduled the meeting",
    )

    # meeting identity & participants
    client_name = models.CharField(max_length=255)
    contact_person = models.CharField(max_length=150)
    designation = models.CharField(max_length=150)
    email = models.EmailField()
    contact_number = models.CharField(max_length=20)
    location = models.CharField(max_length=255, help_text="Default user location for meeting", blank=True, null=True)

    # meeting logistics
    visit_place = models.CharField(max_length=255)
    meeting_purpose = models.TextField()
    meeting_date = models.DateField(default=timezone.now)
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration_minutes = models.PositiveIntegerField(default=0)

    # ⬇  new location field (default from user)
    location = models.CharField(max_length=255, blank=True, null=True)

    # meeting outcome
    discussion_summary = models.TextField(blank=True, null=True)
    path_of_travel = models.CharField(max_length=255, blank=True, null=True)
    distance_km = models.FloatField(default=0.0, validators=[MinValueValidator(0.0)])
    expenses = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, validators=[MinValueValidator(0.0)])
    remarks = models.TextField(blank=True, null=True)

    # status & approval
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    approval_status = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default=APPROVAL_PENDING)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_meetings"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-meeting_date", "-start_time"]
        indexes = [
            models.Index(fields=["meeting_date"]),
            models.Index(fields=["user", "status"]),
            models.Index(fields=["location"]),
        ]

    def save(self, *args, **kwargs):
        # inherit location if not manually set
        if not self.location and self.user and hasattr(self.user, "location"):
            self.location = self.user.location
        # auto duration
        from datetime import datetime
        start_dt = datetime.combine(self.meeting_date, self.start_time)
        end_dt = datetime.combine(self.meeting_date, self.end_time)
        self.duration_minutes = max(0, int((end_dt - start_dt).total_seconds() / 60))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.client_name} @ {self.meeting_date} ({self.user})"
# # meetings/models.py






# from django.db import models

# # Create your models here.
# # meetings/models.py
# from django.db import models
# from django.conf import settings
# from django.utils import timezone
# from django.core.validators import MinValueValidator

# class Meeting(models.Model):
#     STATUS_PENDING = "PENDING"
#     STATUS_COMPLETED = "COMPLETED"
#     STATUS_CANCELLED = "CANCELLED"
#     STATUS_CHOICES = (
#         (STATUS_PENDING, "Pending"),
#         (STATUS_COMPLETED, "Completed"),
#         (STATUS_CANCELLED, "Cancelled"),
#     )

#     APPROVAL_PENDING = "PENDING"
#     APPROVAL_APPROVED = "APPROVED"
#     APPROVAL_REJECTED = "REJECTED"
#     APPROVAL_CHOICES = (
#         (APPROVAL_PENDING, "Pending"),
#         (APPROVAL_APPROVED, "Approved"),
#         (APPROVAL_REJECTED, "Rejected"),
#     )

#     user = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.CASCADE,
#         related_name="meetings",
#         help_text="User who scheduled the meeting"
#     )

#     # meeting identity & participants
#     client_name = models.CharField(max_length=255, help_text="Client / Shipping Line / CHA / Transporter / Landlord / Other")
#     contact_person = models.CharField(max_length=150, help_text="Person to meet")
#     designation = models.CharField(max_length=150)
#     email = models.EmailField()
#     contact_number = models.CharField(max_length=20)

#     # meeting logistics
#     visit_place = models.CharField(max_length=255, help_text="Office or external place")
#     meeting_purpose = models.TextField()
#     meeting_date = models.DateField(default=timezone.now)
#     start_time = models.TimeField()
#     end_time = models.TimeField()
#     duration_minutes = models.PositiveIntegerField(default=0)

#     # meeting outcome & travel/expense
#     discussion_summary = models.TextField(blank=True, null=True)
#     path_of_travel = models.CharField(max_length=255, blank=True, null=True)
#     distance_km = models.FloatField(default=0.0, validators=[MinValueValidator(0.0)])
#     expenses = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, validators=[MinValueValidator(0.0)])
#     remarks = models.TextField(blank=True, null=True)

#     # status & approval
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
#     approval_status = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default=APPROVAL_PENDING)
#     approved_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="approved_meetings"
#     )

#     # audit
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     class Meta:
#         ordering = ["-meeting_date", "-start_time"]
#         indexes = [
#             models.Index(fields=["meeting_date"]),
#             models.Index(fields=["user", "status"]),
#         ]

#     def calculate_duration(self):
#         from datetime import datetime
#         start_dt = datetime.combine(self.meeting_date, self.start_time)
#         end_dt = datetime.combine(self.meeting_date, self.end_time)
#         delta = end_dt - start_dt
#         minutes = max(0, int(delta.total_seconds() / 60))
#         self.duration_minutes = minutes
#         return self.duration_minutes

#     def save(self, *args, **kwargs):
#         # auto-calc duration on save
#         self.calculate_duration()
#         super().save(*args, **kwargs)

#     def __str__(self):
#         return f"{self.client_name} @ {self.meeting_date} ({self.user})"
