import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from apps.productos.models import Producto
from apps.facturacion.models import Factura
from apps.inventario.models import MovimientoInventario


# ── Estilos reutilizables ─────────────────────────────────────────────────────
def estilo_cabecera(ws, fila, columnas, color="1A3A5C"):
    fill   = PatternFill(fill_type="solid", fgColor=color)
    font   = Font(bold=True, color="FFFFFF", size=11)
    borde  = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"),  bottom=Side(style="thin")
    )
    for col in range(1, columnas + 1):
        cell = ws.cell(row=fila, column=col)
        cell.fill      = fill
        cell.font      = font
        cell.border    = borde
        cell.alignment = Alignment(horizontal="center", vertical="center")


def estilo_fila(ws, fila, columnas, par=True):
    fill  = PatternFill(fill_type="solid", fgColor="EBF4FD" if par else "FFFFFF")
    borde = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"),  bottom=Side(style="thin")
    )
    for col in range(1, columnas + 1):
        cell = ws.cell(row=fila, column=col)
        cell.fill      = fill
        cell.border    = borde
        cell.alignment = Alignment(vertical="center")


def autofit(ws):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = min(max_len + 4, 50)


# ── Reporte 1: Inventario Completo ────────────────────────────────────────────
class ReporteInventarioView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wb = openpyxl.Workbook()

        # ── Hoja 1: Todos los productos ──
        ws1 = wb.active
        ws1.title = "Inventario Completo"

        ws1.row_dimensions[1].height = 30
        cabeceras = [
            "Código", "Nombre", "Categoría", "Marca", "Proveedor",
            "Precio Costo", "Precio Venta", "Stock Actual",
            "Stock Mínimo", "Stock Bajo", "Vencimiento", "Activo"
        ]
        for col, cab in enumerate(cabeceras, 1):
            ws1.cell(row=1, column=col, value=cab)
        estilo_cabecera(ws1, 1, len(cabeceras))

        productos = Producto.objects.select_related(
            'categoria', 'marca__proveedor'
        ).all().order_by('nombre')

        for i, prod in enumerate(productos, 2):
            ws1.row_dimensions[i].height = 18
            datos = [
                prod.codigo,
                prod.nombre,
                prod.categoria.nombre,
                prod.marca.nombre,
                prod.marca.proveedor.nombre,
                float(prod.precio_costo),
                float(prod.precio_venta),
                prod.stock_actual,
                prod.stock_minimo,
                "SÍ" if prod.stock_bajo else "NO",
                str(prod.fecha_vencimiento) if prod.fecha_vencimiento else "—",
                "SÍ" if prod.activo else "NO",
            ]
            for col, val in enumerate(datos, 1):
                ws1.cell(row=i, column=col, value=val)
            estilo_fila(ws1, i, len(cabeceras), par=i % 2 == 0)

            # Colorear rojo si stock bajo
            if prod.stock_bajo:
                for col in range(1, len(cabeceras) + 1):
                    ws1.cell(row=i, column=col).fill = PatternFill(
                        fill_type="solid", fgColor="FFEBEE"
                    )

        autofit(ws1)

        # ── Hoja 2: Resumen por categoría ──
        ws2 = wb.create_sheet("Resumen por Categoría")
        ws2.row_dimensions[1].height = 30
        cab2 = ["Categoría", "Total Productos", "Stock Total", "Valor en Inventario"]
        for col, cab in enumerate(cab2, 1):
            ws2.cell(row=1, column=col, value=cab)
        estilo_cabecera(ws2, 1, len(cab2), color="2E6DA4")

        from django.db.models import Sum, Count
        resumen = Producto.objects.values(
            'categoria__nombre'
        ).annotate(
            total=Count('id'),
            stock_total=Sum('stock_actual')
        ).order_by('categoria__nombre')

        for i, row in enumerate(resumen, 2):
            productos_cat = Producto.objects.filter(
                categoria__nombre=row['categoria__nombre']
            )
            valor = sum(
                float(p.precio_costo) * p.stock_actual for p in productos_cat
            )
            datos = [
                row['categoria__nombre'],
                row['total'],
                row['stock_total'] or 0,
                round(valor, 2),
            ]
            for col, val in enumerate(datos, 1):
                ws2.cell(row=i, column=col, value=val)
            estilo_fila(ws2, i, len(cab2), par=i % 2 == 0)

        autofit(ws2)

        # ── Respuesta HTTP ──
        fecha = timezone.now().strftime("%Y%m%d_%H%M")
        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = f'attachment; filename="inventario_{fecha}.xlsx"'
        wb.save(response)
        return response


# ── Reporte 2: Stock Bajo ─────────────────────────────────────────────────────
class ReporteStockBajoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from django.db.models import F
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Stock Bajo"

        ws.row_dimensions[1].height = 30
        cabeceras = [
            "Código", "Nombre", "Categoría", "Marca",
            "Stock Actual", "Stock Mínimo", "Diferencia", "Precio Venta"
        ]
        for col, cab in enumerate(cabeceras, 1):
            ws.cell(row=1, column=col, value=cab)
        estilo_cabecera(ws, 1, len(cabeceras), color="B71C1C")

        productos = Producto.objects.filter(
            stock_actual__lte=F('stock_minimo'),
            activo=True
        ).select_related('categoria', 'marca').order_by('stock_actual')

        for i, prod in enumerate(productos, 2):
            ws.row_dimensions[i].height = 18
            diferencia = prod.stock_actual - prod.stock_minimo
            datos = [
                prod.codigo,
                prod.nombre,
                prod.categoria.nombre,
                prod.marca.nombre,
                prod.stock_actual,
                prod.stock_minimo,
                diferencia,
                float(prod.precio_venta),
            ]
            for col, val in enumerate(datos, 1):
                ws.cell(row=i, column=col, value=val)
            estilo_fila(ws, i, len(cabeceras), par=i % 2 == 0)

            # Colorear diferencia en rojo
            ws.cell(row=i, column=7).font = Font(color="B71C1C", bold=True)

        autofit(ws)

        fecha = timezone.now().strftime("%Y%m%d_%H%M")
        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = f'attachment; filename="stock_bajo_{fecha}.xlsx"'
        wb.save(response)
        return response


