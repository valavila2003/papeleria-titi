from django.contrib import admin

from .models import Categoria, Producto, PresentacionPaquete, Servicio

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'descripcion')
    search_fields = ('nombre',)

#Permite agregar los paquetes dentro del mismo producto
class PresentacionPaqueteInline(admin.TabularInline):
    model = PresentacionPaquete
    extra = 1

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio_unidad', 'stock', 'estado_stock')
    list_filter = ('categoria',)
    search_fields = ('nombre',)
    inlines = [PresentacionPaqueteInline]

    @admin.display(description='Estado del stock')
    def estado_stock(self, obj):
        return 'Bajo' if obj.stock_bajo else 'Normal'   

@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'precio')
    search_fields = ('nombre',)