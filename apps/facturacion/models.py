from django.db import models
from apps.locales.models import LocalDespacho
from apps.productos.models import Producto


class Factura(models.Model):

    ESTADO_CHOICES = [
        ('BORRADOR',  'Borrador'),
        ('EMITIDA',   'Emitida'),
        ('CANCELADA', 'Cancelada'),
    ]

    numero          = models.CharField(max_length=30, unique=True)
    local_despacho  = models.ForeignKey(
        LocalDespacho,
        on_delete=models.PROTECT,
        related_name='facturas'
    )
    cliente_nombre  = models.CharField(max_length=200)
    cliente_rif     = models.CharField(max_length=20, blank=True, null=True)
    estado          = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='BORRADOR')
    total           = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    fecha_emision   = models.DateField(auto_now_add=True)
    notas           = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name        = 'Factura'
        verbose_name_plural = 'Facturas'
        ordering = ['-fecha_emision']
        indexes  = [
            models.Index(fields=['numero']),
            models.Index(fields=['estado']),
            models.Index(fields=['local_despacho']),
            models.Index(fields=['-fecha_emision']),
        ]

    def __str__(self):
        return f'Factura {self.numero} — {self.cliente_nombre} [{self.estado}]'

    def calcular_total(self):
        total = sum(d.subtotal for d in self.detalles.all())
        self.total = total
        self.save(update_fields=['total'])


class DetalleFactura(models.Model):
    factura         = models.ForeignKey(
        Factura,
        on_delete=models.CASCADE,
        related_name='detalles'
    )
    producto        = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='detalles_factura'
    )
    cantidad        = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=14, decimal_places=2)
    subtotal        = models.DecimalField(max_digits=16, decimal_places=2, default=0)

    class Meta:
        verbose_name        = 'Detalle de Factura'
        verbose_name_plural = 'Detalles de Factura'
        indexes = [
            models.Index(fields=['factura']),
            models.Index(fields=['producto']),
        ]

    def __str__(self):
        return f'{self.producto.nombre} x{self.cantidad} — {self.subtotal}'

    def save(self, *args, **kwargs):
        # Calcular subtotal automáticamente antes de guardar
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)
        # Recalcular total de la factura
        self.factura.calcular_total()
