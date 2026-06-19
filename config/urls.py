from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth JWT
    path('api/v1/auth/token/',         TokenObtainPairView.as_view(),  name='token_obtain_pair'),
    path('api/v1/auth/token/refresh/', TokenRefreshView.as_view(),     name='token_refresh'),

    # Apps
    path('api/v1/', include('apps.productos.urls')),
    path('api/v1/', include('apps.proveedores.urls')),
    path('api/v1/', include('apps.inventario.urls')),
    path('api/v1/', include('apps.facturacion.urls')),
    path('api/v1/', include('apps.locales.urls')),
    path('api/v1/', include('apps.reportes.urls')),

    # Swagger
    path('api/schema/',         SpectacularAPIView.as_view(),                            name='schema'),
    path('api/schema/swagger/', SpectacularSwaggerView.as_view(url_name='schema'),       name='swagger-ui'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)