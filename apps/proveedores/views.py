from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Categoria, Proveedor, Marca
from .serializers import CategoriaSerializer, ProveedorSerializer, MarcaSerializer


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset         = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ['nombre']
    ordering         = ['nombre']


class ProveedorViewSet(viewsets.ModelViewSet):
    queryset         = Proveedor.objects.filter(activo=True)
    serializer_class = ProveedorSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['activo']
    search_fields    = ['nombre', 'rif']
    ordering         = ['nombre']


class MarcaViewSet(viewsets.ModelViewSet):
    queryset         = Marca.objects.filter(activo=True).select_related('proveedor')
    serializer_class = MarcaSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['proveedor', 'activo']
    search_fields    = ['nombre']
    ordering         = ['nombre']
