from rest_framework import serializers
from .models import MovimientoInventario


class MovimientoInventarioSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)

    class Meta:
        model  = MovimientoInventario
        fields = '__all__'
        read_only_fields = ['creado_en']