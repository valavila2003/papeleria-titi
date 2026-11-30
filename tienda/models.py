from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


# Modelo para agrupar los productos
class Categoria(models.Model):
    # unique=True: no permite dos nombres exactamente iguales
    nombre = models.CharField(max_length=100, unique=True)
    # blank=True: la descripción es opcional en los formularios
    descripcion = models.TextField(blank=True)

    # Muestra el nombre del registro
    def __str__(self):
        return self.nombre


# Modelo para los servicios, que no manejan stock
class Servicio(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    # Precio en pesos enteros; la validación exige mínimo 1
    precio = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    def __str__(self):
        return self.nombre


# Modelo para los artículos que manejan stock
class Producto(models.Model):
    # PROTECT: no deja borrar una categoría que tenga productos
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='productos'
    )
    nombre = models.CharField(max_length=100, unique=True)
    precio_unidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    # El stock siempre se cuenta en unidades
    stock = models.PositiveIntegerField(default=0)

    # Alerta cuando quedan menos de 5 unidades
    @property
    def stock_bajo(self):
        return self.stock < 5

    def __str__(self):
        return self.nombre


# Tamaños de paquete en los que se vende un producto
class PresentacionPaquete(models.Model):
    # CASCADE: si se borra el producto, se borran sus presentaciones
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='presentaciones'
    )
    # Un paquete debe traer al menos 2 unidades
    unidades = models.PositiveIntegerField(
        validators=[MinValueValidator(2)]
    )
    precio = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    class Meta:
        # Un producto no puede repetir el mismo tamaño de paquete
        constraints = [
            models.UniqueConstraint(
                fields=['producto', 'unidades'],
                name='paquete_unico_por_producto'
            )
        ]

    def __str__(self):
        return f'{self.producto} - paquete de {self.unidades}'


# Datos generales de una venta
class Venta(models.Model):
    # Opciones: (valor que se guarda, texto que se muestra)
    MEDIOS_PAGO = [
        ('efectivo', 'Efectivo'),
        ('transferencia', 'Transferencia'),
    ]

    # La fecha y hora se guardan solas al crear la venta
    fecha = models.DateTimeField(auto_now_add=True)
    # Usuaria que registró la venta
    vendedora = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='ventas'
    )
    medio_pago = models.CharField(max_length=20, choices=MEDIOS_PAGO)
    total = models.PositiveIntegerField(default=0)
    # Una venta anulada no se borra, solo se marca
    anulada = models.BooleanField(default=False)
    fecha_anulacion = models.DateTimeField(null=True, blank=True)
    motivo_anulacion = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f'Venta #{self.pk}'


# Cada renglón de una venta
class DetalleVenta(models.Model):
    venta = models.ForeignKey(
        Venta,
        on_delete=models.PROTECT,
        related_name='detalles'
    )
    # Cada renglón tiene un producto O un servicio
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    servicio = models.ForeignKey(
        Servicio,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    # 1 = unidad o servicio; 2 o más = tamaño del paquete
    unidades_por_presentacion = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )
    # Precio del momento de la venta (por unidad, paquete u hoja)
    precio_aplicado = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    class Meta:
        # La base de datos exige un producto o un servicio, no ambos
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(producto__isnull=False, servicio__isnull=True)
                    | Q(producto__isnull=True, servicio__isnull=False)
                ),
                name='detalle_venta_producto_o_servicio'
            )
        ]

    @property
    def subtotal(self):
        return self.cantidad * self.precio_aplicado

    def __str__(self):
        return f'{self.producto or self.servicio} x {self.cantidad}'



# Pedido que hace un cliente desde el catálogo
class Pedido(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmado', 'Confirmado'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]

    fecha = models.DateTimeField(auto_now_add=True)
    # El cliente no necesita cuenta
    nombre_cliente = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)
    # Autorización para el tratamiento de datos personales
    autorizacion_datos = models.BooleanField(default=False)
    # Todo pedido nuevo empieza como pendiente
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente'
    )
    total = models.PositiveIntegerField(default=0)
    # Queda vacío hasta que el pedido se entrega y se cobra
    venta = models.OneToOneField(
        Venta,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='pedido'
    )

    def __str__(self):
        return f'Pedido #{self.pk} - {self.nombre_cliente}'


# Cada producto de un pedido
class DetallePedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles'
    )
    # Los pedidos solo llevan productos, no servicios
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT
    )
    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    # 1 = unidad; 2 o más = tamaño del paquete
    unidades_por_presentacion = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )
    # Precio del momento del pedido
    precio_aplicado = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    @property
    def subtotal(self):
        return self.cantidad * self.precio_aplicado

    def __str__(self):
        return f'{self.producto} x {self.cantidad}'