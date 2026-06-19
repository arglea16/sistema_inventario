from rest_framework import serializers
from .models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    stock_bajo = serializers.BooleanField(read_only=True)

    class Meta:
        model  = Producto
        fields = '__all__'
        read_only_fields = ['creado_en', 'actualizado_en', 'stock_bajo']
