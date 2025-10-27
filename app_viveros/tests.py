from django.test import TestCase

from django.test import TestCase
from datetime import date
from decimal import Decimal
from app_viveros.models import (
    Productor, Finca, Vivero, Labor,
    ProductoControlPlaga, ProductoControlFertilizante,
    ProductoControlHongo, AplicacionLabor
)

# --------------------------
# Productor (3 pruebas)
# --------------------------
class ProductorModelTest(TestCase):
    def test_creacion_basica(self):
        p = Productor.objects.create(
            documento="DOC123", nombre="Ana", apellido="Lopez",
            telefono="300", correo="a@b.com"
        )
        self.assertIsNotNone(p.id)
        self.assertEqual(p.nombre, "Ana")

    def test_documento_unico(self):
        Productor.objects.create(
            documento="DOCU", nombre="X", apellido="Y", telefono="1", correo="x@x.com"
        )
        with self.assertRaises(Exception):
            Productor.objects.create(
                documento="DOCU", nombre="Z", apellido="W", telefono="2", correo="z@z.com"
            )

    def test_relacion_finca_cascade(self):
        p = Productor.objects.create(
            documento="D01", nombre="Juan", apellido="Perez", telefono="3", correo="j@j.com"
        )
        Finca.objects.create(catastro_numero="C1", municipio="M", productor=p)
        pid = p.id
        p.delete()
        self.assertFalse(Finca.objects.filter(productor_id=pid).exists())

# --------------------------
# Finca (3 pruebas)
# --------------------------
class FincaModelTest(TestCase):
    def setUp(self):
        self.p = Productor.objects.create(
            documento="D02", nombre="Mar", apellido="Q", telefono="4", correo="m@m.com"
        )

    def test_creacion_y_fk(self):
        f = Finca.objects.create(catastro_numero="CAT-123", municipio="Cali", productor=self.p)
        self.assertEqual(f.productor, self.p)

    def test_catastro_unico(self):
        Finca.objects.create(catastro_numero="CATX", municipio="Z", productor=self.p)
        with self.assertRaises(Exception):
            Finca.objects.create(catastro_numero="CATX", municipio="Y", productor=self.p)

    def test_multiple_viveros(self):
        f = Finca.objects.create(catastro_numero="CAT-M", municipio="M", productor=self.p)
        Vivero.objects.create(codigo="V1", tipo_cultivo="Tomate", finca=f, productor=self.p)
        Vivero.objects.create(codigo="V2", tipo_cultivo="Yuca", finca=f, productor=self.p)
        self.assertEqual(f.viveros.count(), 2)

# --------------------------
# Vivero (3 pruebas)
# --------------------------
class ViveroModelTest(TestCase):
    def setUp(self):
        self.p = Productor.objects.create(
            documento="D05", nombre="Z", apellido="T", telefono="7", correo="z@z.com"
        )
        self.f = Finca.objects.create(catastro_numero="CAT-V", municipio="X", productor=self.p)

    def test_creacion_basica(self):
        v = Vivero.objects.create(codigo="COD1", tipo_cultivo="Cafe", finca=self.f, productor=self.p)
        self.assertIsNotNone(v.id)

    def test_codigo_unico_por_productor(self):
        Vivero.objects.create(codigo="X", tipo_cultivo="A", finca=self.f, productor=self.p)
        with self.assertRaises(Exception):
            Vivero.objects.create(codigo="X", tipo_cultivo="B", finca=self.f, productor=self.p)

    def test_relacion_finca_productor(self):
        v = Vivero.objects.create(codigo="Z1", tipo_cultivo="Flor", finca=self.f, productor=self.p)
        self.assertEqual(v.finca.productor_id, v.productor_id)

