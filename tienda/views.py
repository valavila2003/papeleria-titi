from django.contrib.auth.decorators import login_required
from django.shortcuts import render


# Solo entran los usuarios que iniciaron sesión
@login_required
def inicio(request):
    rol = request.user.groups.first()
    return render(request, 'tienda/inicio.html', {'rol': rol})