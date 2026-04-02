from rest_framework.routers import DefaultRouter

from .views import BehaviorLogViewSet

router = DefaultRouter()
router.register("logs", BehaviorLogViewSet, basename="behavior-log")

urlpatterns = router.urls