# --------------------------
# Labor (3 pruebas)
# --------------------------
class LaborModelTest(TestCase):
    def setUp(self):
        self.p = Productor.objects.create(
            documento="D08", nombre="L", apellido="M", telefono="10", correo="l@l.com"
        )
        self.f = Finca.objects.create(catastro_numero="CAT-L", municipio="M1", productor=self.p)
        self.v = Vivero.objects.create(codigo="LAB1", tipo_cultivo="Rosa", finca=self.f, productor=self.p)

    def test_creacion_basica(self):
        lab = Labor.objects.create(fecha=date(2025, 1, 1), descripcion="Poda", vivero=self.v)
        self.assertIsNotNone(lab.id)

    def test_borrado_cascada_con_vivero(self):
        lab = Labor.objects.create(fecha=date.today(), descripcion="Fertilización", vivero=self.v)
        self.v.delete()
        self.assertFalse(Labor.objects.filter(id=lab.id).exists())

    def test_relacion_aplicaciones(self):
        lab = Labor.objects.create(fecha=date.today(), descripcion="Control", vivero=self.v)
        prod = ProductoControlPlaga.objects.create(
            tipo="plaga", registro_ica="ICA1", nombre="Pest", frecuencia_dias=30,
            valor=Decimal("100.00"), periodo_carencia_dias=10
        )
        AplicacionLabor.objects.create(
            labor=lab, producto=prod, cantidad="1 L/ha", observaciones="OK"
        )
        self.assertEqual(lab.aplicaciones.count(), 1)
        self.assertEqual(lab.aplicaciones.first().producto.nombre, "Pest")

# --------------------------
# ProductoControl (3 pruebas)
# --------------------------
class ProductoControlModelTest(TestCase):
    def test_hongo_creacion(self):
        h = ProductoControlHongo.objects.create(
            tipo="hongo", registro_ica="ICA-H", nombre="Fun",
            frecuencia_dias=15, valor=Decimal("50.00"),
            periodo_carencia_dias=7, nombre_hongo="Phyt"
        )
        self.assertEqual(h.nombre_hongo, "Phyt")

    def test_plaga_carencia(self):
        p = ProductoControlPlaga.objects.create(
            tipo="plaga", registro_ica="ICA-P", nombre="Insect",
            frecuencia_dias=30, valor=Decimal("70.00"),
            periodo_carencia_dias=21
        )
        self.assertEqual(p.periodo_carencia_dias, 21)

    def test_fertilizante_fecha(self):
        d = date(2025, 6, 1)
        f = ProductoControlFertilizante.objects.create(
            tipo="fertilizante", registro_ica="ICA-F", nombre="Fert",
            frecuencia_dias=60, valor=Decimal("200.00"),
            fecha_ultima_aplicacion=d
        )
        self.assertEqual(f.fecha_ultima_aplicacion, d)

# --------------------------
# AplicacionLabor (3 pruebas)
# --------------------------
class AplicacionLaborModelTest(TestCase):
    def setUp(self):
        self.p = Productor.objects.create(
            documento="D11", nombre="U", apellido="V", telefono="13", correo="u@u.com"
        )
        self.f = Finca.objects.create(catastro_numero="CAT-APL", municipio="MM", productor=self.p)
        self.v = Vivero.objects.create(codigo="AP1", tipo_cultivo="C", finca=self.f, productor=self.p)
        self.lab = Labor.objects.create(fecha=date.today(), descripcion="Aplicar", vivero=self.v)
        self.prod = ProductoControlPlaga.objects.create(
            tipo="plaga", registro_ica="ICA-APL", nombre="PestX",
            frecuencia_dias=30, valor=Decimal("12.00"), periodo_carencia_dias=5
        )

    def test_creacion_y_campos(self):
        app = AplicacionLabor.objects.create(
            labor=self.lab, producto=self.prod, cantidad="0.5 L/ha", observaciones="Sin lluvia"
        )
        self.assertIsNotNone(app.id)
        self.assertEqual(app.producto.nombre, "PestX")

    def test_cascade_borrado_producto(self):
        app = AplicacionLabor.objects.create(
            labor=self.lab, producto=self.prod, cantidad="1 L", observaciones="OK"
        )
        self.prod.delete()
        self.assertFalse(AplicacionLabor.objects.filter(id=app.id).exists())

    def test_relacion_multiple(self):
        prod1 = ProductoControlHongo.objects.create(
            tipo="hongo", registro_ica="ICA-H1", nombre="H1",
            frecuencia_dias=7, valor=Decimal("10.00"),
            periodo_carencia_dias=2, nombre_hongo="H1"
        )
        prod2 = ProductoControlFertilizante.objects.create(
            tipo="fertilizante", registro_ica="ICA-F1", nombre="F1",
            frecuencia_dias=30, valor=Decimal("40.00"),
            fecha_ultima_aplicacion=date(2025, 7, 1)
        )
        a1 = AplicacionLabor.objects.create(labor=self.lab, producto=prod1, cantidad="0.1 L", observaciones="OK")
        a2 = AplicacionLabor.objects.create(labor=self.lab, producto=prod2, cantidad="1 Kg", observaciones="OK")
        self.assertEqual(self.lab.aplicaciones.count(), 2)
