from rest_framework import permissions, viewsets

from .models import BehaviorLog
from .serializers import BehaviorLogSerializer


class BehaviorLogViewSet(viewsets.ModelViewSet):
    serializer_class = BehaviorLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return BehaviorLog.objects.filter(user=self.request.user).select_related("task")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

