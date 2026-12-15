from django.urls import path

from . import views

app_name = 'agenda'

urlpatterns = [
    path('', views.calendario, name='calendario'),
    path('nuevo/', views.EventoCreateView.as_view(), name='crear'),
    path('<int:pk>/editar/', views.EventoUpdateView.as_view(), name='editar'),
    path('<int:pk>/eliminar/', views.EventoDeleteView.as_view(), name='eliminar'),
    path('ingresos/', views.ingresos_colocaciones, name='ingresos_colocaciones'),
    path('notas/nueva/', views.nota_crear, name='nota_crear'),
    path('notas/<int:pk>/editar/', views.nota_editar, name='nota_editar'),
    path('notas/<int:pk>/hecha/', views.nota_hecha, name='nota_hecha'),
    path('notas/<int:pk>/eliminar/', views.nota_eliminar, name='nota_eliminar'),
    path('cliente/<int:pk>/info/', views.cliente_info, name='cliente_info'),
    path('api/pendientes/', views.api_pendientes, name='api_pendientes'),
    path('api/marcar-enviado/', views.api_marcar_enviado, name='api_marcar_enviado'),
]
