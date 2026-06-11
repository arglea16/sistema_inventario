from django.contrib import admin
from .models import Proveedor, Marca, Categoria

admin.site.register(Categoria)
admin.site.register(Proveedor)
admin.site.register(Marca)