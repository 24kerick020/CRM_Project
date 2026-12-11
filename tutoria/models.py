from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


# RF-TU01: ESTUDIANTES

class Estudiante(models.Model):

    class ProgramaEstudios(models.TextChoices):
        DSI = "DSI", "Desarrollo de Sistemas de Información"
        ADM = "ADM", "Administración de Empresas"
        CON = "CON", "Contabilidad"
        ENF = "ENF", "Enfermería Técnica"
        OTRO = "OTRO", "Otro programa"

    class Condicion(models.TextChoices):
        REGULAR = "REGULAR", "Regular"
        EN_RIESGO = "EN_RIESGO", "En riesgo"
        BECARIO = "BECARIO", "Becario / Convenio"

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="estudiante_crm"
    )
    nombre = models.CharField("nombres", max_length=100)
    apellido = models.CharField("apellidos", max_length=100)
    dni = models.CharField("DNI", max_length=8, unique=True)
    email = models.EmailField("correo electrónico", unique=True)
    telefono = models.CharField("teléfono", max_length=15)
    direccion = models.CharField("dirección", max_length=200, blank=True)
    programa_estudios = models.CharField(
        max_length=10,
        choices=ProgramaEstudios.choices,
        default=ProgramaEstudios.DSI
    )
    ciclo = models.PositiveSmallIntegerField(default=1)
    condicion = models.CharField(
        max_length=10,
        choices=Condicion.choices,
        default=Condicion.REGULAR
    )

    class Meta:
        verbose_name = "estudiante"
        verbose_name_plural = "estudiantes"
        ordering = ["apellido", "nombre"]

    def __str__(self):
        return f"{self.apellido}, {self.nombre} ({self.dni})"


# RF-TU11: CASOS DE SEGUIMIENTO

class CasoSeguimiento(models.Model):

    class TipoRiesgo(models.TextChoices):
        ACADEMICO = "ACADEMICO", "Académico"
        ECONOMICO = "ECONOMICO", "Económico"
        FAMILIAR = "FAMILIAR", "Familiar"
        SOCIOEMOCIONAL = "SOCIOEMOCIONAL", "Socioemocional"
        OTRO = "OTRO", "Otro"

    class NivelRiesgo(models.TextChoices):
        BAJO = "BAJO", "Bajo"
        MEDIO = "MEDIO", "Medio"
        ALTO = "ALTO", "Alto"

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.PROTECT,
        related_name="casos"
    )
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="casos_responsable"
    )
    titulo = models.CharField("título del caso", max_length=150)
    tipo_riesgo = models.CharField(
        max_length=15,
        choices=TipoRiesgo.choices
    )
    nivel_riesgo = models.CharField(
        max_length=10,
        choices=NivelRiesgo.choices,
        default=NivelRiesgo.BAJO
    )
    estado = models.CharField(
        max_length=15,
        choices=[
            ("ABIERTO", "Abierto"),
            ("SEGUIMIENTO", "En seguimiento"),
            ("DERIVADO", "Derivado"),
            ("CERRADO", "Cerrado")
        ],
        default="ABIERTO"
    )
    promedio_ponderado = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(20)
        ]
    )
    fecha_apertura = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "caso de seguimiento"
        verbose_name_plural = "casos de seguimiento"
        ordering = ["-fecha_apertura", "titulo"]

    def __str__(self):
        return f"{self.titulo} - {self.estudiante.apellido}"


# RF-TU09: SESIONES INDIVIDUALES

class SesionTutoria(models.Model):

    class Modalidad(models.TextChoices):
        PRESENCIAL = "PRESENCIAL", "Presencial"
        VIRTUAL = "VIRTUAL", "Virtual"

    caso = models.ForeignKey(
        CasoSeguimiento,
        on_delete=models.PROTECT,
        related_name="sesiones"
    )
    tutor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sesiones_tutoria"
    )
    motivo_sesion = models.CharField(
        "motivo de la sesión",
        max_length=200
    )
    acuerdos = models.TextField("orientaciones y acuerdos")
    modalidad = models.CharField(
        max_length=12,
        choices=Modalidad.choices,
        default=Modalidad.PRESENCIAL
    )
    duracion_minutos = models.PositiveSmallIntegerField(
        default=30,
        validators=[MinValueValidator(1)]
    )
    fecha_sesion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "sesión de tutoría"
        verbose_name_plural = "sesiones de tutoría"
        ordering = ["-fecha_sesion"]

    def __str__(self):
        return f"{self.motivo_sesion} ({self.fecha_sesion:%d/%m/%Y})"


