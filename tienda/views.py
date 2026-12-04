from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render
from django.utils import timezone

from .models import Pedido, Producto, Venta


# Solo entran las usuarias que iniciaron sesión
@login_required
def inicio(request):
    rol = request.user.groups.first()

    # Ventas de hoy (hora de Colombia), sin contar las anuladas
    hoy = timezone.localdate()
    ventas_hoy = Venta.objects.filter(fecha__date=hoy, anulada=False)
    total_hoy = ventas_hoy.aggregate(total=Sum('total'))['total'] or 0

    # Productos con menos de 5 unidades
    alertas = Producto.objects.filter(stock__lt=5).order_by('stock', 'nombre')

    contexto = {
        'rol': rol,
        'total_hoy': total_hoy,
        'num_ventas': ventas_hoy.count(),
        'alertas': alertas,
        'num_bajo': alertas.filter(stock__gt=0).count(),
        'num_agotados': alertas.filter(stock=0).count(),
        'num_pedidos': Pedido.objects.filter(estado='pendiente').count(),
    }
    return render(request, 'tienda/inicio.html', contexto)