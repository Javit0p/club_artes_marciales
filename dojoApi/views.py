from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiExample

from dojoApp.models import Alumno
from eventosApp.models import Evento, InscripcionEvento
from dojoApi.serializers import (
    AlumnoAdminSerializer, AlumnoPublicSerializer,
    EventoSerializer,
    InscripcionAdminSerializer, InscripcionPublicSerializer
)


def es_administrador(user):
    """Verifica si el usuario pertenece al grupo Administrador o es superusuario."""
    return user.is_superuser or user.groups.filter(name='Administrador').exists()


# ==============================================================================
# MANTENEDOR 1: ALUMNOS
# ==============================================================================
@extend_schema(
    tags=['1. Alumnos'],
    summary='Listado y registro de alumnos',
    description='GET: Lista alumnos (oculta datos sensibles si no es Administrador). POST: Registra un alumno (Solo Administrador).',
    request=AlumnoAdminSerializer,
    responses={200: AlumnoAdminSerializer, 201: AlumnoAdminSerializer, 400: dict, 403: dict},
    examples=[
        OpenApiExample(
            name='Ejemplo Registro Alumno',
            value={
                "nombre": "Carlos González",
                "documento": "1234567-5",
                "horario": "Horario Adulto",
                "cinturon": 1,
                "estado": "Activo"
            },
            request_only=True
        )
    ]
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def alumno_lista(request):
    admin = es_administrador(request.user)
    serializer_class = AlumnoAdminSerializer if admin else AlumnoPublicSerializer

    if request.method == 'GET':
        alumnos = Alumno.objects.all()
        serializer = serializer_class(alumnos, many=True)
        return Response({
            'perfil': 'Administrador' if admin else 'Usuario',
            'total': alumnos.count(),
            'resultados': serializer.data
        }, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        if not admin:
            return Response(
                {'error': 'Acceso denegado. Solo el perfil Administrador puede registrar alumnos.'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = AlumnoAdminSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'mensaje': 'Alumno registrado exitosamente.', 'data': serializer.data},
                status=status.HTTP_201_CREATED
            )
        return Response(
            {'error': 'Datos inválidos.', 'detalles': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )


@extend_schema(
    tags=['1. Alumnos'],
    summary='Detalle, actualización y eliminación de alumno',
    description='GET: Consulta alumno por ID. PUT/DELETE: Modifica o elimina alumno (Solo Administrador).',
    request=AlumnoAdminSerializer,
    responses={200: AlumnoAdminSerializer, 204: None, 403: dict, 404: dict}
)
@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def alumno_detalle(request, pk):
    admin = es_administrador(request.user)
    serializer_class = AlumnoAdminSerializer if admin else AlumnoPublicSerializer

    try:
        alumno = Alumno.objects.get(pk=pk)
    except Alumno.DoesNotExist:
        return Response(
            {'error': f'No se encontró ningún alumno con ID {pk}.'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        serializer = serializer_class(alumno)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not admin:
        return Response(
            {'error': 'Acceso denegado. No tiene permisos administrativos para modificar o eliminar registros.'},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method == 'PUT':
        serializer = AlumnoAdminSerializer(alumno, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'mensaje': 'Alumno actualizado correctamente.', 'data': serializer.data},
                status=status.HTTP_200_OK
            )
        return Response(
            {'error': 'Error de validación.', 'detalles': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    elif request.method == 'DELETE':
        alumno.delete()
        return Response(
            {'mensaje': 'Alumno eliminado correctamente.'},
            status=status.HTTP_204_NO_CONTENT
        )


# ==============================================================================
# MANTENEDOR 2: EVENTOS
# ==============================================================================
@extend_schema(
    tags=['2. Eventos'],
    summary='Listado y creación de eventos',
    description='GET: Lista eventos y torneos. POST: Crea un nuevo evento (Solo Administrador).',
    request=EventoSerializer,
    responses={200: EventoSerializer, 201: EventoSerializer, 400: dict, 403: dict},
    examples=[
        OpenApiExample(
            name='Ejemplo Creación Evento',
            value={
                "titulo": "Torneo Nacional ITF",
                "fecha": "2026-12-15",
                "lugar": "Polideportivo Ñuñoa",
                "descripcion": "Campeonato oficial de formas y combate."
            },
            request_only=True
        )
    ]
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def evento_lista(request):
    admin = es_administrador(request.user)

    if request.method == 'GET':
        eventos = Evento.objects.all()
        serializer = EventoSerializer(eventos, many=True)
        return Response({
            'total': eventos.count(),
            'resultados': serializer.data
        }, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        if not admin:
            return Response(
                {'error': 'Acceso denegado. Solo el perfil Administrador puede crear eventos.'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = EventoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'mensaje': 'Evento creado exitosamente.', 'data': serializer.data},
                status=status.HTTP_201_CREATED
            )
        return Response(
            {'error': 'Datos inválidos.', 'detalles': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )


@extend_schema(
    tags=['2. Eventos'],
    summary='Detalle, actualización y eliminación de evento',
    description='GET: Consulta evento por ID. PUT/DELETE: Modifica o elimina evento (Solo Administrador).',
    request=EventoSerializer,
    responses={200: EventoSerializer, 204: None, 403: dict, 404: dict}
)
@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def evento_detalle(request, pk):
    admin = es_administrador(request.user)

    try:
        evento = Evento.objects.get(pk=pk)
    except Evento.DoesNotExist:
        return Response(
            {'error': f'No se encontró ningún evento con ID {pk}.'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        serializer = EventoSerializer(evento)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not admin:
        return Response(
            {'error': 'Acceso denegado. Solo el perfil Administrador puede modificar o eliminar eventos.'},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method == 'PUT':
        serializer = EventoSerializer(evento, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'mensaje': 'Evento actualizado correctamente.', 'data': serializer.data},
                status=status.HTTP_200_OK
            )
        return Response(
            {'error': 'Error de validación.', 'detalles': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    elif request.method == 'DELETE':
        evento.delete()
        return Response(
            {'mensaje': 'Evento eliminado correctamente.'},
            status=status.HTTP_204_NO_CONTENT
        )


# ==============================================================================
# TRANSACCIÓN DEL NEGOCIO: INSCRIPCIONES A EVENTOS
# ==============================================================================
@extend_schema(
    tags=['3. Transacción - Inscripciones'],
    summary='Listado y registro de inscripciones a eventos',
    description='Transacción que vincula Alumnos con Eventos. GET: Lista inscripciones (oculta RUT y observaciones si no es Admin). POST: Registra inscripción.',
    request=InscripcionAdminSerializer,
    responses={200: InscripcionAdminSerializer, 201: InscripcionAdminSerializer, 400: dict, 403: dict},
    examples=[
        OpenApiExample(
            name='Ejemplo Inscripción Alumno a Evento',
            value={
                "alumno": 1,
                "evento": 1,
                "estado_pago": "Pagado",
                "observaciones": "Categoría juvenil hasta 65kg"
            },
            request_only=True
        )
    ]
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def inscripcion_lista(request):
    admin = es_administrador(request.user)
    serializer_class = InscripcionAdminSerializer if admin else InscripcionPublicSerializer

    if request.method == 'GET':
        inscripciones = InscripcionEvento.objects.select_related('alumno', 'evento').all()
        serializer = serializer_class(inscripciones, many=True)
        return Response({
            'perfil': 'Administrador' if admin else 'Usuario',
            'total': inscripciones.count(),
            'resultados': serializer.data
        }, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        if not admin:
            return Response(
                {'error': 'Acceso denegado. Solo el perfil Administrador puede registrar inscripciones.'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = InscripcionAdminSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'mensaje': 'Inscripción registrada exitosamente.', 'data': serializer.data},
                status=status.HTTP_201_CREATED
            )
        return Response(
            {'error': 'No se pudo procesar la inscripción.', 'detalles': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )


@extend_schema(
    tags=['3. Transacción - Inscripciones'],
    summary='Detalle, actualización y cancelación de inscripción',
    description='GET: Consulta inscripción por ID. PUT/DELETE: Actualiza estado de pago o cancela inscripción (Solo Administrador).',
    request=InscripcionAdminSerializer,
    responses={200: InscripcionAdminSerializer, 204: None, 403: dict, 404: dict}
)
@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def inscripcion_detalle(request, pk):
    admin = es_administrador(request.user)
    serializer_class = InscripcionAdminSerializer if admin else InscripcionPublicSerializer

    try:
        inscripcion = InscripcionEvento.objects.select_related('alumno', 'evento').get(pk=pk)
    except InscripcionEvento.DoesNotExist:
        return Response(
            {'error': f'No se encontró ninguna inscripción con ID {pk}.'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        serializer = serializer_class(inscripcion)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not admin:
        return Response(
            {'error': 'Acceso denegado. Solo el perfil Administrador puede modificar o cancelar inscripciones.'},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method == 'PUT':
        serializer = InscripcionAdminSerializer(inscripcion, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'mensaje': 'Inscripción actualizada correctamente.', 'data': serializer.data},
                status=status.HTTP_200_OK
            )
        return Response(
            {'error': 'Error de validación.', 'detalles': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    elif request.method == 'DELETE':
        inscripcion.delete()
        return Response(
            {'mensaje': 'Inscripción cancelada y eliminada correctamente.'},
            status=status.HTTP_204_NO_CONTENT
        )