# RF-TU02: TUTORES

class PerfilTutor(models.Model):

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil_tutor"
    )
    codigo_docente = models.CharField(max_length=20, blank=True)
    especialidad = models.CharField(max_length=100, blank=True)
    telefono_institucional = models.CharField(max_length=15, blank=True)

    class Meta:
        verbose_name = "perfil de tutor"
        verbose_name_plural = "perfiles de tutor"

    def __str__(self):
        return self.usuario.get_full_name() or self.usuario.username


# RF-TU03: GRUPOS Y ASIGNACIONES

class GrupoTutoria(models.Model):

    nombre = models.CharField(max_length=100, unique=True)
    estudiantes = models.ManyToManyField(
        Estudiante,
        related_name="grupos_tutoria"
    )
    fecha_creacion = models.DateTimeField(
        default=timezone.now,
        editable=False
    )

    def __str__(self):
        return self.nombre


class AsignacionTutoria(models.Model):

    tutor = models.ForeignKey(
        PerfilTutor,
        on_delete=models.PROTECT,
        related_name="asignaciones"
    )
    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="asignaciones_tutoria"
    )
    grupo = models.ForeignKey(
        GrupoTutoria,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="asignaciones"
    )
    fecha_inicio = models.DateField(default=timezone.localdate)
    fecha_fin = models.DateField(null=True, blank=True)
    observaciones = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(
                        estudiante__isnull=False,
                        grupo__isnull=True
                    ) |
                    models.Q(
                        estudiante__isnull=True,
                        grupo__isnull=False
                    )
                ),
                name="asignacion_destino_unico"
            ),
            models.UniqueConstraint(
                fields=["estudiante"],
                condition=models.Q(
                    fecha_fin__isnull=True,
                    estudiante__isnull=False
                ),
                name="asignacion_individual_unica"
            ),
            models.UniqueConstraint(
                fields=["grupo"],
                condition=models.Q(
                    fecha_fin__isnull=True,
                    grupo__isnull=False
                ),
                name="asignacion_grupal_unica"
            )
        ]

    @property
    def activa(self):
        return self.fecha_fin is None

    def clean(self):
        if bool(self.estudiante_id) == bool(self.grupo_id):
            raise ValidationError(
                "Seleccione un estudiante o un grupo, no ambos."
            )

        if self.fecha_inicio and self.fecha_inicio > timezone.localdate():
            raise ValidationError("La fecha de inicio no puede ser futura.")

        if self.fecha_fin and self.fecha_inicio:
            if self.fecha_fin < self.fecha_inicio:
                raise ValidationError("Las fechas son incorrectas.")

        if self.fecha_fin and self.fecha_fin > timezone.localdate():
            raise ValidationError("La fecha de finalización no puede ser futura.")

        if self.tutor_id:
            usuario = self.tutor.usuario
            if not usuario.groups.filter(name="Tutor_Docente").exists():
                raise ValidationError("Seleccione un tutor docente.")

            if not usuario.is_active and not self.fecha_fin:
                raise ValidationError("El tutor está inactivo.")

    def __str__(self):
        return f"{self.tutor} - {self.estudiante or self.grupo}"


# RF-TU04: CARACTERIZACION

class Caracterizacion(models.Model):

    estudiante = models.OneToOneField(
        Estudiante,
        on_delete=models.PROTECT,
        related_name="caracterizacion"
    )
    necesidades_academicas = models.TextField(blank=True)
    condiciones_estudio = models.TextField(blank=True)
    recursos_apoyo = models.TextField(blank=True)
    actualizado = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.estudiante)


# RF-TU05: FACTORES DE RIESGO

class FactorRiesgo(models.Model):

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.PROTECT,
        related_name="factores"
    )
    tipo = models.CharField(
        max_length=15,
        choices=CasoSeguimiento.TipoRiesgo.choices
    )
    descripcion = models.TextField()
    activo = models.BooleanField(default=True)
    fecha = models.DateField(default=timezone.localdate)

    def __str__(self):
        return f"{self.estudiante} - {self.get_tipo_display()}"


# RF-TU06: CRITERIOS CONFIGURABLES

