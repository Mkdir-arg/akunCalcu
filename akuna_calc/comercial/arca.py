"""Lectura del CSV «Mis Comprobantes → Recibidos» de ARCA."""
import csv
import io
import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

MAX_FILAS = 1000

COLUMNAS_REQUERIDAS = [
    'Fecha de Emisión', 'Tipo de Comprobante', 'Punto de Venta', 'Número Desde',
    'Nro. Doc. Emisor', 'Denominación Emisor', 'Moneda', 'Imp. Neto Gravado Total',
    'Otros Tributos', 'Total IVA', 'Imp. Total',
]

TIPOS = {
    1: 'Factura A', 6: 'Factura B', 11: 'Factura C', 51: 'Factura M',
    2: 'Nota de débito A', 7: 'Nota de débito B', 12: 'Nota de débito C', 52: 'Nota de débito M',
    3: 'Nota de crédito A', 8: 'Nota de crédito B', 13: 'Nota de crédito C', 53: 'Nota de crédito M',
}
FACTURAS = {1, 6, 11, 51}
NOTAS_CREDITO = {3, 8, 13, 53}
NOTAS_DEBITO = {2, 7, 12, 52}
MONEDAS_PESOS = {'$', 'PES'}


class ImportacionArcaError(Exception):
    pass


def normalizar_cuit(valor):
    return re.sub(r'\D', '', valor or '')


@dataclass
class ComprobanteArca:
    fecha: date
    tipo_codigo: int
    tipo_nombre: str
    punto_venta: int
    numero: int
    cuit_emisor: str
    denominacion: str
    moneda: str
    neto_gravado: Decimal
    total_iva: Decimal
    otros_tributos: Decimal
    total: Decimal
    importable: bool = True
    motivo_no_importable: str = ''

    @property
    def numero_formateado(self):
        return f'{self.punto_venta:05d}-{self.numero:08d}'

    @property
    def clave(self):
        return f'{self.cuit_emisor}-{self.tipo_codigo}-{self.punto_venta}-{self.numero}'


def _monto(texto):
    texto = (texto or '').strip()
    if not texto:
        return Decimal('0')
    try:
        return Decimal(texto.replace('.', '').replace(',', '.') if ',' in texto else texto)
    except InvalidOperation:
        raise ImportacionArcaError(f'Monto inválido en el archivo: «{texto}».')


def _entero(texto, columna):
    try:
        return int((texto or '').strip())
    except ValueError:
        raise ImportacionArcaError(f'Valor inválido en la columna «{columna}»: «{texto}».')


def _motivo_no_importable(tipo, moneda):
    if tipo in NOTAS_CREDITO:
        return 'Nota de crédito: Gastos no admite montos negativos'
    if tipo in NOTAS_DEBITO:
        return 'Nota de débito: no se importa'
    if tipo not in FACTURAS:
        return 'Tipo de comprobante no soportado'
    if moneda.strip().upper() not in MONEDAS_PESOS:
        return 'Moneda extranjera: no se importa'
    return ''


def leer_csv(contenido: bytes):
    try:
        texto = contenido.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise ImportacionArcaError('El archivo no está en formato UTF-8. Descargá de nuevo el CSV desde ARCA.')

    lector = csv.DictReader(io.StringIO(texto), delimiter=';')
    columnas = [c.strip() for c in (lector.fieldnames or [])]
    faltan = [c for c in COLUMNAS_REQUERIDAS if c not in columnas]
    if faltan:
        raise ImportacionArcaError(
            'El archivo no tiene el formato de «Mis Comprobantes → Recibidos» de ARCA '
            f'(faltan columnas: {", ".join(faltan)}).'
        )
    lector.fieldnames = columnas

    resultado = []
    for fila in lector:
        if len(resultado) >= MAX_FILAS:
            raise ImportacionArcaError(
                f'El archivo tiene más de {MAX_FILAS} comprobantes. '
                'Descargá desde ARCA un rango de fechas más corto.'
            )
        if not any((v or '').strip() for v in fila.values() if not isinstance(v, list)):
            continue
        try:
            fecha = datetime.strptime(fila['Fecha de Emisión'].strip(), '%Y-%m-%d').date()
        except (ValueError, AttributeError):
            raise ImportacionArcaError(f'Fecha inválida en el archivo: «{fila.get("Fecha de Emisión")}».')
        tipo = _entero(fila['Tipo de Comprobante'], 'Tipo de Comprobante')
        moneda = (fila['Moneda'] or '').strip()
        motivo = _motivo_no_importable(tipo, moneda)
        resultado.append(ComprobanteArca(
            fecha=fecha,
            tipo_codigo=tipo,
            tipo_nombre=TIPOS.get(tipo, f'Comprobante (código {tipo})'),
            punto_venta=_entero(fila['Punto de Venta'], 'Punto de Venta'),
            numero=_entero(fila['Número Desde'], 'Número Desde'),
            cuit_emisor=normalizar_cuit(fila['Nro. Doc. Emisor']),
            denominacion=(fila['Denominación Emisor'] or '').strip(),
            moneda=moneda,
            neto_gravado=_monto(fila['Imp. Neto Gravado Total']),
            total_iva=_monto(fila['Total IVA']),
            otros_tributos=_monto(fila['Otros Tributos']),
            total=_monto(fila['Imp. Total']),
            importable=not motivo,
            motivo_no_importable=motivo,
        ))
    return resultado
