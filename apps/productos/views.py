from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Producto
from .serializers import ProductoSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    queryset         = Producto.objects.filter(activo=True).select_related('marca', 'categoria')
    serializer_class = ProductoSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['categoria', 'marca', 'activo']
    search_fields    = ['nombre', 'codigo']
    ordering_fields  = ['nombre', 'precio_venta', 'stock_actual']
    ordering         = ['nombre']

