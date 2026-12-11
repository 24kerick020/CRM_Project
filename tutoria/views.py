from .filtros import aplicar_filtros
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction, IntegrityError
from django.db.models import Q, Avg
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.http import Http404

from . import models as m
from .access import allowed, scope, manager, roles, estudiantes
from .access import TUTOR, STUDENT
from .forms import make_form, TutorForm, PerfilTutorForm, AccountForm
from .modules import MODULES


def context(request, **extra):

    usuario = request.user

    return {
        "menu": [
            (slug, titulo)
            for slug, (titulo, modelo, campos, columnas)
            in MODULES.items()
            if allowed(usuario, modelo, "view")
        ],
        "puede_tutores": allowed(usuario, m.PerfilTutor, "view"),
        "puede_cuentas": usuario.is_superuser,
        **extra
    }


def permission(usuario, modelo, accion):
    if not allowed(usuario, modelo, accion):
        raise PermissionDenied


def audit(usuario, objeto, accion):

    m.Historial.objects.create(
        usuario=usuario,
        entidad=objeto._meta.model_name,
        registro=objeto.pk,
        accion=accion
    )


def display(objeto, campo):

    metodo = getattr(objeto, f"get_{campo}_display", None)

    if metodo:
        return metodo()

    valor = getattr(objeto, campo)

    if hasattr(valor, "all"):
        return ", ".join(str(x) for x in valor.all())

    if isinstance(valor, bool):
        return "Sí" if valor else "No"

    return valor if valor is not None else "-"


def entry(slug):
    if slug not in MODULES:
        raise Http404

    return MODULES[slug]


# LISTADOS GENERALES

@login_required
def listado(request, slug):

    titulo, modelo, campos, columnas = entry(slug)

    usuario = request.user

    permission(usuario, modelo, "view")

    registros = scope(usuario, modelo).order_by("-pk")
    registros, filtros = aplicar_filtros(
        registros, modelo, request.GET
    )

    parametros = request.GET.copy()
    parametros.pop("page", None)

    buscar = request.GET.get("q", "").strip()[:100]

    if buscar:

        consulta = Q(pk__in=[])

        for campo in modelo._meta.fields:
            if campo.get_internal_type() in ("CharField", "TextField"):
                if campo.name in columnas.split():
                    consulta |= Q(**{
                        campo.name + "__icontains": buscar
                    })

        if buscar.isdigit():
            consulta |= Q(pk=int(buscar))

        registros = registros.filter(consulta)

    pagina = Paginator(registros, 15).get_page(
        request.GET.get("page")
    )

    filas = []

    for objeto in pagina:

        editar = bool(
            campos and allowed(usuario, modelo, "change")
        )

        if modelo is m.CasoSeguimiento and objeto.estado == "CERRADO":
            editar = False

        if modelo is m.AsignacionTutoria and objeto.fecha_fin:
            editar = False

        filas.append({
            "pk": objeto.pk,
            "values": [
                display(objeto, campo)
                for campo in columnas.split()
            ],
            "editar": editar,
            "historial": modelo is m.CasoSeguimiento
        })

    etiquetas = [
        str(modelo._meta.get_field(c).verbose_name)
        .replace("_", " ").capitalize()
        for c in columnas.split()
    ]

    return render(
        request,
        "tutoria/listado.html",
        context(
            request,
            titulo=titulo,
            slug=slug,
            columnas=etiquetas,
            filas=filas,
            pagina=pagina,
            q=buscar,
            filtros=filtros,
            filtro_query=parametros.urlencode(),
            crear=bool(
                campos and allowed(usuario, modelo, "add")
            )
        )
    )


# CONSULTA DE REGISTROS

@login_required
def detalle(request, slug, pk):

    titulo, modelo, campos, columnas = entry(slug)

    permission(request.user, modelo, "view")

    objeto = get_object_or_404(
        scope(request.user, modelo),
        pk=pk
    )

    nombres = list(dict.fromkeys(
        campos.split() + columnas.split()
    ))

    datos = [
        (
            str(modelo._meta.get_field(c).verbose_name).capitalize(),
            display(objeto, c)
        )
        for c in nombres
    ]

    return render(
        request,
        "tutoria/detalle.html",
        context(
            request,
            titulo=titulo,
            slug=slug,
            datos=datos
        )
    )


# REGISTRO Y ACTUALIZACION

