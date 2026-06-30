from django.db import models
from apps.proveedores.models import Marca, Categoria


class Producto(models.Model):
    codigo            = models.CharField(max_length=50, unique=True)
    nombre            = models.CharField(max_length=250)
    descripcion       = models.TextField(blank=True, null=True)
    marca             = models.ForeignKey(
        Marca,
        on_delete=models.PROTECT,
        related_name='productos'
    )
    categoria         = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='productos'
    )
    precio_costo      = models.DecimalField(max_digits=14, decimal_places=2)
    precio_venta      = models.DecimalField(max_digits=14, decimal_places=2)
    stock_actual      = models.IntegerField(default=0)
    stock_minimo      = models.IntegerField(default=5)
    fecha_vencimiento = models.DateField(blank=True, null=True)
    imagen            = models.ImageField(
        upload_to='productos/',
        blank=True,
        null=True
    )
    activo        = models.BooleanField(default=True)
    creado_en     = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['nombre']
        indexes  = [
            models.Index(fields=['codigo']),
            models.Index(fields=['marca']),
            models.Index(fields=['categoria']),
            models.Index(fields=['fecha_vencimiento']),
            models.Index(fields=['stock_actual']),
            models.Index(fields=['activo']),
        ]

    def __str__(self):
        return f'[{self.codigo}] {self.nombre}'

    @property
    def stock_bajo(self):
        return self.stock_actual <= self.stock_minimo
    
class HistorialPrecio(models.Model):
    producto       = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='historial_precios'
    )
    precio_anterior = models.DecimalField(max_digits=14, decimal_places=2)
    precio_nuevo    = models.DecimalField(max_digits=14, decimal_places=2)
    cambiado_en     = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name        = 'Historial de Precio'
        verbose_name_plural = 'Historial de Precios'
        ordering = ['-cambiado_en']
        indexes  = [models.Index(fields=['producto', '-cambiado_en'])]

    def __str__(self):
        return f'{self.producto.nombre}: {self.precio_anterior} → {self.precio_nuevo}'