from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, SimpleTestCase, TestCase
from django.urls import reverse

from comercial import arca
from comercial.models import Compra, Cuenta, TipoCuenta

ENCABEZADO = (
    '"Fecha de Emisión";"Tipo de Comprobante";"Punto de Venta";"Número Desde";"Número Hasta";'
    '"Cód. Autorización";"Tipo Doc. Emisor";"Nro. Doc. Emisor";"Denominación Emisor";'
    '"Tipo Doc. Receptor";"Nro. Doc. Receptor";"Tipo Cambio";"Moneda";"Imp. Neto Gravado IVA 0%";'
    '"IVA 2,5%";"Imp. Neto Gravado IVA 2,5%";"IVA 5%";"Imp. Neto Gravado IVA 5%";"IVA 10,5%";'
    '"Imp. Neto Gravado IVA 10,5%";"IVA 21%";"Imp. Neto Gravado IVA 21%";"IVA 27%";'
    '"Imp. Neto Gravado IVA 27%";"Imp. Neto Gravado Total";"Imp. Neto No Gravado";'
    '"Imp. Op. Exentas";"Otros Tributos";"Total IVA";"Imp. Total"'
)


def fila(fecha='2026-11-02', tipo=1, pv=7, numero=4321, cuit='30111111114', nombre='PROVEEDOR UNO SA',
         moneda='$', neto='1000,00', iva='210,00', otros='0,00', total='1210,00'):
    return (
        f'{fecha};{tipo};{pv};{numero};{numero};71234567890123;80;{cuit};{nombre};80;20000000001;'
        f'1,00;{moneda};;;;;;;;{iva};{neto};;;{neto};0,00;0,00;{otros};{iva};{total}'
    )


def csv_bytes(*filas, bom=False, encabezado=ENCABEZADO):
    texto = '\r\n'.join([encabezado, *filas]) + '\r\n'
    return (b'\xef\xbb\xbf' if bom else b'') + texto.encode('utf-8')


class LeerCsvTest(SimpleTestCase):
    def test_lee_fila_valida(self):
        res = arca.leer_csv(csv_bytes(fila()))
        self.assertEqual(len(res), 1)
        c = res[0]
        self.assertEqual(c.fecha, date(2026, 11, 2))
        self.assertEqual(c.tipo_codigo, 1)
        self.assertEqual(c.tipo_nombre, 'Factura A')
        self.assertEqual(c.cuit_emisor, '30111111114')
        self.assertEqual(c.denominacion, 'PROVEEDOR UNO SA')
        self.assertEqual(c.total, Decimal('1210.00'))
        self.assertEqual(c.neto_gravado, Decimal('1000.00'))
        self.assertEqual(c.total_iva, Decimal('210.00'))
        self.assertTrue(c.importable)

    def test_numero_formateado_y_clave(self):
        c = arca.leer_csv(csv_bytes(fila(pv=7, numero=4321)))[0]
        self.assertEqual(c.numero_formateado, '00007-00004321')
        self.assertEqual(c.clave, '30111111114-1-7-4321')

    def test_con_bom(self):
        self.assertEqual(len(arca.leer_csv(csv_bytes(fila(), bom=True))), 1)

    def test_celdas_vacias_son_cero(self):
        linea = fila(otros='', iva='', neto='')
        c = arca.leer_csv(csv_bytes(linea))[0]
        self.assertEqual(c.otros_tributos, Decimal('0'))
        self.assertEqual(c.total_iva, Decimal('0'))

    def test_montos_con_coma(self):
        c = arca.leer_csv(csv_bytes(fila(total='123456,78', otros='12,50')))[0]
        self.assertEqual(c.total, Decimal('123456.78'))
        self.assertEqual(c.otros_tributos, Decimal('12.50'))

    def test_archivo_sin_columnas_es_error(self):
        with self.assertRaises(arca.ImportacionArcaError):
            arca.leer_csv(b'a;b;c\r\n1;2;3\r\n')

    def test_archivo_vacio_es_error(self):
        with self.assertRaises(arca.ImportacionArcaError):
            arca.leer_csv(b'')

    def test_tipos(self):
        casos = {1: 'Factura A', 6: 'Factura B', 11: 'Factura C', 51: 'Factura M',
                 2: 'Nota de débito A', 3: 'Nota de crédito A', 8: 'Nota de crédito B',
                 99: 'Comprobante (código 99)'}
        for codigo, nombre in casos.items():
            c = arca.leer_csv(csv_bytes(fila(tipo=codigo)))[0]
            self.assertEqual(c.tipo_nombre, nombre)

    def test_solo_facturas_son_importables(self):
        for codigo in (1, 6, 11, 51):
            self.assertTrue(arca.leer_csv(csv_bytes(fila(tipo=codigo)))[0].importable)
        for codigo in (2, 3, 7, 8, 99):
            c = arca.leer_csv(csv_bytes(fila(tipo=codigo)))[0]
            self.assertFalse(c.importable)
            self.assertTrue(c.motivo_no_importable)

    def test_nota_de_credito_motivo(self):
        c = arca.leer_csv(csv_bytes(fila(tipo=3)))[0]
        self.assertIn('Nota de crédito', c.motivo_no_importable)

    def test_moneda_extranjera_no_importable(self):
        c = arca.leer_csv(csv_bytes(fila(moneda='DOL')))[0]
        self.assertFalse(c.importable)
        self.assertIn('Moneda extranjera', c.motivo_no_importable)

    def test_moneda_pes_importable(self):
        self.assertTrue(arca.leer_csv(csv_bytes(fila(moneda='PES')))[0].importable)

    def test_limite_de_filas(self):
        filas = [fila(numero=n) for n in range(1, 1001)]
        self.assertEqual(len(arca.leer_csv(csv_bytes(*filas))), 1000)

    def test_mas_de_1000_filas_es_error(self):
        filas = [fila(numero=n) for n in range(1, 1002)]
        with self.assertRaisesMessage(arca.ImportacionArcaError, '1000'):
            arca.leer_csv(csv_bytes(*filas))

    def test_normalizar_cuit(self):
        self.assertEqual(arca.normalizar_cuit('30-11111111-4'), '30111111114')
        self.assertEqual(arca.normalizar_cuit(''), '')
        self.assertEqual(arca.normalizar_cuit(None), '')