class CriterioRiesgo(models.Model):

    nombre = models.CharField(max_length=100, unique=True)
    tipo = models.CharField(
        max_length=15,
        choices=CasoSeguimiento.TipoRiesgo.choices,
        unique=True
    )
    maximo_promedio_alto = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(20)]
    )
    maximo_promedio_medio = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(20)]
    )
    nivel_base = models.CharField(
        max_length=10,
        choices=CasoSeguimiento.NivelRiesgo.choices,
        default="BAJO"
    )
    activo = models.BooleanField(default=True)

    def clean(self):
        if self.maximo_promedio_alto is not None:
            if self.maximo_promedio_medio is not None:
                if self.maximo_promedio_alto > self.maximo_promedio_medio:
                    raise ValidationError("Los umbrales son incorrectos.")

    def __str__(self):
        return self.nombre


# RF-TU07: SOLICITUDES

class SolicitudTutoria(models.Model):

    estudiante = models.ForeignKey(Estudiante, on_delete=models.PROTECT)
    motivo = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=15,
        choices=[
            ("PENDIENTE", "Pendiente"),
            ("ACEPTADA", "Aceptada"),
            ("RECHAZADA", "Rechazada")
        ],
        default="PENDIENTE"
    )

    def __str__(self):
        return f"Solicitud {self.pk} - {self.estudiante}"


# RF-TU08: CITAS

class CitaTutoria(models.Model):

    estudiante = models.ForeignKey(Estudiante, on_delete=models.PROTECT)
    tutor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    solicitud = models.ForeignKey(
        SolicitudTutoria,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    inicio = models.DateTimeField()
    fin = models.DateTimeField()
    modalidad = models.CharField(
        max_length=12,
        choices=SesionTutoria.Modalidad.choices
    )
    estado = models.CharField(
        max_length=15,
        choices=[
            ("PROGRAMADA", "Programada"),
            ("REALIZADA", "Realizada"),
            ("CANCELADA", "Cancelada"),
            ("NO_ASISTIO", "No asistió")
        ],
        default="PROGRAMADA"
    )

    def clean(self):
        if self.inicio and self.fin:
            if self.fin <= self.inicio:
                raise ValidationError("La hora final debe ser posterior al inicio.")

        if self.solicitud_id:
            if self.solicitud.estudiante_id != self.estudiante_id:
                raise ValidationError("La solicitud corresponde a otro estudiante.")

        if self.inicio and self.fin and self.tutor_id:
            if self.estado != "CANCELADA":
                conflicto = CitaTutoria.objects.filter(
                    tutor_id=self.tutor_id,
                    inicio__lt=self.fin,
                    fin__gt=self.inicio
                ).exclude(
                    estado="CANCELADA"
                ).exclude(pk=self.pk).exists()

                if conflicto:
                    raise ValidationError("El tutor tiene otra cita en ese horario.")

    def __str__(self):
        return f"{self.estudiante} - {self.inicio:%d/%m/%Y %H:%M}"


# RF-TU10: SESIONES GRUPALES

class SesionGrupal(models.Model):

    grupo = models.ForeignKey(GrupoTutoria, on_delete=models.PROTECT)
    tutor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    fecha = models.DateTimeField(default=timezone.now)
    tema = models.CharField(max_length=200)
    orientaciones = models.TextField()
    participantes = models.ManyToManyField(Estudiante)
    modalidad = models.CharField(
        max_length=12,
        choices=SesionTutoria.Modalidad.choices,
        default="PRESENCIAL"
    )

    def __str__(self):
        return self.tema


# RF-TU12: PLANES Y ACCIONES

class PlanAcompanamiento(models.Model):

    caso = models.ForeignKey(CasoSeguimiento, on_delete=models.PROTECT)
    objetivo = models.TextField()
    inicio = models.DateField(default=timezone.localdate)
    fin = models.DateField()

    def clean(self):
        if self.inicio and self.fin and self.fin < self.inicio:
            raise ValidationError("Las fechas del plan son incorrectas.")

    def __str__(self):
        return f"Plan {self.pk} - {self.caso}"


class AccionPlan(models.Model):

    plan = models.ForeignKey(PlanAcompanamiento, on_delete=models.PROTECT)
    accion = models.CharField(max_length=200)
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    fecha_limite = models.DateField()
    cumplida = models.BooleanField(default=False)

    def __str__(self):
        return self.accion


# RF-TU13: COMPROMISOS

class Compromiso(models.Model):

    caso = models.ForeignKey(CasoSeguimiento, on_delete=models.PROTECT)
    descripcion = models.TextField()
    fecha_limite = models.DateField()
    estado = models.CharField(
        max_length=15,
        choices=[
            ("PENDIENTE", "Pendiente"),
            ("CUMPLIDO", "Cumplido"),
            ("INCUMPLIDO", "Incumplido")
        ],
        default="PENDIENTE"
    )

    def __str__(self):
        return f"Compromiso {self.pk} - {self.caso}"


# RF-TU14: SEGUIMIENTO

class Seguimiento(models.Model):

    compromiso = models.ForeignKey(Compromiso, on_delete=models.PROTECT)
    fecha = models.DateTimeField(auto_now_add=True)
    avance = models.TextField()
    estado = models.CharField(
        max_length=15,
        choices=Compromiso._meta.get_field("estado").choices
    )
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    def __str__(self):
        return f"Seguimiento {self.pk}"


# RF-TU15: DERIVACIONES

class Derivacion(models.Model):

    caso = models.ForeignKey(CasoSeguimiento, on_delete=models.PROTECT)
    servicio = models.CharField(max_length=100)
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="derivaciones_recibidas"
    )
    motivo = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=15,
        choices=[
            ("PENDIENTE", "Pendiente"),
            ("ATENDIDA", "Atendida"),
            ("EN_ATENCION", "En atención"),
            ("CERRADA", "Cerrada")
        ],
        default="PENDIENTE"
    )

    def __str__(self):
        return f"Derivación {self.pk} - {self.servicio}"


