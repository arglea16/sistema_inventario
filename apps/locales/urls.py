from rest_framework.routers import DefaultRouter
from .views import LocalDespachoViewSet

router = DefaultRouter()
router.register(r'locales', LocalDespachoViewSet, basename='local')

urlpatterns = router.urls