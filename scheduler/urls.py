from django.urls import path

from .views import NextTaskAPIView, OptimizeScheduleAPIView, ReplanScheduleAPIView

urlpatterns = [
    path("optimize/", OptimizeScheduleAPIView.as_view(), name="schedule-optimize"),
    path("next-task/", NextTaskAPIView.as_view(), name="schedule-next-task"),
    path("replan/", ReplanScheduleAPIView.as_view(), name="schedule-replan"),
]

