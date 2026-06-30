from rest_framework.routers import DefaultRouter
from .views import CategoriaViewSet, ProveedorViewSet, MarcaViewSet

router = DefaultRouter()
router.register(r'categorias', CategoriaViewSet, basename='categoria')
router.register(r'proveedores', ProveedorViewSet, basename='proveedor')
router.register(r'marcas', MarcaViewSet, basename='marca')

urlpatterns = router.urls