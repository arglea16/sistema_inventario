from django.urls import path
from .views import (
    ReporteInventarioView,
    ReporteStockBajoView,
    ReporteFacturasView,
    ReporteVencimientosView,
)

urlpatterns = [
    path('reportes/inventario/',   ReporteInventarioView.as_view(),   name='reporte-inventario'),
    path('reportes/stock-bajo/',   ReporteStockBajoView.as_view(),    name='reporte-stock-bajo'),
    path('reportes/facturas/',     ReporteFacturasView.as_view(),     name='reporte-facturas'),
    path('reportes/vencimientos/', ReporteVencimientosView.as_view(), name='reporte-vencimientos'),
]