class BaseVistas(TestCase):
    def setUp(self):
        from usuarios.models import PerfilAccesoUsuario

        self.user = User.objects.create_user(username='gastos', password='x')
        PerfilAccesoUsuario.objects.create(usuario=self.user, permisos=['comercial.gastos'])
        self.c = Client()
        self.c.login(username='gastos', password='x')
        self.tipo_prov = TipoCuenta.objects.create(tipo='proveedores', descripcion='Proveedores')
        self.url = reverse('comercial:importar_arca')

    def subir(self, *filas, client=None):
        archivo = SimpleUploadedFile('recibidos.csv', csv_bytes(*filas), content_type='text/csv')
        return (client or self.c).post(self.url, {'archivo': archivo}, follow=True)


class AccesoTest(BaseVistas):
    def test_sin_login_redirige(self):
        r = Client().get(self.url)
        self.assertEqual(r.status_code, 302)
        self.assertIn('login', r.url)

    def test_sin_permiso_gastos_no_entra(self):
        from usuarios.models import PerfilAccesoUsuario

        u = User.objects.create_user(username='otro', password='x')
        PerfilAccesoUsuario.objects.create(usuario=u, permisos=['comercial.clientes'])
        c = Client()
        c.login(username='otro', password='x')
        r = c.get(self.url)
        self.assertNotEqual(r.status_code, 200)
        r = c.post(reverse('comercial:importar_arca_proveedor', args=[0]))
        self.assertNotEqual(r.status_code, 200)

    def test_con_permiso_200(self):
        self.assertEqual(self.c.get(self.url).status_code, 200)


