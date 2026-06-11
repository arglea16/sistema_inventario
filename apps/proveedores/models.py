from django.db import models


class Categoria(models.Model):
    nombre      = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name        = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']
        indexes  = [models.Index(fields=['nombre'])]

    def __str__(self):
        return self.nombre


class Proveedor(models.Model):
    nombre    = models.CharField(max_length=200)
    rif       = models.CharField(max_length=20, unique=True)
    telefono  = models.CharField(max_length=20, blank=True, null=True)
    email     = models.EmailField(blank=True, null=True)
    direccion = models.TextField(blank=True, null=True)
    activo    = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name        = 'Proveedor'
        verbose_name_plural = 'Proveedores'
        ordering = ['nombre']
        indexes  = [
            models.Index(fields=['rif']),
            models.Index(fields=['activo']),
        ]

    def __str__(self):
        return f'{self.nombre} ({self.rif})'


class Marca(models.Model):
    nombre    = models.CharField(max_length=150)
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name='marcas'
    )
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name        = 'Marca'
        verbose_name_plural = 'Marcas'
        ordering = ['nombre']
        unique_together = [['nombre', 'proveedor']]
        indexes = [models.Index(fields=['proveedor'])]

    def __str__(self):
        return f'{self.nombre} — {self.proveedor.nombre}'