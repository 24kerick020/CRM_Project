from rest_framework import serializers

from tutoria import models as m


class EstudianteSerializer(serializers.ModelSerializer):

    programa = serializers.CharField(
        source="get_programa_estudios_display",
        read_only=True
    )

    class Meta:

        model = m.Estudiante

        fields = (
            "id",
            "nombre",
            "apellido",
            "programa",
            "ciclo",
            "condicion",
        )

        read_only_fields = fields


class TutorSerializer(serializers.ModelSerializer):

    nombre = serializers.SerializerMethodField()

    def get_nombre(self, obj):

        return (
            obj.usuario.get_full_name()
            or obj.usuario.username
        )

    class Meta:

        model = m.PerfilTutor

        fields = (
            "id",
            "nombre",
            "codigo_docente",
            "especialidad",
        )

        read_only_fields = fields


class AsignacionSerializer(serializers.ModelSerializer):

    class Meta:

        model = m.AsignacionTutoria

        fields = (
            "id",
            "tutor",
            "estudiante",
            "grupo",
            "fecha_inicio",
            "fecha_fin",
        )

        read_only_fields = fields


class CasoSerializer(serializers.ModelSerializer):

    class Meta:

        model = m.CasoSeguimiento

        fields = (
            "id",
            "estudiante",
            "tipo_riesgo",
            "nivel_riesgo",
            "estado",
            "fecha_apertura",
        )

        read_only_fields = fields


class SolicitudSerializer(serializers.ModelSerializer):

    class Meta:

        model = m.SolicitudTutoria

        fields = (
            "id",
            "estudiante",
            "fecha",
            "estado",
        )

        read_only_fields = fields


class CitaSerializer(serializers.ModelSerializer):

    class Meta:

        model = m.CitaTutoria

        fields = (
            "id",
            "estudiante",
            "tutor",
            "inicio",
            "fin",
            "modalidad",
            "estado",
        )

        read_only_fields = fields


class SesionSerializer(serializers.ModelSerializer):

    class Meta:

        model = m.SesionTutoria

        fields = (
            "id",
            "caso",
            "tutor",
            "modalidad",
            "duracion_minutos",
            "fecha_sesion",
        )

        read_only_fields = fields


class CompromisoSerializer(serializers.ModelSerializer):

    class Meta:

        model = m.Compromiso

        fields = (
            "id",
            "caso",
            "fecha_limite",
            "estado",
        )

        read_only_fields = fields


class DerivacionSerializer(serializers.ModelSerializer):

    class Meta:

        model = m.Derivacion

        fields = (
            "id",
            "servicio",
            "fecha",
            "estado",
        )

        read_only_fields = fields


class PermanenciaSerializer(serializers.ModelSerializer):

    class Meta:

        model = m.Permanencia

        fields = (
            "id",
            "estudiante",
            "estado",
            "fecha",
        )

        read_only_fields = fields