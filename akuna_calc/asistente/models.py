from django.db import models


class MensajeAsistente(models.Model):
    ROL_PREGUNTA = 'pregunta'
    ROL_RESPUESTA = 'respuesta'
    ROL_CHOICES = [
        (ROL_PREGUNTA, 'Pregunta'),
        (ROL_RESPUESTA, 'Respuesta'),
    ]

    numero = models.CharField(max_length=30, db_index=True, verbose_name='Número')
    rol = models.CharField(max_length=10, choices=ROL_CHOICES, verbose_name='Rol')
    texto = models.TextField(verbose_name='Texto')
    detalle = models.JSONField(default=dict, blank=True, verbose_name='Detalle')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')

    class Meta:
        verbose_name = 'Mensaje del asistente'
        verbose_name_plural = 'Mensajes del asistente'
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'{self.numero} - {self.get_rol_display()}: {self.texto[:40]}'