@login_required
def editar(request, slug, pk=None):

    titulo, modelo, campos, columnas = entry(slug)
    usuario = request.user

    if not campos:
        raise PermissionDenied

    # PROTECCION HISTORIAL CRM

    if pk and modelo in (
        m.Seguimiento,
        m.SeguimientoDerivacion,
        m.CierreCaso,
        m.Historial,
        m.Permanencia,
        m.Satisfaccion,
    ):
        raise PermissionDenied


    permission(
        usuario,
        modelo,
        "change" if pk else "add"
    )

    objeto = (
        get_object_or_404(scope(usuario, modelo), pk=pk)
        if pk else None
    )

    formulario = make_form(
        modelo,
        campos,
        usuario,
        request.POST if request.method == "POST" else None,
        objeto
    )

    if request.method == "POST" and formulario.is_valid():

        try:

            with transaction.atomic():

                item = formulario.save(commit=False)

                if modelo in (
                    m.Seguimiento,
                    m.SeguimientoDerivacion,
                    m.CierreCaso
                ):
                    item.autor = usuario

                # RF-TU06: CLASIFICACION

                if modelo is m.CasoSeguimiento:

                    criterio = m.CriterioRiesgo.objects.get(
                        tipo=item.tipo_riesgo,
                        activo=True
                    )

                    if item.promedio_ponderado <= criterio.maximo_promedio_alto:
                        nivel = "ALTO"

                    elif item.promedio_ponderado <= criterio.maximo_promedio_medio:
                        nivel = "MEDIO"

                    else:
                        nivel = "BAJO"

                    rangos = {
                        "BAJO": 0,
                        "MEDIO": 1,
                        "ALTO": 2
                    }

                    item.nivel_riesgo = max(
                        (nivel, criterio.nivel_base),
                        key=rangos.get
                    )

                    if not item.fecha_apertura:
                        item.fecha_apertura = timezone.localdate()

                item.save()
                formulario.save_m2m()

                audit(
                    usuario,
                    item,
                    "ACTUALIZAR" if pk else "CREAR"
                )

                # RF-TU14: ACTUALIZAR COMPROMISO

                if modelo is m.Seguimiento:

                    compromiso = item.compromiso
                    compromiso.estado = item.estado
                    compromiso.save(update_fields=["estado"])

                    audit(usuario, compromiso, "SEGUIMIENTO")

                    caso = compromiso.caso

                    if caso.estado == "ABIERTO":
                        caso.estado = "SEGUIMIENTO"
                        caso.save(update_fields=["estado"])
                        audit(usuario, caso, "SEGUIMIENTO")

                # RF-TU15: DERIVAR

                elif modelo is m.Derivacion:

                    caso = item.caso
                    caso.estado = "DERIVADO"
                    caso.save(update_fields=["estado"])

                    audit(usuario, caso, "DERIVAR")

                # RF-TU16: SEGUIMIENTO DE DERIVACIONES

                elif modelo is m.SeguimientoDerivacion:

                    derivacion = item.derivacion
                    derivacion.estado = item.estado
                    derivacion.save(update_fields=["estado"])

                    audit(usuario, derivacion, "SEGUIMIENTO")

                # RF-TU19: CERRAR CASO

                elif modelo is m.CierreCaso:

                    caso = item.caso
                    caso.estado = "CERRADO"
                    caso.save(update_fields=["estado"])

                    audit(usuario, caso, "CERRAR")

        except IntegrityError:

            formulario.add_error(
                None,
                "Conflicto de datos. Compruebe duplicados y relaciones."
            )

        except m.CriterioRiesgo.DoesNotExist:

            formulario.add_error(
                None,
                "No existe un criterio de riesgo activo."
            )

        else:

            messages.success(
                request,
                "Registro guardado correctamente."
            )

            return redirect("modulo", slug=slug)

    return render(
        request,
        "tutoria/formulario.html",
        context(
            request,
            titulo=("Editar " if pk else "Registrar ") + titulo,
            form=formulario,
            volver=reverse("modulo", args=[slug])
        )
    )


# RF-TU02: TUTORES

@login_required
def lista_tutores(request):

    usuario = request.user
    permission(usuario, m.PerfilTutor, "view")

    buscar = request.GET.get("q", "")[:100]

    registros = scope(
        usuario,
        m.PerfilTutor
    ).select_related(
        "usuario"
    ).order_by("usuario__username")

    if buscar:

        registros = registros.filter(
            Q(codigo_docente__icontains=buscar) |
            Q(usuario__first_name__icontains=buscar) |
            Q(usuario__last_name__icontains=buscar) |
            Q(especialidad__icontains=buscar)
        )

    pagina = Paginator(registros, 15).get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "tutoria/tutores.html",
        context(
            request,
            titulo="Gestión de tutores",
            pagina=pagina,
            q=buscar,
            crear=allowed(
                usuario, m.PerfilTutor, "add"
            ) and manager(usuario),
            editar_tutores=allowed(
                usuario, m.PerfilTutor, "change"
            ) and manager(usuario)
        )
    )


