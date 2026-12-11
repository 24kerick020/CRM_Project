from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from tutoria.management.commands.setup_tutor_roles import ROLES


OPCIONES_ROLES = [
    (nombre, nombre.replace("_", " "))
    for nombre in ROLES
]


class UsuarioNuevoForm(UserCreationForm):

    role = forms.ChoiceField(
        label="Rol institucional",
        choices=OPCIONES_ROLES,
    )

    email = forms.EmailField(label="Correo electronico")

    class Meta:
        model = User

        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "password1",
            "password2",
        )

    def clean_email(self):

        correo = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=correo).exists():

            raise forms.ValidationError(
                "Este correo ya esta registrado."
            )

        return correo


class UsuarioEditarForm(forms.ModelForm):

    role = forms.ChoiceField(
        label="Rol institucional",
        choices=OPCIONES_ROLES,
    )

    email = forms.EmailField(label="Correo electronico")

    class Meta:

        model = User

        fields = (
            "first_name",
            "last_name",
            "email",
            "role",
            "is_active",
        )

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        grupos = list(
            self.instance.groups.filter(
                name__in=ROLES
            ).values_list("name", flat=True)
        )

        if len(grupos) == 1:
            self.fields["role"].initial = grupos[0]

    def clean_email(self):

        correo = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(
            email__iexact=correo
        ).exclude(pk=self.instance.pk).exists():

            raise forms.ValidationError(
                "Este correo pertenece a otra cuenta."
            )

        return correo


class PerfilForm(forms.Form):

    nombres = forms.CharField(
        max_length=150,
        required=False,
    )

    apellidos = forms.CharField(
        max_length=150,
        required=False,
    )

    telefono = forms.CharField(
        max_length=15,
        required=False,
    )