from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse


def health_check(request):
    return HttpResponse("ok", content_type='text/plain')


urlpatterns = [
    path('health/', health_check),
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('productos/', include('productos.urls')),
    path('admin-usuarios/', include('usuarios.urls')),
    path('comercial/', include('comercial.urls')),
    path('facturacion/', include('facturacion.urls')),
    path('security/', include('security.urls')),  # Módulo de seguridad y backups
    path('plantillas/', include('plantillas.urls')),  # Plantillas de despiece
    path('pricing/', include('pricing.urls')),
    path('pedidos/', include('pedidos.urls')),
    path('presupuestos/', include('presupuestos.urls')),
    path('configuracion/', include('configuracion.urls')),
    path('gastos-diarios/', include('gastos_diarios.urls')),
    path('agenda/', include('agenda.urls')),
    path('solicitudes/', include('solicitudes.urls')),
    path('novedades/', include('novedades.urls')),
    path('optimizador/', include('optimizador.urls')),
    path('resumenes/', include('resumenes.urls')),
    path('asistente/', include('asistente.urls')),
    path('agente/', include('agente.urls')),
]

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0] if settings.STATICFILES_DIRS else settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)