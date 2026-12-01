from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

# Permisos que comparten los dos roles
PERMISOS_COMUNES = [
    'view_categoria', 'view_producto',
    'view_presentacionpaquete', 'view_servicio',
    'add_venta', 'view_venta',
    'add_detalleventa', 'view_detalleventa',
    'view_pedido', 'change_pedido', 'view_detallepedido',
]

# Permisos que solo tiene la Administradora
PERMISOS_ADMINISTRADORA = [
    'add_categoria', 'change_categoria',
    'add_producto', 'change_producto',
    'add_presentacionpaquete', 'change_presentacionpaquete',
    'delete_presentacionpaquete',
    'add_servicio', 'change_servicio',
]


class Command(BaseCommand):
    help = 'Crea los roles de la papelería y asigna sus permisos'

    def handle(self, *args, **options):
        roles = {
            'Administradora': PERMISOS_COMUNES + PERMISOS_ADMINISTRADORA,
            'Empleada': PERMISOS_COMUNES,
        }

        for nombre_rol, codigos in roles.items():
            # Si el grupo ya existe, no lo duplica
            grupo, _ = Group.objects.get_or_create(name=nombre_rol)
            permisos = [
                Permission.objects.get(
                    content_type__app_label='tienda',
                    codename=codigo
                )
                for codigo in codigos
            ]
            # Deja el grupo exactamente con estos permisos
            grupo.permissions.set(permisos)
            self.stdout.write(f'{nombre_rol}: {len(permisos)} permisos')