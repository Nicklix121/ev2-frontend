from django.db import models

# Create your models here.

class Cliente(models.Model):
    rut = models.CharField(max_length=12, unique=True)
    nombre_razon = models.CharField(max_length=200)
    email_contacto = models.EmailField()
    telefono = models.CharField(max_length=20)
    direccion_facturacion = models.CharField(max_length=200)
    estado = models.CharField(max_length=10, choices=[('activo', 'Activo'), ('inactivo', 'Inactivo')], default='activo')
    created_at = models.DateTimeField(auto_now_add= True)
    updated_at = models.DateTimeField(auto_now= True)

    def __str__(self):
        return f"{self.nombre_razon} ({self.rut})"


class Medidor(models.Model):
    codigo_medidor = models.CharField(max_length=50, unique=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='medidores')
    direccion_suministro = models.CharField(max_length=200)
    estado = models.CharField(max_length=10, choices=[('activo', 'Activo'), ('inactivo', 'Inactivo')], default='activo')
    created_at = models.DateTimeField(auto_now_add= True)
    updated_at = models.DateTimeField(auto_now= True)

    def __str__(self):
        return f"{self.codigo_medidor} - {self.cliente.nombre_razon}"


class LecturaConsumo(models.Model):
    medidor = models.ForeignKey(Medidor, on_delete=models.CASCADE, related_name='lecturas')
    anio = models.IntegerField()
    mes = models.IntegerField()
    lectura_kwh = models.PositiveIntegerField()
    observacion = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add= True)

    class Meta:
        unique_together = ('medidor', 'anio', 'mes')

    def __str__(self):
        return f"Lectura {self.medidor.codigo_medidor} - {self.mes}/{self.anio}"


class Boleta(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='boletas')
    anio = models.IntegerField()
    mes = models.IntegerField()
    kwh_total = models.DecimalField(max_digits=10, decimal_places=2)
    tarifa_base = models.DecimalField(max_digits=10, decimal_places=2)
    cargos = models.DecimalField(max_digits=10, decimal_places=2)
    iva = models.DecimalField(max_digits=10, decimal_places=2)
    total_pagar = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=15, choices=[
        ('emitida', 'Emitida'),
        ('enviada','Enviada'),
        ('pagada', 'Pagada'),
        ('anulada', 'Anulada')
    ], default='emitida')
    created_at = models.DateTimeField(auto_now_add= True)


    class Meta:
        unique_together = ('cliente', 'anio', 'mes')

    def __str__(self):
        return f"Boleta {self.cliente.nombre_razon} - {self.mes}/{self.anio}"