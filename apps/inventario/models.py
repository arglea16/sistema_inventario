from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.productos.models import Producto


class MovimientoInventario(models.Model):

    TIPO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SALIDA',  'Salida'),
        ('AJUSTE',  'Ajuste'),
    ]

    producto   = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='movimientos'
    )
    tipo       = models.CharField(max_length=20, choices=TIPO_CHOICES)
    cantidad   = models.IntegerField()
    referencia = models.CharField(max_length=100, blank=True, null=True)
    motivo     = models.TextField(blank=True, null=True)
    creado_en  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name        = 'Movimiento de Inventario'
        verbose_name_plural = 'Movimientos de Inventario'
        ordering = ['-creado_en']
        indexes  = [
            models.Index(fields=['producto']),
            models.Index(fields=['tipo']),
            models.Index(fields=['-creado_en']),
        ]

    def __str__(self):
        return f'{self.tipo} — {self.producto.nombre} ({self.cantidad})'


@receiver(post_save, sender=MovimientoInventario)
def actualizar_stock(sender, instance, created, **kwargs):
    """
    Signal que se dispara cada vez que se guarda un MovimientoInventario.
    Actualiza el stock_actual del producto según el tipo de movimiento.
    """
    if created:
        producto = instance.producto
        if instance.tipo == 'ENTRADA':
            producto.stock_actual += instance.cantidad
        elif instance.tipo == 'SALIDA':
            producto.stock_actual -= instance.cantidad
        elif instance.tipo == 'AJUSTE':
            # En ajuste la cantidad es el nuevo valor absoluto
            producto.stock_actual = instance.cantidad
        producto.save(update_fields=['stock_actual'])
