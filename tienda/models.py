from django.core.validators import MinValueValidator
from django.db import models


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
    # Cada producto pertenece a una categoría.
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