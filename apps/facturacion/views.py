from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Factura, DetalleFactura
from .serializers import FacturaSerializer, DetalleFacturaSerializer
from apps.inventario.models import MovimientoInventario


class FacturaViewSet(viewsets.ModelViewSet):
    queryset         = Factura.objects.prefetch_related('detalles__producto').select_related('local_despacho').all()
    serializer_class = FacturaSerializer
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['estado', 'local_despacho']
    search_fields    = ['numero', 'cliente_nombre', 'cliente_rif']
    ordering         = ['-fecha_emision']

    @action(detail=True, methods=['post'], url_path='despachar')
    def despachar(self, request, pk=None):
        factura = self.get_object()

        if factura.estado != 'BORRADOR':
            return Response(
                {'error': f'La factura está en estado {factura.estado} y no puede despacharse.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validar stock suficiente para todos los detalles
        for detalle in factura.detalles.all():
            if detalle.producto.stock_actual < detalle.cantidad:
                return Response(
                    {
                        'error': f'Stock insuficiente para {detalle.producto.nombre}. '
                                 f'Stock disponible: {detalle.producto.stock_actual}, '
                                 f'Solicitado: {detalle.cantidad}'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Descontar stock — crear movimiento SALIDA por cada detalle
        for detalle in factura.detalles.all():
            MovimientoInventario.objects.create(
                producto=detalle.producto,
                tipo='SALIDA',
                cantidad=detalle.cantidad,
                referencia=factura.numero,
                motivo=f'Despacho factura {factura.numero}'
            )

        factura.estado = 'EMITIDA'
        factura.save(update_fields=['estado'])

        serializer = self.get_serializer(factura)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='cancelar')
    def cancelar(self, request, pk=None):
        factura = self.get_object()

        if factura.estado == 'CANCELADA':
            return Response(
                {'error': 'La factura ya está cancelada.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Si estaba EMITIDA hay que revertir el stock
        if factura.estado == 'EMITIDA':
            for detalle in factura.detalles.all():
                MovimientoInventario.objects.create(
                    producto=detalle.producto,
                    tipo='ENTRADA',
                    cantidad=detalle.cantidad,
                    referencia=factura.numero,
                    motivo=f'Reversión por cancelación factura {factura.numero}'
                )

        factura.estado = 'CANCELADA'
        factura.save(update_fields=['estado'])

        serializer = self.get_serializer(factura)
        return Response(serializer.data, status=status.HTTP_200_OK)


class DetalleFacturaViewSet(viewsets.ModelViewSet):
    queryset         = DetalleFactura.objects.select_related('factura', 'producto').all()
    serializer_class = DetalleFacturaSerializer
    filter_backends  = [DjangoFilterBackend]
    filterset_fields = ['factura', 'producto']