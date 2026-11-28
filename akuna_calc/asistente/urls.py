from django.urls import path

from . import views

app_name = 'asistente'

urlpatterns = [
    path('api/mensaje/', views.api_mensaje, name='api_mensaje'),
]
