from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import LocalDespacho
from .serializers import LocalDespachoSerializer


class LocalDespachoViewSet(viewsets.ModelViewSet):
    queryset         = LocalDespacho.objects.filter(activo=True)
    serializer_class = LocalDespachoSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['activo']
    search_fields    = ['nombre', 'direccion']
    ordering         = ['nombre']
