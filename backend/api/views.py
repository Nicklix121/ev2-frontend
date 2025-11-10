from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from datetime import datetime
from decimal import Decimal

from .models import Cliente, Medidor, LecturaConsumo, Boleta
from .serializers import (
    ClienteSerializer,
    MedidorSerializer,
    LecturaConsumoSerializer,
    BoletaSerializer
)

class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all().order_by('nombre_razon')
    serializer_class = ClienteSerializer


class MedidorViewSet(viewsets.ModelViewSet):
    queryset = Medidor.objects.select_related('cliente').all().order_by('codigo_medidor')
    serializer_class = MedidorSerializer


class LecturaConsumoViewSet(viewsets.ModelViewSet):
    queryset = LecturaConsumo.objects.select_related('medidor').all()
    serializer_class = LecturaConsumoSerializer

    @action(detail=False, methods=['get'])
    def filtrar(self, request):
        #Endpoint extra:
        #GET /api/lecturas/filtrar/?medidor=<id>&anio=<int>&mes=<int>
        medidor_id = request.query_params.get('medidor')
        anio = request.query_params.get('anio')
        mes = request.query_params.get('mes')

        queryset = self.get_queryset()
        if medidor_id:
            queryset = queryset.filter(medidor_id=medidor_id)
        if anio:
            queryset = queryset.filter(anio=anio)
        if mes:
            queryset = queryset.filter(mes=mes)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class BoletaViewSet(viewsets.ModelViewSet):
    queryset = Boleta.objects.select_related('cliente').all()
    serializer_class = BoletaSerializer

    # Generar boleta
    @action(detail=False, methods=['post'])
    def generar(self, request):
        #POST /api/boletas/generar/
        #Body: { "cliente": <id>, "anio": 2025, "mes": 11 }
        #Calcula el consumo total de un cliente y genera su boleta.
     
        cliente_id = request.data.get('cliente')
        if not cliente_id:
            return Response({"error": "Debe enviar 'cliente' (id)."}, status=status.HTTP_400_BAD_REQUEST)

        cliente = get_object_or_404(Cliente, id=cliente_id)
        anio = int(request.data.get('anio', datetime.now().year))
        mes = int(request.data.get('mes', datetime.now().month))

        # Verificar si ya existe boleta del mismo periodo
        if Boleta.objects.filter(cliente=cliente, anio=anio, mes=mes).exists():
            return Response({"error": "Ya existe una boleta para este cliente y periodo."},
                            status=status.HTTP_409_CONFLICT)

        # Buscar lecturas del cliente (por todos sus medidores)
        medidores = Medidor.objects.filter(cliente=cliente)
        if not medidores.exists():
            return Response({"error": "El cliente no posee medidores registrados."},
                            status=status.HTTP_400_BAD_REQUEST)

        total_kwh = 0
        for medidor in medidores:
            lectura_actual = LecturaConsumo.objects.filter(
                medidor=medidor, anio=anio, mes=mes
            ).first()
            if lectura_actual:
                # buscar lectura del mes anterior
                if mes == 1:
                    prev_mes = 12
                    prev_anio = anio - 1
                else:
                    prev_mes = mes - 1
                    prev_anio = anio

                lectura_anterior = LecturaConsumo.objects.filter(
                    medidor=medidor, anio=prev_anio, mes=prev_mes
                ).first()

                prev_valor = lectura_anterior.lectura_kwh if lectura_anterior else 0
                consumo = lectura_actual.lectura_kwh - prev_valor
                total_kwh += max(consumo, 0)

        if total_kwh == 0:
            return Response({"error": "No hay lecturas suficientes para calcular consumo."},
                            status=status.HTTP_400_BAD_REQUEST)

        # Cálculo de montos
        tarifa_base = Decimal("120.00")
        cargos = Decimal("1000.00")
        subtotal = (tarifa_base * Decimal(total_kwh)) + cargos
        iva = subtotal * Decimal("0.19")
        total = subtotal + iva

        boleta = Boleta.objects.create(
            cliente=cliente,
            anio=anio,
            mes=mes,
            kwh_total=total_kwh,
            tarifa_base=tarifa_base,
            cargos=cargos,
            iva=iva,
            total_pagar=total,
            estado='emitida'
        )

        serializer = BoletaSerializer(boleta)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # Filtrar boletas por cliente/año/mes
    @action(detail=False, methods=['get'])
    def filtrar(self, request):
        #GET /api/boletas/filtrar/?cliente=<id>&anio=<int>&mes=<int>
      
        cliente_id = request.query_params.get('cliente')
        anio = request.query_params.get('anio')
        mes = request.query_params.get('mes')

        queryset = self.get_queryset()
        if cliente_id:
            queryset = queryset.filter(cliente_id=cliente_id)
        if anio:
            queryset = queryset.filter(anio=anio)
        if mes:
            queryset = queryset.filter(mes=mes)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)



@api_view(['GET'])
def descargar_boleta(request, id):
    #GET /api/boletas/<id>/pdf/

    boleta = get_object_or_404(Boleta, id=id)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="boleta_{id}.pdf"'

    p = canvas.Canvas(response)
    p.setFont("Helvetica", 12)
    p.drawString(100, 800, f"Boleta - Cliente: {boleta.cliente.nombre_razon}")
    p.drawString(100, 780, f"RUT: {boleta.cliente.rut}")
    p.drawString(100, 760, f"Periodo: {boleta.mes}/{boleta.anio}")
    p.drawString(100, 740, f"Consumo total (kWh): {boleta.kwh_total}")
    p.drawString(100, 720, f"Tarifa base: ${boleta.tarifa_base}")
    p.drawString(100, 700, f"Cargos: ${boleta.cargos}")
    p.drawString(100, 680, f"IVA: ${boleta.iva}")
    p.drawString(100, 660, f"Total a pagar: ${boleta.total_pagar}")
    p.showPage()
    p.save()

    return response

