from django.contrib import admin
from django.urls import include, path
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


class ApiRootView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "name": "ZenMind API",
                "version": "1.0.0",
                "routes": {
                    "auth": "/api/auth/",
                    "goals": "/api/goals/",
                    "tasks": "/api/tasks/",
                    "schedule": "/api/schedule/",
                    "behavior": "/api/behavior/",
                    "insights": "/api/insights/stats/",
                },
            }
        )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", ApiRootView.as_view(), name="api-root"),
    path("api/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/", include("users.urls")),
    path("api/goals/", include("goals.urls")),
    path("api/tasks/", include("tasks.urls")),
    path("api/schedule/", include("scheduler.urls")),
    path("api/behavior/", include("behavior.urls")),
    path("api/insights/", include("insights.urls")),
]
