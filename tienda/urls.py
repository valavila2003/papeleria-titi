from django.contrib.auth import views as auth_views
from django.urls import path

from . import views 

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('cuentas/login/', auth_views.LoginView.as_view(), name='login'),
    path('cuentas/logout/', auth_views.LogoutView.as_view(), name='logout'),
]