class ImportarVistaTest(BaseVistas):
    def test_subir_csv_muestra_lista(self):
        r = self.subir(fila(nombre='PROVEEDOR UNO SA'), fila(numero=2, tipo=3, nombre='NC SA'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'PROVEEDOR UNO SA')
        self.assertContains(r, '00007-00004321')
        self.assertContains(r, 'No se importa')
        self.assertContains(r, '/proveedor/"')

    def test_archivo_invalido_muestra_error(self):
        archivo = SimpleUploadedFile('x.csv', b'a;b\r\n1;2\r\n', content_type='text/csv')
        r = self.c.post(self.url, {'archivo': archivo}, follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('arca_comprobantes', self.c.session)
        self.assertContains(r, 'formato')

    def test_extension_invalida(self):
        archivo = SimpleUploadedFile('x.txt', csv_bytes(fila()), content_type='text/plain')
        r = self.c.post(self.url, {'archivo': archivo}, follow=True)
        self.assertNotIn('arca_comprobantes', self.c.session)

    def test_limpiar(self):
        self.subir(fila())
        self.assertIn('arca_comprobantes', self.c.session)
        self.c.post(self.url, {'accion': 'limpiar'})
        self.assertNotIn('arca_comprobantes', self.c.session)

    def test_detecta_proveedor_existente_con_guiones(self):
        # SQLite no aplica max_length; en MySQL prod hay CUITs con guiones guardados igual.
        Cuenta.objects.create(nombre='Mi Prov', tipo_cuenta=self.tipo_prov, cuit='30-11111111-4')
        r = self.subir(fila(cuit='30111111114'))
        self.assertContains(r, 'Mi Prov')
        self.assertContains(r, 'Importar')
        self.assertNotContains(r, '/proveedor/"')

    def test_detecta_proveedor_cuit_solo_digitos(self):
        Cuenta.objects.create(nombre='Mi Prov', tipo_cuenta=self.tipo_prov, cuit='30111111114')
        r = self.subir(fila(cuit='30111111114'))
        self.assertContains(r, 'Mi Prov')
        self.assertNotContains(r, '/proveedor/"')

    def test_ignora_cuenta_borrada(self):
        from django.utils import timezone

        Cuenta.objects.create(nombre='Borrada', tipo_cuenta=self.tipo_prov, cuit='30111111114',
                              deleted_at=timezone.now(), activo=False)
        r = self.subir(fila(cuit='30111111114'))
        self.assertContains(r, '/proveedor/"')

    def test_ya_importado(self):
        prov = Cuenta.objects.create(nombre='Mi Prov', tipo_cuenta=self.tipo_prov, cuit='30111111114')
        Compra.objects.create(numero_pedido='x', cuenta=prov, fecha_pago=date(2026, 11, 2),
                              valor_total=Decimal('10'), created_by=self.user,
                              clave_arca='30111111114-1-7-4321')
        r = self.subir(fila())
        self.assertContains(r, 'Ya importado')
        self.assertNotContains(r, '/proveedor/"')
        self.assertNotContains(r, '?arca=0')

    def test_compra_borrada_no_cuenta_como_importada(self):
        from django.utils import timezone

        prov = Cuenta.objects.create(nombre='Mi Prov', tipo_cuenta=self.tipo_prov, cuit='30111111114')
        Compra.objects.create(numero_pedido='x', cuenta=prov, fecha_pago=date(2026, 11, 2),
                              valor_total=Decimal('10'), created_by=self.user,
                              clave_arca='30111111114-1-7-4321', deleted_at=timezone.now())
        r = self.subir(fila())
        self.assertNotContains(r, 'Ya importado')

    def test_crear_proveedor_y_redirigir_al_alta(self):
        self.subir(fila(tipo=1, nombre='NUEVO SA', cuit='30222222223'))
        r = self.c.post(reverse('comercial:importar_arca_proveedor', args=[0]))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse('comercial:compra_create'), r.url)
        self.assertIn('arca=0', r.url)
        cuenta = Cuenta.objects.get(cuit='30222222223')
        self.assertEqual(cuenta.tipo_cuenta.tipo, 'proveedores')
        self.assertEqual(cuenta.nombre, 'NUEVO SA')
        self.assertEqual(cuenta.condicion_iva, 'RI')

    def test_condicion_iva_por_tipo(self):
        self.subir(fila(tipo=11, cuit='30222222223'), fila(tipo=6, numero=2, cuit='30333333334'))
        self.c.post(reverse('comercial:importar_arca_proveedor', args=[0]))
        self.c.post(reverse('comercial:importar_arca_proveedor', args=[1]))
        self.assertEqual(Cuenta.objects.get(cuit='30222222223').condicion_iva, 'MONO')
        self.assertEqual(Cuenta.objects.get(cuit='30333333334').condicion_iva, '')

    def test_crear_proveedor_reutiliza_existente(self):
        Cuenta.objects.create(nombre='Ya', tipo_cuenta=self.tipo_prov, cuit='30222222223')
        self.subir(fila(cuit='30222222223'))
        self.c.post(reverse('comercial:importar_arca_proveedor', args=[0]))
        self.assertEqual(Cuenta.objects.filter(cuit='30222222223').count(), 1)

    def test_proveedor_idx_inexistente_404(self):
        self.subir(fila())
        self.assertEqual(self.c.post(reverse('comercial:importar_arca_proveedor', args=[5])).status_code, 404)

    def test_proveedor_no_importable_404(self):
        self.subir(fila(tipo=3))
        self.assertEqual(self.c.post(reverse('comercial:importar_arca_proveedor', args=[0])).status_code, 404)

    def test_proveedor_solo_post(self):
        self.subir(fila())
        self.assertEqual(self.c.get(reverse('comercial:importar_arca_proveedor', args=[0])).status_code, 405)

    def test_crea_tipo_cuenta_proveedores_si_falta(self):
        TipoCuenta.objects.all().delete()
        self.subir(fila(cuit='30222222223'))
        self.c.post(reverse('comercial:importar_arca_proveedor', args=[0]))
        self.assertEqual(Cuenta.objects.get(cuit='30222222223').tipo_cuenta.tipo, 'proveedores')


class AltaDesdeArcaTest(BaseVistas):
    def setUp(self):
        super().setUp()
        self.prov = Cuenta.objects.create(nombre='Mi Prov', tipo_cuenta=self.tipo_prov, cuit='30111111114')
        self.subir(fila(neto='1000,00', iva='210,00', otros='5,50', total='1215,50'))
        self.alta = reverse('comercial:compra_create')

    def datos_post(self, **extra):
        d = {
            'numero_pedido': '00007-00004321',
            'fecha_pago': '2026-11-02',
            'tipo_cuenta_filter': self.tipo_prov.id,
            'cuenta': self.prov.id,
            'valor_total': '1215.50',
            'con_factura': 'on',
            'numero_factura': '00007-00004321',
            'descripcion': 'x',
        }
        if 'arca' in extra:
            d['arca_clave'] = '30111111114-1-7-4321'
        d.update(extra)
        return d

    def test_post_con_lista_reemplazada_no_guarda(self):
        """El alta se abrió con otro archivo: el índice ya apunta a otro comprobante."""
        r = self.c.post(self.alta, self.datos_post(arca='0', arca_clave='20999999991-6-1-1'))
        self.assertRedirects(r, self.url, fetch_redirect_response=False)
        self.assertFalse(Compra.objects.exists())

    def test_alta_lleva_la_clave_oculta(self):
        r = self.c.get(self.alta + '?arca=0')
        self.assertContains(r, 'name="arca_clave" value="30111111114-1-7-4321"')

    def test_precarga(self):
        r = self.c.get(self.alta + '?arca=0')
        self.assertEqual(r.status_code, 200)
        form = r.context['form']
        self.assertEqual(form.initial['cuenta'], self.prov.id)
        self.assertEqual(form.initial['fecha_pago'], date(2026, 11, 2))
        self.assertEqual(form.initial['valor_total'], Decimal('1215.50'))
        self.assertEqual(form.initial['numero_factura'], '00007-00004321')
        self.assertTrue(form.initial['con_factura'])
        self.assertIn('Factura A', form.initial['descripcion'])
        self.assertIn('1.000,00', form.initial['descripcion'])
        self.assertIn('comprobante_arca', r.context)
        self.assertContains(r, 'name="arca"')

    def test_arca_invalido_se_ignora(self):
        r = self.c.get(self.alta + '?arca=99')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('cuenta', r.context['form'].initial)
        self.assertNotContains(r, 'name="arca"')

    def test_post_guarda_clave_y_vuelve_a_la_lista(self):
        r = self.c.post(self.alta, self.datos_post(arca='0'))
        self.assertRedirects(r, self.url, fetch_redirect_response=False)
        compra = Compra.objects.get()
        self.assertEqual(compra.clave_arca, '30111111114-1-7-4321')
        self.assertEqual(compra.created_by, self.user)

    def test_segundo_intento_no_duplica(self):
        self.c.post(self.alta, self.datos_post(arca='0'))
        r = self.c.post(self.alta, self.datos_post(arca='0'))
        self.assertEqual(Compra.objects.count(), 1)
        self.assertEqual(r.status_code, 302)

    def test_get_ya_importado_no_precarga(self):
        self.c.post(self.alta, self.datos_post(arca='0'))
        r = self.c.get(self.alta + '?arca=0')
        self.assertNotIn('cuenta', r.context['form'].initial)

    def test_clave_arca_por_post_sin_arca_se_ignora(self):
        r = self.c.post(self.alta, self.datos_post(clave_arca='hack'))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Compra.objects.get().clave_arca, '')

    def test_alta_normal_sin_arca_igual(self):
        r = self.c.get(self.alta)
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'name="arca"')
        r = self.c.post(self.alta, self.datos_post())
        self.assertEqual(r.status_code, 302)
        self.assertIn('/compras/', r.url)
        self.assertNotIn('importar-arca', r.url)

    def test_listado_tiene_boton_importar(self):
        r = self.c.get(reverse('comercial:compras_list'))
        self.assertContains(r, 'Importar de ARCA')
