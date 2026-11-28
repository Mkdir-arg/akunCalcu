from django.contrib import admin

from .models import MensajeAsistente


@admin.register(MensajeAsistente)
class MensajeAsistenteAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'numero', 'rol', 'texto')
    list_filter = ('rol',)
    search_fields = ('numero', 'texto')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