# ── Reporte 3: Facturas ───────────────────────────────────────────────────────
class ReporteFacturasView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Facturas"

        # Filtros opcionales por fecha
        fecha_desde = request.query_params.get('desde')
        fecha_hasta = request.query_params.get('hasta')

        facturas = Factura.objects.select_related(
            'local_despacho'
        ).prefetch_related('detalles__producto').all()

        if fecha_desde:
            facturas = facturas.filter(fecha_emision__gte=fecha_desde)
        if fecha_hasta:
            facturas = facturas.filter(fecha_emision__lte=fecha_hasta)

        ws.row_dimensions[1].height = 30
        cabeceras = [
            "Número", "Fecha", "Local", "Cliente", "RIF Cliente",
            "Estado", "Total", "Cantidad de Items"
        ]
        for col, cab in enumerate(cabeceras, 1):
            ws.cell(row=1, column=col, value=cab)
        estilo_cabecera(ws, 1, len(cabeceras), color="4A148C")

        total_general = 0
        for i, fac in enumerate(facturas.order_by('-fecha_emision'), 2):
            ws.row_dimensions[i].height = 18
            items = fac.detalles.count()
            total_general += float(fac.total)
            datos = [
                fac.numero,
                str(fac.fecha_emision),
                fac.local_despacho.nombre,
                fac.cliente_nombre,
                fac.cliente_rif or "—",
                fac.estado,
                float(fac.total),
                items,
            ]
            for col, val in enumerate(datos, 1):
                ws.cell(row=i, column=col, value=val)
            estilo_fila(ws, i, len(cabeceras), par=i % 2 == 0)

            # Color por estado
            color_estado = {
                "BORRADOR":  "FFF8E1",
                "EMITIDA":   "E8F5E9",
                "CANCELADA": "FFEBEE",
            }.get(fac.estado, "FFFFFF")
            ws.cell(row=i, column=6).fill = PatternFill(
                fill_type="solid", fgColor=color_estado
            )

        # Fila de total
        fila_total = facturas.count() + 2
        ws.cell(row=fila_total, column=6, value="TOTAL GENERAL")
        ws.cell(row=fila_total, column=7, value=round(total_general, 2))
        ws.cell(row=fila_total, column=6).font = Font(bold=True)
        ws.cell(row=fila_total, column=7).font = Font(bold=True)

        autofit(ws)

        fecha = timezone.now().strftime("%Y%m%d_%H%M")
        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = f'attachment; filename="facturas_{fecha}.xlsx"'
        wb.save(response)
        return response


# ── Reporte 4: Vencimientos ───────────────────────────────────────────────────
class ReporteVencimientosView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from datetime import timedelta
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Próximos a Vencer"

        hoy   = timezone.now().date()
        limite = hoy + timedelta(days=30)

        ws.row_dimensions[1].height = 30
        cabeceras = [
            "Código", "Nombre", "Categoría", "Marca",
            "Fecha Vencimiento", "Días Restantes", "Stock Actual", "Precio Venta"
        ]
        for col, cab in enumerate(cabeceras, 1):
            ws.cell(row=1, column=col, value=cab)
        estilo_cabecera(ws, 1, len(cabeceras), color="E65100")

        productos = Producto.objects.filter(
            fecha_vencimiento__isnull=False,
            fecha_vencimiento__lte=limite,
            fecha_vencimiento__gte=hoy,
            activo=True
        ).select_related('categoria', 'marca').order_by('fecha_vencimiento')

        for i, prod in enumerate(productos, 2):
            ws.row_dimensions[i].height = 18
            dias = (prod.fecha_vencimiento - hoy).days
            datos = [
                prod.codigo,
                prod.nombre,
                prod.categoria.nombre,
                prod.marca.nombre,
                str(prod.fecha_vencimiento),
                dias,
                prod.stock_actual,
                float(prod.precio_venta),
            ]
            for col, val in enumerate(datos, 1):
                ws.cell(row=i, column=col, value=val)
            estilo_fila(ws, i, len(cabeceras), par=i % 2 == 0)

            # Colorear por urgencia
            color = "FFEBEE" if dias <= 7 else "FFF8E1" if dias <= 15 else "E8F5E9"
            ws.cell(row=i, column=6).fill = PatternFill(fill_type="solid", fgColor=color)
            ws.cell(row=i, column=6).font = Font(
                bold=True,
                color="B71C1C" if dias <= 7 else "E65100" if dias <= 15 else "1B5E20"
            )

        autofit(ws)

        fecha = timezone.now().strftime("%Y%m%d_%H%M")
        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = f'attachment; filename="vencimientos_{fecha}.xlsx"'
        wb.save(response)
        return response