from config.admin_access import configure_admin_site
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from accounts.views import dashboard
from operations.views import (
    driver_create,
    driver_delete,
    driver_detail,
    driver_list,
    driver_update,
    vehicle_create,
    vehicle_delete,
    vehicle_detail,
    vehicle_list,
    vehicle_update,
    stock_dashboard, stock_product_list, stock_product_create, stock_product_update,
    stock_product_detail, stock_movement_create, stock_movement_list,
)

configure_admin_site()

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('motoristas/', driver_list, name='driver_list'),
    path('motoristas/cadastrar/', driver_create, name='driver_create'),
    path('motoristas/<int:pk>/', driver_detail, name='driver_detail'),
    path('motoristas/<int:pk>/editar/', driver_update, name='driver_update'),
    path('motoristas/<int:pk>/excluir/', driver_delete, name='driver_delete'),
    path('veiculos/', vehicle_list, name='vehicle_list'),
    path('veiculos/cadastrar/', vehicle_create, name='vehicle_create'),
    path('veiculos/<int:pk>/', vehicle_detail, name='vehicle_detail'),
    path('veiculos/<int:pk>/editar/', vehicle_update, name='vehicle_update'),
    path('veiculos/<int:pk>/excluir/', vehicle_delete, name='vehicle_delete'),
    path('estoque/', stock_dashboard, name='stock_dashboard'),
    path('estoque/produtos/', stock_product_list, name='stock_product_list'),
    path('estoque/produtos/cadastrar/', stock_product_create, name='stock_product_create'),
    path('estoque/produtos/<int:pk>/', stock_product_detail, name='stock_product_detail'),
    path('estoque/produtos/<int:pk>/editar/', stock_product_update, name='stock_product_update'),
    path('estoque/movimentacoes/', stock_movement_list, name='stock_movement_list'),
    path('estoque/movimentacoes/registrar/', stock_movement_create, name='stock_movement_create'),
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html')),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
