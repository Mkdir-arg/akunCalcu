from django import forms
from django.contrib.auth import get_user_model
from django.db.models import Q

from comercial.models import Cliente, Cuenta, Venta
from core.templatetags.custom_filters import formato_numero
from usuarios.access_control import user_has_access
from gastos_diarios.models import NumeroAutorizado

from .models import EventoAgenda, NotaAgenda


User = get_user_model()

_INPUT = 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'


def _etiqueta_venta(venta):
    return f"{venta.numero_pedido} · {venta.cliente} · saldo ${formato_numero(venta.saldo)}"


class EventoAgendaForm(forms.ModelForm):
    class Meta:
        model = EventoAgenda
        fields = [
            'titulo', 'numero_pedido', 'descripcion', 'tipo', 'fecha_evento', 'hora_evento',
            'hora_envio', 'anticipacion_dias', 'destinatarios', 'activo',
            'tecnico', 'colocador', 'venta', 'cliente', 'direccion', 'lat', 'lng',
        ]
        widgets = {
            'titulo': forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'Ej: Colocación de ventana en obra Pérez'}),
            'numero_pedido': forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'Ej: 1234'}),
            'descripcion': forms.Textarea(attrs={'class': _INPUT, 'rows': 3, 'placeholder': 'Detalle del evento (opcional)'}),
            'tipo': forms.Select(attrs={'class': _INPUT, 'id': 'id_tipo'}),
            'fecha_evento': forms.DateInput(attrs={'class': _INPUT, 'type': 'date'}, format='%Y-%m-%d'),
            'hora_evento': forms.TimeInput(attrs={'class': _INPUT, 'type': 'time'}, format='%H:%M'),
            'hora_envio': forms.TimeInput(attrs={'class': _INPUT, 'type': 'time'}, format='%H:%M'),
            'anticipacion_dias': forms.NumberInput(attrs={'class': _INPUT, 'min': 0}),
            'destinatarios': forms.SelectMultiple(attrs={'class': _INPUT}),
            'activo': forms.CheckboxInput(attrs={'class': 'h-5 w-5 text-blue-600 rounded border-gray-300 focus:ring-blue-500'}),
            'tecnico': forms.Select(attrs={'class': _INPUT, 'id': 'id_tecnico'}),
            'colocador': forms.Select(attrs={'class': _INPUT, 'id': 'id_colocador'}),
            'venta': forms.Select(attrs={'class': _INPUT, 'id': 'id_venta'}),
            'cliente': forms.Select(attrs={'class': _INPUT, 'id': 'id_cliente'}),
            'direccion': forms.TextInput(attrs={'class': _INPUT, 'id': 'id_direccion', 'placeholder': 'Calle 123, Localidad'}),
            'lat': forms.HiddenInput(attrs={'id': 'id_lat'}),
            'lng': forms.HiddenInput(attrs={'id': 'id_lng'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None and user_has_access(user, 'comercial.ventas'):
            self._preparar_venta()
        else:
            del self.fields['venta']
        self.fields['destinatarios'].queryset = NumeroAutorizado.objects.filter(activo=True)
        self.fields['destinatarios'].help_text = 'Números autorizados a los que se enviará el recordatorio.'
        self.fields['cliente'].queryset = Cliente.objects.filter(deleted_at__isnull=True)
        self.fields['cliente'].required = False
        self.fields['direccion'].required = False
        self.fields['colocador'].queryset = Cuenta.objects.filter(
            tipo_cuenta__tipo='colocadores', activo=True, deleted_at__isnull=True,
        ).select_related('tipo_cuenta')
        self.fields['colocador'].required = False
        self.fields['tecnico'].queryset = User.objects.filter(is_active=True).order_by('first_name', 'username')
        self.fields['tecnico'].required = False
        self.fields['hora_envio'].input_formats = ['%H:%M', '%H:%M:%S']
        self.fields['hora_evento'].input_formats = ['%H:%M', '%H:%M:%S']
        self.fields['fecha_evento'].input_formats = ['%Y-%m-%d']

    def _preparar_venta(self):
        campo = self.fields['venta']
        filtro = Q(deleted_at__isnull=True, saldo__gt=0)
        if self.instance.venta_id:
            filtro |= Q(pk=self.instance.venta_id)
        campo.queryset = Venta.objects.filter(filtro).select_related('cliente').order_by('-created_at')
        campo.label_from_instance = _etiqueta_venta
        campo.required = False
        campo.help_text = 'Solo para colocaciones: su saldo suma en el reporte de ingresos previstos.'

    def clean_destinatarios(self):
        destinatarios = self.cleaned_data.get('destinatarios')
        if not destinatarios:
            raise forms.ValidationError("Elegí al menos un destinatario.")
        return destinatarios


class NotaAgendaForm(forms.ModelForm):
    LARGO_MAXIMO = 1000

    texto = forms.CharField(
        max_length=LARGO_MAXIMO,
        error_messages={
            'required': "Escribí algo en la nota.",
            'max_length': f"La nota puede tener hasta {LARGO_MAXIMO} caracteres.",
        },
        widget=forms.Textarea(attrs={
            'class': 'input', 'rows': 2,
            'placeholder': 'Ej: pedir precio de herrajes a Luzo',
        }),
    )

    class Meta:
        model = NotaAgenda
        fields = ['texto']
