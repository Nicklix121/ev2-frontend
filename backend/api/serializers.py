from rest_framework import serializers
from .models import Cliente, Medidor, LecturaConsumo, Boleta

class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'
        read_only_fields = ('created_at','updated_at')

    def validate_rut(self, value):
        if "-" not in value:
            raise serializers.ValidationError("Formato RUT inválido (ej: 12345678-9).")
        return value


class MedidorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medidor
        fields = '__all__'
        read_only_fields = ('created_at','updated_at')


class LecturaConsumoSerializer(serializers.ModelSerializer):
    class Meta:
        model = LecturaConsumo
        fields = '__all__'
        read_only_fields = ('created_at',)

    def validate(self, data):
        medidor = data.get('medidor')
        anio = data.get('anio')
        mes = data.get('mes')

        if medidor is None or anio is None or mes is None:
            return data

        qs = LecturaConsumo.objects.filter(medidor=medidor, anio=anio, mes=mes)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Ya existe una lectura para este medidor en el mismo año y mes.")
        return data


class BoletaSerializer(serializers.ModelSerializer):
    cliente = ClienteSerializer(read_only=True)
    cliente_id = serializers.PrimaryKeyRelatedField(source='cliente', queryset=Cliente.objects.all(), write_only=True, required=False)

    class Meta:
        model = Boleta
        fields = ('id','cliente','cliente_id','anio','mes','kwh_total','tarifa_base','cargos','iva','total_pagar','estado','created_at')
        read_only_fields = ('kwh_total','tarifa_base','cargos','iva','total_pagar','created_at','cliente')
