from django.contrib import admin

from .models import EventoAgenda, NotaAgenda


@admin.register(EventoAgenda)
class EventoAgendaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'tipo', 'fecha_evento', 'hora_evento', 'hora_envio', 'estado', 'activo')
    list_filter = ('tipo', 'estado', 'activo')
    search_fields = ('titulo', 'descripcion')
    filter_horizontal = ('destinatarios',)


@admin.register(NotaAgenda)
class NotaAgendaAdmin(admin.ModelAdmin):
    list_display = ('autor', 'texto', 'hecha', 'creado_en')
    list_filter = ('hecha',)
    search_fields = ('texto', 'autor__username')
