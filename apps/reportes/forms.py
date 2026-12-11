from django import forms

from tutoria.models import CasoSeguimiento


class ReporteCasosForm(forms.Form):

    estado = forms.ChoiceField(

        label="Estado del caso",

        required=False,

        choices=[
            ("", "Todos los estados"),
            *CasoSeguimiento._meta.get_field("estado").choices
        ]

    )

    nivel = forms.ChoiceField(

        label="Nivel de riesgo",

        required=False,

        choices=[
            ("", "Todos los niveles"),
            *CasoSeguimiento.NivelRiesgo.choices
        ]

    )

    desde = forms.DateField(

        label="Fecha inicial",

        required=False,

        widget=forms.DateInput(
            attrs={"type": "date"}
        )

    )

    hasta = forms.DateField(

        label="Fecha final",

        required=False,

        widget=forms.DateInput(
            attrs={"type": "date"}
        )

    )

    def clean(self):

        datos = super().clean()

        desde = datos.get("desde")

        hasta = datos.get("hasta")

        if desde and hasta and desde > hasta:

            raise forms.ValidationError(
                "La fecha final debe ser posterior "
                "o igual a la fecha inicial."
            )

        return datos