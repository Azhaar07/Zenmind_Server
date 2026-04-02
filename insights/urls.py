from django.urls import path

from .views import ProductivityStatsAPIView

urlpatterns = [
    path("stats/", ProductivityStatsAPIView.as_view(), name="insights-stats"),
]

