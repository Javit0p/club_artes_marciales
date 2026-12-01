from rest_framework import serializers
from dojoApp.models import Alumno
from eventosApp.models import Evento, InscripcionEvento


# ==========================================
# 1. SERIALIZERS DE ALUMNO (Mantenedor 1)
# ==========================================
class AlumnoAdminSerializer(serializers.ModelSerializer):
    """Serializer completo para perfil Administrador (acceso a datos sensibles)."""
    cinturon_nombre = serializers.CharField(source='cinturon.nombre', read_only=True)

    class Meta:
        model = Alumno
        fields = [
            'id', 'nombre', 'documento', 'horario',
            'cinturon', 'cinturon_nombre', 'estado',
            'fecha_ingreso', 'foto', 'documentos'
        ]


class AlumnoPublicSerializer(serializers.ModelSerializer):
    """Serializer restringido para perfil Usuario (oculta RUT, foto y documentos)."""
    cinturon_nombre = serializers.CharField(source='cinturon.nombre', read_only=True)

    class Meta:
        model = Alumno
        fields = ['id', 'nombre', 'horario', 'cinturon', 'cinturon_nombre', 'estado']


# ==========================================
# 2. SERIALIZERS DE EVENTO (Mantenedor 2)
# ==========================================
class EventoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evento
        fields = ['id', 'titulo', 'fecha', 'lugar', 'descripcion']


# ==========================================
# 3. SERIALIZERS DE INSCRIPCIÓN (Transacción)
# ==========================================
class InscripcionAdminSerializer(serializers.ModelSerializer):
    """Serializer completo para Administrador (incluye RUT y observaciones sensibles)."""
    alumno_nombre = serializers.CharField(source='alumno.nombre', read_only=True)
    alumno_rut = serializers.CharField(source='alumno.documento', read_only=True)
    evento_titulo = serializers.CharField(source='evento.titulo', read_only=True)

    class Meta:
        model = InscripcionEvento
        fields = [
            'id', 'alumno', 'alumno_nombre', 'alumno_rut',
            'evento', 'evento_titulo', 'fecha_inscripcion',
            'estado_pago', 'observaciones'
        ]


class InscripcionPublicSerializer(serializers.ModelSerializer):
    """Serializer restringido para Usuario (oculta RUT del alumno y observaciones)."""
    alumno_nombre = serializers.CharField(source='alumno.nombre', read_only=True)
    evento_titulo = serializers.CharField(source='evento.titulo', read_only=True)

    class Meta:
        model = InscripcionEvento
        fields = [
            'id', 'alumno', 'alumno_nombre',
            'evento', 'evento_titulo', 'fecha_inscripcion', 'estado_pago'
        ]