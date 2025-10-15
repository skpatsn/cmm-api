# meetings/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("meetings/create/", views.MeetingCreateAPIView.as_view(), name="meeting-create"),
    path("meetings/my/", views.UserMeetingsListAPIView.as_view(), name="meeting-list"),
    path("meetings/upcoming/", views.UpcomingMeetingsAPIView.as_view(), name="meeting-upcoming"),
    path("meetings/completed/", views.CompletedMeetingsAPIView.as_view(), name="meeting-completed"),
    path("meetings/<int:pk>/approve/", views.MeetingApprovalAPIView.as_view(), name="meeting-approve"),
    path("reports/expenses/", views.ExpenseSummaryAPIView.as_view(), name="report-expenses"),
    path("meetings/<int:pk>/", views.MeetingDetailAPIView.as_view(), name="meeting-detail"),
]