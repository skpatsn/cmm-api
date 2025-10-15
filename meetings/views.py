from django.shortcuts import render

# Create your views here.
# meetings/views.py
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum
from django.utils import timezone
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth
from .models import Meeting
from .serializers import (
    MeetingCreateSerializer,
    MeetingDetailSerializer,
    ApprovalSerializer
)
from .permissions import IsHOOrMgmt
from rest_framework.views import APIView



# 🔹 List all meetings OR create a new one
class MeetingListCreateAPIView(generics.ListCreateAPIView):
    queryset = Meeting.objects.all().order_by('-id')
    serializer_class = MeetingCreateSerializer


# 🔹 Retrieve, update, or delete a specific meeting by ID
class MeetingDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Meeting.objects.all()
    serializer_class = MeetingCreateSerializer
# Create meeting (user creates own meeting)
class MeetingCreateAPIView(generics.CreateAPIView):
    serializer_class = MeetingCreateSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        user = self.request.user
        meeting = serializer.save(user=user)
        # If location is blank, fill from user
        if not meeting.location and user.location:
            meeting.location = user.location
        request_id = self.request.data.get("request_id")
        if request_id and Meeting.objects.filter(request_id=request_id).exists():
            return Response({"detail": "Duplicate request ignored"}, status=200)
        
        serializer.save(user=self.request.user)

# List meetings for logged-in user
class UserMeetingsListAPIView(generics.ListAPIView):
    serializer_class = MeetingDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # HO/MGMT can see everything; regular users only their own
        if getattr(user, "role", "").upper() in ["HO", "MGMT"]:
            return Meeting.objects.all().order_by("-meeting_date", "-start_time")
        return Meeting.objects.filter(user=user).order_by("-meeting_date", "-start_time")

# Upcoming meetings (today + future) for user
class UpcomingMeetingsAPIView(generics.ListAPIView):
    serializer_class = MeetingDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        today = timezone.localdate()
        qs = Meeting.objects.filter(meeting_date__gte=today)
        if getattr(user, "role", "").upper() not in ["HO", "MGMT"]:
            qs = qs.filter(user=user)
        return qs.order_by("meeting_date", "start_time")

# Completed meetings for user
class CompletedMeetingsAPIView(generics.ListAPIView):
    serializer_class = MeetingDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Meeting.objects.filter(status=Meeting.STATUS_COMPLETED)
        if getattr(user, "role", "").upper() not in ["HO", "MGMT"]:
            qs = qs.filter(user=user)
        return qs.order_by("-meeting_date", "-start_time")

# HO approval endpoint (approve/reject)
class MeetingApprovalAPIView(APIView):
    permission_classes = [IsAuthenticated, IsHOOrMgmt]

    def post(self, request, pk):
        try:
            meeting = Meeting.objects.get(pk=pk)
        except Meeting.DoesNotExist:
            return Response({"detail": "Meeting not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        approval = serializer.validated_data["approval"]
        remarks = serializer.validated_data.get("remarks", "")

        meeting.approval_status = approval
        meeting.approved_by = request.user
        if approval == "APPROVED":
            # business rule: approved meetings remain same status; funds can be disbursed externally
            pass
        else:
            # if rejected maybe keep status PENDING or set as CANCELLED depending on your flow
            pass
        meeting.remarks = (meeting.remarks or "") + f"\nHO Remark: {remarks}"
        meeting.save()
        return Response({"detail": f"Meeting {approval.lower()}."}, status=status.HTTP_200_OK)

# Reports endpoints
class ExpenseSummaryAPIView(APIView):
    """
    Return expense summary grouped by day/week/month/quarter/year based on query param `period`.
    period: day | week | month | year
    optional params: start_date, end_date (YYYY-MM-DD)
    """
    permission_classes = [IsAuthenticated, IsHOOrMgmt]

    def get(self, request):
        period = request.query_params.get("period", "month")
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")

        qs = Meeting.objects.all()

        if start_date:
            qs = qs.filter(meeting_date__gte=start_date)
        if end_date:
            qs = qs.filter(meeting_date__lte=end_date)

        # group & aggregate
        if period == "day":
            grouped = qs.annotate(period=TruncDay("meeting_date")).values("period").annotate(total=Sum("expenses")).order_by("period")
        elif period == "week":
            grouped = qs.annotate(period=TruncWeek("meeting_date")).values("period").annotate(total=Sum("expenses")).order_by("period")
        elif period == "month":
            grouped = qs.annotate(period=TruncMonth("meeting_date")).values("period").annotate(total=Sum("expenses")).order_by("period")
        elif period == "year":
            # use month grouping with year extraction to simulate year buckets
            grouped = qs.extra(select={"year": "YEAR(meeting_date)"}).values("year").annotate(total=Sum("expenses")).order_by("year")
        else:
            return Response({"detail": "Invalid period param"}, status=400)

        return Response(list(grouped), status=200)
    
    