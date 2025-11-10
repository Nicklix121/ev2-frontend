from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ClienteViewSet,
    MedidorViewSet,
    LecturaConsumoViewSet,
    BoletaViewSet,
    descargar_boleta,
)

#enrutador automático para los ViewSets
router = DefaultRouter()
router.register(r'clientes', ClienteViewSet, basename='cliente')
router.register(r'medidores', MedidorViewSet, basename='medidor')
router.register(r'lecturas', LecturaConsumoViewSet, basename='lectura')
router.register(r'boletas', BoletaViewSet, basename='boleta')

urlpatterns = [
    path('api/', include(router.urls)),
    # Endpoint adicional: descargar PDF de boleta
    path('api/boletas/<int:id>/pdf/', descargar_boleta, name='descargar_boleta'),
]
