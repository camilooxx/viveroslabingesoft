from django.db import models

# -------------------------
#  PRODUCTOR
# -------------------------
class Productor(models.Model):
    documento = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    telefono = models.CharField(max_length=50)
    correo = models.EmailField(max_length=150)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

# -------------------------
#  FINCA
# -------------------------
class Finca(models.Model):
    catastro_numero = models.CharField(max_length=100, unique=True)
    municipio = models.CharField(max_length=100)
    productor = models.ForeignKey(
        Productor,
        on_delete=models.CASCADE,
        related_name="fincas"
    )

    def __str__(self):
        return f"Finca {self.catastro_numero} - {self.municipio}"

# -------------------------
#  VIVERO
# -------------------------
class Vivero(models.Model):
    codigo = models.CharField(max_length=100)
    tipo_cultivo = models.CharField(max_length=100)
    finca = models.ForeignKey(
        Finca,
        on_delete=models.CASCADE,
        related_name="viveros"
    )
    productor = models.ForeignKey(
        Productor,
        on_delete=models.CASCADE,
        related_name="viveros"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["productor", "codigo"],
                name="uq_productor_codigo_vivero"
            )
        ]

    def __str__(self):
        return f"Vivero {self.codigo} ({self.tipo_cultivo})"

# -------------------------
#  LABOR
# -------------------------
class Labor(models.Model):
    fecha = models.DateField()
    descripcion = models.TextField()
    vivero = models.ForeignKey(
        Vivero,
        on_delete=models.CASCADE,
        related_name="labores"
    )

    def __str__(self):
        return f"Labor {self.descripcion} ({self.fecha})"

# -------------------------
#  PRODUCTO CONTROL (clase base)
# -------------------------
class ProductoControl(models.Model):
    TIPOS = [
        ("plaga", "Plaga"),
        ("fertilizante", "Fertilizante"),
        ("hongo", "Hongo"),
    ]

    tipo = models.CharField(max_length=50, choices=TIPOS)
    registro_ica = models.CharField(max_length=100)
    nombre = models.CharField(max_length=200)
    frecuencia_dias = models.PositiveIntegerField()
    valor = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(frecuencia_dias__gt=0),
                name="ck_frecuencia_positiva"
            )
        ]

    def __str__(self):
        return f"{self.nombre} ({self.tipo})"

# -------------------------
#  PRODUCTO CONTROL PLAGA
# -------------------------
class ProductoControlPlaga(ProductoControl):
    periodo_carencia_dias = models.PositiveIntegerField()

    def __str__(self):
        return f"Plaga {self.nombre} - Carencia {self.periodo_carencia_dias} días"

# -------------------------
#  PRODUCTO CONTROL FERTILIZANTE
# -------------------------
class ProductoControlFertilizante(ProductoControl):
    fecha_ultima_aplicacion = models.DateField()

    def __str__(self):
        return f"Fertilizante {self.nombre} - Última {self.fecha_ultima_aplicacion}"

# -------------------------
#  PRODUCTO CONTROL HONGO
# -------------------------
class ProductoControlHongo(ProductoControl):
    periodo_carencia_dias = models.PositiveIntegerField()
    nombre_hongo = models.CharField(max_length=200)

    def __str__(self):
        return f"Hongo {self.nombre_hongo} ({self.nombre})"

# -------------------------
#  APLICACIÓN DE LABOR
# -------------------------
class AplicacionLabor(models.Model):
    labor = models.ForeignKey(
        Labor,
        on_delete=models.CASCADE,
        related_name="aplicaciones"
    )
    producto = models.ForeignKey(
        ProductoControl,
        on_delete=models.CASCADE,
        related_name="aplicaciones"
    )
    cantidad = models.CharField(max_length=100)
    observaciones = models.TextField()

    def __str__(self):
        return f"Aplicación {self.id}: {self.cantidad} de {self.producto.nombre}"
