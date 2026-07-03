from django.db import models


class LocalDespacho(models.Model):
    nombre    = models.CharField(max_length=200)
    direccion = models.TextField()
    telefono  = models.CharField(max_length=20, blank=True, null=True)
    activo    = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name        = 'Local de Despacho'
        verbose_name_plural = 'Locales de Despacho'
        ordering = ['nombre']
        indexes  = [
            models.Index(fields=['activo']),
        ]

    def __str__(self):
        return self.nombre
