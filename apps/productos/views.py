import os
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import F
from .models import Producto, HistorialPrecio
from .serializers import ProductoSerializer
from datetime import timedelta
from django.utils import timezone


class ProductoViewSet(viewsets.ModelViewSet):
    queryset         = Producto.objects.filter(activo=True).select_related('marca', 'categoria')
    serializer_class = ProductoSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['categoria', 'marca', 'activo']
    search_fields    = ['nombre', 'codigo']
    ordering_fields  = ['nombre', 'precio_venta', 'stock_actual']
    ordering         = ['nombre']

#Decorador para endpoint personalizado STOK-BAJO
    @action(detail=False, methods=['get'], url_path='stock-bajo')
    def stock_bajo(self, request):
        productos = self.get_queryset().filter(stock_actual__lte=F('stock_minimo'))
        serializer = self.get_serializer(productos, many=True)
        return Response(serializer.data)

#Decorador para endpoint personalizado Subir-Imagen De productos
    @action(
        detail=True,
        methods=['post'],
        url_path='subir-imagen',
        parser_classes=[MultiPartParser, FormParser]
    )
    def subir_imagen(self, request, pk=None):
        producto = self.get_object()
        imagen = request.FILES.get('imagen')

        if not imagen:
            return Response(
                {'error': 'No se envió ningún archivo de imagen.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validar por extensión del archivo (más confiable que content_type)
        extensiones_validas = ['.jpg', '.jpeg', '.png', '.webp']
        extension = os.path.splitext(imagen.name)[1].lower()

        if extension not in extensiones_validas:
            return Response(
                {'error': f'Formato no permitido ({extension}). Usa JPG, PNG o WEBP.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validar tamaño máximo (5 MB)
        max_size = 5 * 1024 * 1024
        if imagen.size > max_size:
            return Response(
                {'error': 'La imagen no puede superar los 5 MB.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        producto.imagen = imagen
        producto.save(update_fields=['imagen'])

        serializer = self.get_serializer(producto)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    #Decorador personalizado  Para endpoint de Productos Proximos a vencer 
    @action(detail=False, methods=['get'], url_path='proximos-vencer')
    def proximos_vencer(self, request):
        hoy = timezone.now().date()
        limite = hoy + timedelta(days=30)
        productos = self.get_queryset().filter(
            fecha_vencimiento__isnull=False,
            fecha_vencimiento__lte=limite,
            fecha_vencimiento__gte=hoy
        ).order_by('fecha_vencimiento')
        serializer = self.get_serializer(productos, many=True)
        return Response(serializer.data)
    
    #Decorador Para endpoint personalizado ActualizarPrecio
    @action(detail=True, methods=['patch'], url_path='actualizar-precio')
    def actualizar_precio(self, request, pk=None):
        producto = self.get_object()
        nuevo_precio = request.data.get('precio_venta')

        if nuevo_precio is None:
            return Response(
                {'error': 'Debes enviar el campo precio_venta.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        precio_anterior = producto.precio_venta

        HistorialPrecio.objects.create(
            producto=producto,
            precio_anterior=precio_anterior,
            precio_nuevo=nuevo_precio
        )

        producto.precio_venta = nuevo_precio
        producto.save(update_fields=['precio_venta'])

        serializer = self.get_serializer(producto)
        return Response(serializer.data, status=status.HTTP_200_OK)