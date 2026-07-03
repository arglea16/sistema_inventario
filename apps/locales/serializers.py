from rest_framework import serializers
from .models import LocalDespacho


class LocalDespachoSerializer(serializers.ModelSerializer):
    class Meta:
        model  = LocalDespacho
        fields = '__all__'
        read_only_fields = ['creado_en']