# RF-TU16: SEGUIMIENTO DE DERIVACIONES

class SeguimientoDerivacion(models.Model):

    derivacion = models.ForeignKey(Derivacion, on_delete=models.PROTECT)
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=15,
        choices=Derivacion._meta.get_field("estado").choices
    )
    resultado_autorizado = models.TextField()
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    def __str__(self):
        return f"Seguimiento derivación {self.pk}"


# RF-TU17: ALERTAS

class Alerta(models.Model):

    estudiante = models.ForeignKey(Estudiante, on_delete=models.PROTECT)
    motivo = models.CharField(max_length=250)
    fecha = models.DateTimeField(auto_now_add=True)
    atendida = models.BooleanField(default=False)
    clave = models.CharField(
        max_length=80,
        unique=True,
        null=True,
        blank=True,
        editable=False
    )

    def __str__(self):
        return self.motivo


# RF-TU19: CIERRE DE CASOS

class CierreCaso(models.Model):

    caso = models.OneToOneField(CasoSeguimiento, on_delete=models.PROTECT)
    resultado = models.TextField()
    motivo = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    def __str__(self):
        return f"Cierre - {self.caso}"


# RF-TU20: SATISFACCION

class Satisfaccion(models.Model):

    estudiante = models.ForeignKey(Estudiante, on_delete=models.PROTECT)
    sesion = models.ForeignKey(SesionTutoria, on_delete=models.PROTECT)
    puntuacion = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comentario = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["estudiante", "sesion"],
                name="encuesta_unica"
            )
        ]

    def clean(self):
        if self.sesion_id and self.estudiante_id:
            if self.sesion.caso.estudiante_id != self.estudiante_id:
                raise ValidationError(
                    "La sesión no corresponde al estudiante."
                )

    def __str__(self):
        return f"Encuesta {self.pk}"


# RF-TU21: PERMANENCIA

class Permanencia(models.Model):

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.PROTECT,
        related_name="permanencias"
    )
    estado = models.CharField(
        max_length=20,
        choices=[
            ("CONTINUIDAD", "Continuidad"),
            ("RETIRO", "Retiro"),
            ("REINCORPORACION", "Reincorporación")
        ]
    )
    fecha = models.DateField(default=timezone.localdate)
    motivo = models.TextField(blank=True)

    def __str__(self):
        return f"{self.estudiante} - {self.get_estado_display()}"


# RF-TU18 Y RF-TU22: TRAZABILIDAD

class Historial(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    entidad = models.CharField(max_length=60)
    registro = models.PositiveIntegerField()
    accion = models.CharField(max_length=20)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.entidad} {self.registro} - {self.accion}"
