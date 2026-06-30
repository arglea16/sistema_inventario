from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import MovimientoInventario
from .serializers import MovimientoInventarioSerializer


class MovimientoInventarioViewSet(viewsets.ModelViewSet):
    queryset         = MovimientoInventario.objects.select_related('producto').all()
    serializer_class = MovimientoInventarioSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['producto', 'tipo']
    search_fields    = ['referencia', 'motivo']
    ordering_fields  = ['creado_en']
    ordering         = ['-creado_en']