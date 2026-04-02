from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import GenerateAITasksAPIView, TaskViewSet

router = DefaultRouter()
router.register("", TaskViewSet, basename="task")

urlpatterns = [
    path("generate-ai/", GenerateAITasksAPIView.as_view(), name="task-generate-ai"),
]
urlpatterns += router.urls