@login_required
def tutor_form(request, pk=None):

    usuario = request.user

    permission(
        usuario,
        m.PerfilTutor,
        "change" if pk else "add"
    )

    if not manager(usuario):
        raise PermissionDenied

    perfil = (
        get_object_or_404(scope(usuario, m.PerfilTutor), pk=pk)
        if pk else None
    )

    data = request.POST if request.method == "POST" else None

    if pk:
        formulario = PerfilTutorForm(data, instance=perfil)
    else:
        formulario = TutorForm(data)

    if request.method == "POST" and formulario.is_valid():

        with transaction.atomic():

            if pk:

                perfil = formulario.save()

            else:

                cuenta = formulario.save()

                cuenta.groups.add(
                    Group.objects.get(name=TUTOR)
                )

                perfil, _ = m.PerfilTutor.objects.get_or_create(
                    usuario=cuenta
                )

                for campo in (
                    "codigo_docente",
                    "especialidad",
                    "telefono_institucional"
                ):
                    setattr(
                        perfil,
                        campo,
                        formulario.cleaned_data[campo]
                    )

                perfil.save()

            audit(
                usuario,
                perfil,
                "ACTUALIZAR" if pk else "CREAR"
            )

        messages.success(request, "Tutor guardado correctamente.")

        return redirect("lista_tutores")

    return render(
        request,
        "tutoria/formulario.html",
        context(
            request,
            titulo="Editar tutor" if pk else "Registrar tutor",
            form=formulario,
            volver=reverse("lista_tutores")
        )
    )


# CUENTAS INSTITUCIONALES

@login_required
def crear_cuenta(request):

    if not request.user.is_superuser:
        raise PermissionDenied

    formulario = AccountForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and formulario.is_valid():

        with transaction.atomic():

            usuario = formulario.save()

            usuario.groups.add(
                Group.objects.get(
                    name=formulario.cleaned_data["role"]
                )
            )

        messages.success(
            request,
            "Cuenta creada. Si es estudiante, vincúlela desde su expediente."
        )

        return redirect("inicio")

    return render(
        request,
        "tutoria/formulario.html",
        context(
            request,
            titulo="Crear cuenta institucional",
            form=formulario,
            volver=reverse("inicio")
        )
    )


# RF-TU18: HISTORIAL DEL CASO

@login_required
def historial_caso(request, pk):

    usuario = request.user

    permission(usuario, m.CasoSeguimiento, "view")

    caso = get_object_or_404(
        scope(usuario, m.CasoSeguimiento),
        pk=pk
    )

    secciones = []

    configuracion = [

        (
            "Sesiones individuales",
            m.SesionTutoria,
            {"caso": caso},
            "fecha_sesion motivo_sesion acuerdos"
        ),

        (
            "Planes",
            m.PlanAcompanamiento,
            {"caso": caso},
            "objetivo inicio fin"
        ),

        (
            "Acciones del plan",
            m.AccionPlan,
            {"plan__caso": caso},
            "accion responsable fecha_limite cumplida"
        ),

        (
            "Compromisos",
            m.Compromiso,
            {"caso": caso},
            "descripcion estado fecha_limite"
        ),

        (
            "Seguimientos",
            m.Seguimiento,
            {"compromiso__caso": caso},
            "fecha avance estado"
        ),

        (
            "Derivaciones",
            m.Derivacion,
            {"caso": caso},
            "servicio fecha estado"
        ),

        (
            "Seguimiento de derivaciones",
            m.SeguimientoDerivacion,
            {"derivacion__caso": caso},
            "fecha estado resultado_autorizado"
        ),

        (
            "Cierre",
            m.CierreCaso,
            {"caso": caso},
            "fecha resultado motivo"
        )
    ]

    for titulo, modelo, filtros, campos in configuracion:

        if allowed(usuario, modelo, "view"):

            registros = scope(
                usuario, modelo
            ).filter(**filtros).order_by("-pk")

            filas = [
                [display(objeto, c) for c in campos.split()]
                for objeto in registros
            ]

            secciones.append((titulo, filas))

    return render(
        request,
        "tutoria/historial.html",
        context(
            request,
            titulo=f"Historial: {caso.titulo}",
            secciones=secciones
        )
    )


# RF-TU17: ALERTAS Y PENDIENTES

