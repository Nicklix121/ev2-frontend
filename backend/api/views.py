from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from datetime import datetime
from decimal import Decimal
from django.core.mail import EmailMessage
from django.template.loader import get_template
from io import BytesIO
from weasyprint import HTML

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

    @action(detail=True, methods=['post'])
    def enviar_correo(self, request, pk=None):
        boleta = get_object_or_404(Boleta, id=pk)
        cliente = boleta.cliente

        # Renderizamos el HTML de la boleta
        template = get_template('boletas/boleta_api.html')
        html_content = template.render({'boleta': boleta})
        
        # Generamos el PDF desde HTML
        pdf_bytes = HTML(string=html_content, base_url=request.build_absolute_uri()).write_pdf()

        # Creamos el correo
        email = EmailMessage(
            subject=f"Boleta {boleta.mes}/{boleta.anio}",
            body=f"Estimado {cliente.nombre_razon}, adjuntamos su boleta del mes {boleta.mes}/{boleta.anio}.",
            from_email='tu_correo@gmail.com',
            to=[cliente.email_contacto],
        )

        # Adjuntamos el PDF
        email.attach(f"boleta_{boleta.id}.pdf", pdf_bytes, "application/pdf")

        try:
            email.send()
            return Response({"status": "Boleta enviada correctamente"})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




@api_view(['GET'])
def descargar_boleta(request, id):
    boleta = get_object_or_404(Boleta, id=id)

    template = get_template('boletas/boleta_api.html')  # tu HTML en templates/boletas/
    html_content = template.render({'boleta': boleta})
    
    pdf_file = HTML(string=html_content, base_url=request.build_absolute_uri()).write_pdf()

    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="boleta_{id}.pdf"'
    return response



