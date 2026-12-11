from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from . import models as m
from .access import manager, roles, scope, docentes
from .access import TUTOR, STUDENT, WELFARE


class TutorForm(UserCreationForm):

    first_name = forms.CharField(label="Nombres", max_length=150)
    last_name = forms.CharField(label="Apellidos", max_length=150)
    email = forms.EmailField()
    codigo_docente = forms.CharField(max_length=20)
    especialidad = forms.CharField(max_length=100)
    telefono_institucional = forms.CharField(max_length=15)

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "codigo_docente",
            "especialidad",
            "telefono_institucional",
            "password1",
            "password2"
        )

    def clean_codigo_docente(self):
        codigo = self.cleaned_data["codigo_docente"].strip()

        if m.PerfilTutor.objects.filter(
            codigo_docente__iexact=codigo
        ).exists():
            raise forms.ValidationError("Código docente duplicado.")

        return codigo


class PerfilTutorForm(forms.ModelForm):

    class Meta:
        model = m.PerfilTutor
        fields = (
            "codigo_docente",
            "especialidad",
            "telefono_institucional"
        )

    def clean_codigo_docente(self):
        codigo = self.cleaned_data["codigo_docente"].strip()

        duplicado = m.PerfilTutor.objects.filter(
            codigo_docente__iexact=codigo
        ).exclude(pk=self.instance.pk).exists()

        if not codigo or duplicado:
            raise forms.ValidationError("Código obligatorio y único.")

        return codigo


class AccountForm(UserCreationForm):

    role = forms.ChoiceField(
        label="Rol institucional",
        choices=[
            ("Administrador", "Administrador"),
            ("Estudiante", "Estudiante"),
            ("Bienestar_Estudiantil", "Bienestar estudiantil"),
            ("Responsable_Tutoria", "Responsable de tutoría"),
            ("Coordinador_Tutoria", "Coordinador")
        ]
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "password1",
            "password2"
        )


def make_form(model, fields, user, data=None, instance=None):

    fields = fields.split()
    edit = bool(instance and instance.pk)

    if model is m.SolicitudTutoria:
        fields = ["estado"] if edit else ["estudiante", "motivo"]

    if model is m.AsignacionTutoria:
        if edit:
            fields = ["fecha_fin", "observaciones"]
        else:
            fields = [f for f in fields if f != "fecha_fin"]

    if model is m.Derivacion and edit:
        fields = ["servicio", "responsable", "motivo"]

    class F(forms.modelform_factory(model, fields=fields)):

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)

            for name, field in self.fields.items():

                if isinstance(
                    field,
                    (forms.ModelChoiceField, forms.ModelMultipleChoiceField)
                ):

                    related = field.queryset.model

                    if related is User:

                        if model is m.Estudiante:
                            qs = User.objects.filter(
                                groups__name=STUDENT,
                                is_active=True
                            )

                        elif model is m.Derivacion:
                            qs = User.objects.filter(
                                groups__name=WELFARE,
                                is_active=True
                            )

                        elif model is m.AccionPlan:
                            qs = User.objects.filter(
                                groups__name__in=[
                                    "Tutor_Docente",
                                    "Responsable_Tutoria",
                                    "Coordinador_Tutoria"
                                ],
                                is_active=True
                            )

                        else:
                            qs = docentes()

                        if not manager(user):
                            if name in ("tutor", "responsable"):
                                if model not in (m.Derivacion, m.AccionPlan):
                                    qs = qs.filter(pk=user.pk)

                        field.queryset = qs.distinct()

                    elif related is m.PerfilTutor:
                        field.queryset = scope(
                            user, related
                        ).filter(usuario__is_active=True)

                    elif (
                        model is m.Satisfaccion and
                        related is m.SesionTutoria and
                        STUDENT in roles(user)
                    ):
                        field.queryset = m.SesionTutoria.objects.filter(
                            caso__estudiante__usuario=user
                        )

                    else:
                        field.queryset = scope(user, related)

                    if edit and name in (
                        "estudiante", "grupo", "caso",
                        "plan", "compromiso", "derivacion",
                        "sesion", "solicitud"
                    ):
                        if model is not m.GrupoTutoria:
                            field.disabled = True

                if isinstance(field, forms.DateTimeField):
                    field.widget = forms.DateTimeInput(
                        format="%Y-%m-%dT%H:%M",
                        attrs={"type": "datetime-local"}
                    )
                    field.input_formats = [
                        "%Y-%m-%dT%H:%M",
                        "%Y-%m-%d %H:%M:%S"
                    ]

                elif isinstance(field, forms.DateField):
                    field.widget = forms.DateInput(
                        format="%Y-%m-%d",
                        attrs={"type": "date"}
                    )

            if model is m.CasoSeguimiento:
                self.fields["responsable"].required = True

            if (
                model is m.SolicitudTutoria and
                not edit and
                STUDENT in roles(user) and
                not manager(user)
            ):
                self.fields["estudiante"].queryset = (
                    m.Estudiante.objects.filter(usuario=user)
                )

        def clean(self):

            datos = super().clean()

            if model is m.Estudiante:
                dni = datos.get("dni", "")

                if len(dni) != 8 or not dni.isascii() or not dni.isdigit():
                    self.add_error("dni", "El DNI debe tener 8 números.")

                ciclo = datos.get("ciclo")

                if ciclo is not None and ciclo < 1:
                    self.add_error("ciclo", "El ciclo debe ser mayor a cero.")

            if model is m.SesionGrupal:

                grupo = datos.get("grupo")
                participantes = datos.get("participantes")

                if grupo and participantes is not None:
                    if participantes.exclude(
                        pk__in=grupo.estudiantes.values("pk")
                    ).exists():
                        self.add_error(
                            "participantes",
                            "Seleccione únicamente integrantes del grupo."
                        )

            if model is m.CasoSeguimiento:

                tipo = datos.get("tipo_riesgo")

                if tipo:
                    existe = m.CriterioRiesgo.objects.filter(
                        tipo=tipo,
                        activo=True
                    ).exists()

                    if not existe:
                        self.add_error(
                            "tipo_riesgo",
                            "Configure primero un criterio de riesgo activo."
                        )

                if edit and instance.estado == "CERRADO":
                    raise forms.ValidationError("El caso está cerrado.")

            caso = None

            if edit and model is m.Derivacion:
                caso = instance.caso

            for key in ("caso", "plan", "compromiso", "derivacion"):
                obj = datos.get(key)

                if obj:
                    caso = obj if key == "caso" else obj.caso

            if caso and caso.estado == "CERRADO":
                raise forms.ValidationError("El caso ya está cerrado.")

            if model is m.GrupoTutoria and edit:
                if instance.asignaciones.exists():
                    raise forms.ValidationError(
                        "El grupo tiene historial. Cree otro grupo para no alterar las asignaciones anteriores."
                    )

            if model is m.AsignacionTutoria and edit:
                if instance.fecha_fin:
                    raise forms.ValidationError("La asignación ya finalizó.")

                if datos.get("fecha_fin") is None:
                    self.add_error("fecha_fin", "Indique la fecha de finalización.")

            if model is m.CierreCaso and caso:
                pendientes = m.Derivacion.objects.filter(
                    caso=caso
                ).exclude(
                    estado__in=["ATENDIDA", "CERRADA"]
                ).exists()

                if pendientes:
                    raise forms.ValidationError(
                        "Existen derivaciones pendientes de atención."
                    )

            return datos

    return F(data=data, instance=instance)
