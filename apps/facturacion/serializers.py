from rest_framework import serializers
from .models import Factura, DetalleFactura


class DetalleFacturaSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)

    class Meta:
        model  = DetalleFactura
        fields = '__all__'
        read_only_fields = ['subtotal']


class FacturaSerializer(serializers.ModelSerializer):
    detalles            = DetalleFacturaSerializer(many=True, read_only=True)
    local_despacho_nombre = serializers.CharField(source='local_despacho.nombre', read_only=True)

    class Meta:
        model  = Factura
        fields = '__all__'
        read_only_fields = ['total', 'fecha_emision', 'estado']