def pendientes(usuario):

    hoy = timezone.localdate()
    filas = []

    if allowed(usuario, m.Compromiso, "view"):

        compromisos = scope(
            usuario, m.Compromiso
        ).filter(
            estado="PENDIENTE",
            fecha_limite__lte=hoy
        )

        for compromiso in compromisos:

            filas.append((
                compromiso.caso.estudiante_id,
                f"Compromiso pendiente #{compromiso.pk}",
                f"compromiso:{compromiso.pk}"
            ))

    if allowed(usuario, m.FactorRiesgo, "view"):

        factores = scope(
            usuario, m.FactorRiesgo
        ).filter(activo=True)

        for factor in factores:

            filas.append((
                factor.estudiante_id,
                f"Factor de riesgo activo #{factor.pk}",
                f"factor:{factor.pk}"
            ))

    return filas


@login_required
@require_POST
def actualizar_alertas(request):

    usuario = request.user

    permission(usuario, m.Alerta, "add")

    with transaction.atomic():

        for estudiante_id, motivo, clave in pendientes(usuario):

            alerta, creada = m.Alerta.objects.get_or_create(
                clave=clave,
                defaults={
                    "estudiante_id": estudiante_id,
                    "motivo": motivo
                }
            )

            if creada:
                audit(usuario, alerta, "CREAR")

    messages.success(
        request,
        "Alertas actualizadas sin duplicados."
    )

    return redirect("modulo", slug="alertas")


# DASHBOARD INSTITUCIONAL

@login_required
def inicio(request):

    usuario = request.user

    personal = manager(usuario) or TUTOR in roles(usuario)

    tarjetas = []

    if personal:

        alumnos = estudiantes(usuario)
        casos = scope(usuario, m.CasoSeguimiento)

        asignados = alumnos.filter(

            Q(
                asignaciones_tutoria__fecha_fin__isnull=True,
                asignaciones_tutoria__isnull=False
            ) |

            Q(
                grupos_tutoria__asignaciones__fecha_fin__isnull=True,
                grupos_tutoria__asignaciones__isnull=False
            )

        ).distinct().count()

        tarjetas = [

            ("Estudiantes asignados", asignados),

            (
                "Tutorías",
                scope(usuario, m.SesionTutoria).count() +
                scope(usuario, m.SesionGrupal).count()
            ),

            (
                "Casos activos",
                casos.exclude(estado="CERRADO").count()
            ),

            (
                "Casos derivados",
                casos.filter(estado="DERIVADO").count()
            ),

            (
                "Casos cerrados",
                casos.filter(estado="CERRADO").count()
            ),

            (
                "Estudiantes en riesgo alto",
                casos.filter(
                    nivel_riesgo="ALTO"
                ).exclude(
                    estado="CERRADO"
                ).values("estudiante").distinct().count()
            ),

            (
                "Compromisos pendientes",
                scope(usuario, m.Compromiso).filter(
                    estado="PENDIENTE"
                ).count()
            )
        ]

        if manager(usuario):

            promedio = m.Satisfaccion.objects.aggregate(
                promedio=Avg("puntuacion")
            )["promedio"]

            tarjetas.append((
                "Satisfacción media / 5",
                f"{promedio:.1f}" if promedio is not None else "Sin datos"
            ))

            estados = {}

            for sid, estado in m.Permanencia.objects.order_by(
                "fecha", "pk"
            ).values_list("estudiante_id", "estado"):

                estados[sid] = estado

            if estados:

                continuan = sum(
                    estado != "RETIRO"
                    for estado in estados.values()
                )

                porcentaje = 100 * continuan / len(estados)

                tarjetas.append((
                    "Permanencia entre evaluados",
                    f"{porcentaje:.1f}%"
                ))

            else:

                tarjetas.append(("Permanencia", "Sin datos"))

        else:

            tarjetas.extend([
                ("Satisfacción", "Solo coordinación"),
                ("Permanencia", "Solo coordinación")
            ])

    elif STUDENT in roles(usuario):

        tarjetas = [
            (
                "Mis solicitudes",
                scope(usuario, m.SolicitudTutoria).count()
            ),
            (
                "Mis citas",
                scope(usuario, m.CitaTutoria).count()
            )
        ]

    else:

        tarjetas = [
            (
                "Derivaciones asignadas",
                scope(usuario, m.Derivacion).count()
            )
        ]

    return render(
        request,
        "tutoria/dashboard.html",
        context(
            request,
            titulo="Panel principal",
            cards=tarjetas,
            pendientes=pendientes(usuario) if personal else [],
            puede_alertas=allowed(usuario, m.Alerta, "add")
        )
    )
