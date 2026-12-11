import random

from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User, Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from tutoria import models as m


class Command(BaseCommand):

    help = "Genera datos ficticios equilibrados para el CRM"

    def add_arguments(self, parser):

        parser.add_argument(
            "--simular",
            action="store_true"
        )

    @transaction.atomic
    def handle(self, *args, **options):

        if not settings.DEBUG:

            raise CommandError(
                "Ejecute este comando solamente en desarrollo."
            )

        if m.Estudiante.objects.filter(
            email__endswith="@dashboard-demo.invalid"
        ).exists():

            raise CommandError(
                "Los datos de esta demostracion ya existen."
            )

        hoy = timezone.localdate()

        def crear(modelo, **datos):

            registro = modelo(**datos)

            registro.full_clean()

            registro.save()

            return registro

        nombres = [
            "Alejandro", "Carlos", "Diego",
            "Luis", "Miguel", "Daniel",
            "Sebastian", "Adrian", "Jorge",
            "Andres", "Gabriel", "Fernando",
            "Valeria", "Camila", "Luciana",
            "Daniela", "Andrea", "Mariana",
            "Gabriela", "Sofia", "Natalia",
            "Paola", "Isabel", "Diana"
        ]

        apellidos = [
            "Ramirez", "Torres", "Flores",
            "Vargas", "Mendoza", "Rojas",
            "Castillo", "Salazar", "Morales",
            "Fernandez", "Quispe", "Garcia",
            "Lopez", "Sanchez", "Cruz",
            "Romero", "Reyes", "Diaz"
        ]

        programas = [
            "DSI", "ADM", "CON", "ENF"
        ]

        tipos_riesgo = [
            "ACADEMICO",
            "ECONOMICO",
            "FAMILIAR",
            "SOCIOEMOCIONAL"
        ]

        grupo_tutor = Group.objects.get(
            name="Tutor_Docente"
        )

        grupo_bienestar = Group.objects.get(
            name="Bienestar_Estudiantil"
        )

        tutores = []
        alumnos = []
        casos = []

        # CREACION DE TUTORES

        for i in range(1, 4):

            usuario = User.objects.create_user(

                username=f"dashboard_tutor_{i:02d}",

                first_name=random.choice(nombres),

                last_name=random.choice(apellidos),

                email=f"tutor{i}@dashboard-demo.invalid"

            )

            usuario.groups.add(grupo_tutor)

            perfil, _ = m.PerfilTutor.objects.get_or_create(
                usuario=usuario
            )

            perfil.codigo_docente = f"DEMO-T{i:03d}"

            perfil.especialidad = random.choice([
                "Orientacion academica",
                "Tutoria estudiantil",
                "Desarrollo profesional"
            ])

            perfil.telefono_institucional = "900000000"

            perfil.save()

            tutores.append(usuario)

        # PERSONAL DE BIENESTAR

        bienestar = User.objects.create_user(

            username="dashboard_bienestar",

            first_name="Personal",

            last_name="Bienestar Demo",

            email="bienestar@dashboard-demo.invalid"

        )

        bienestar.groups.add(grupo_bienestar)

        # ESTADOS EQUILIBRADOS DE LOS CASOS

        estados = (

            ["ABIERTO"] * 4 +

            ["SEGUIMIENTO"] * 5 +

            ["DERIVADO"] * 6 +

            ["CERRADO"] * 9

        )

        random.shuffle(estados)

        # CRITERIOS DE RIESGO EXISTENTES

        criterios = {

            criterio.tipo: criterio

            for criterio in m.CriterioRiesgo.objects.filter(
                activo=True
            )

        }

        rangos = {
            "BAJO": 0,
            "MEDIO": 1,
            "ALTO": 2
        }

        total_sesiones = 0

        # ESTUDIANTES Y REGISTROS RELACIONADOS

        for i in range(24):

            tutor = tutores[i % len(tutores)]

            estado = estados[i]

            dni = f"00009{i:03d}"

            if m.Estudiante.objects.filter(
                dni=dni
            ).exists():

                raise CommandError(
                    f"El DNI ficticio {dni} ya existe."
                )

            tipo = random.choice(tipos_riesgo)

            promedio = random.randint(8, 19)

            criterio = criterios.get(tipo)

            if criterio:

                if promedio <= criterio.maximo_promedio_alto:

                    nivel = "ALTO"

                elif promedio <= criterio.maximo_promedio_medio:

                    nivel = "MEDIO"

                else:

                    nivel = "BAJO"

                nivel = max(
                    nivel,
                    criterio.nivel_base,
                    key=rangos.get
                )

            else:

                nivel = (

                    "ALTO" if promedio <= 10 else

                    "MEDIO" if promedio <= 13 else

                    "BAJO"

                )

            estudiante = crear(

                m.Estudiante,

                nombre=nombres[i],

                apellido=(
                    random.choice(apellidos) + " " +
                    random.choice(apellidos)
                ),

                dni=dni,

                email=f"alumno{i+1}@dashboard-demo.invalid",

                telefono="900000000",

                programa_estudios=random.choice(programas),

                ciclo=random.randint(1, 6),

                condicion=(
                    "EN_RIESGO"
                    if nivel == "ALTO" and estado != "CERRADO"
                    else "REGULAR"
                )

            )

            alumnos.append(estudiante)

            # ASIGNACION TUTORIAL

            crear(

                m.AsignacionTutoria,

                estudiante=estudiante,

                tutor=tutor.perfil_tutor,

                fecha_inicio=hoy - timedelta(
                    days=random.randint(50, 120)
                ),

                observaciones="Asignacion ficticia de demostracion"

            )

            # CARACTERIZACION

            crear(

                m.Caracterizacion,

                estudiante=estudiante,

                necesidades_academicas=random.choice([

                    "Reforzamiento academico",

                    "Organizacion del tiempo",

                    "Orientacion para evaluaciones",

                    "Mejora de habitos de estudio"

                ]),

                condiciones_estudio="Informacion ficticia de prueba",

                recursos_apoyo="Acompanamiento del tutor docente"

            )

            # FACTORES DE RIESGO

            crear(

                m.FactorRiesgo,

                estudiante=estudiante,

                tipo=tipo,

                descripcion="Factor ficticio para demostracion",

                activo=estado != "CERRADO",

                fecha=hoy - timedelta(days=40)

            )

            # CASOS DE SEGUIMIENTO

            caso = crear(

                m.CasoSeguimiento,

                estudiante=estudiante,

                responsable=tutor,

                titulo=f"DEMO Dashboard - Caso {i+1:03d}",

                tipo_riesgo=tipo,

                nivel_riesgo=nivel,

                estado=estado,

                promedio_ponderado=promedio,

                fecha_apertura=hoy - timedelta(days=35)

            )

            casos.append(caso)

            # SESIONES INDIVIDUALES

            sesiones = []

            for j in range(random.randint(1, 2)):

                sesion = crear(

                    m.SesionTutoria,

                    caso=caso,

                    tutor=tutor,

                    motivo_sesion=random.choice([

                        "Orientacion academica",

                        "Seguimiento estudiantil",

                        "Habitos de estudio",

                        "Evaluacion del progreso",

                        "Organizacion de actividades"

                    ]),

                    acuerdos="Acuerdos ficticios de demostracion",

                    modalidad=random.choice([
                        "PRESENCIAL",
                        "VIRTUAL"
                    ]),

                    duracion_minutos=random.choice([
                        20, 30, 45, 60
                    ])

                )

                sesiones.append(sesion)

                total_sesiones += 1

            # PLAN DE ACOMPANAMIENTO

            plan = crear(

                m.PlanAcompanamiento,

                caso=caso,

                objetivo="Mejorar el desempeno y seguimiento academico",

                inicio=hoy - timedelta(days=30),

                fin=(
                    hoy if estado == "CERRADO"
                    else hoy + timedelta(days=30)
                )

            )

            crear(

                m.AccionPlan,

                plan=plan,

                accion="Evaluar el progreso del estudiante",

                responsable=tutor,

                fecha_limite=(
                    hoy if estado == "CERRADO"
                    else hoy + timedelta(days=10)
                ),

                cumplida=estado == "CERRADO"

            )

            # COMPROMISOS

            estado_compromiso = (

                "CUMPLIDO"

                if estado == "CERRADO"

                else random.choice([
                    "PENDIENTE",
                    "PENDIENTE",
                    "CUMPLIDO",
                    "INCUMPLIDO"
                ])

            )

            compromiso = crear(

                m.Compromiso,

                caso=caso,

                descripcion=random.choice([

                    "Cumplir las actividades academicas",

                    "Mejorar la asistencia a clases",

                    "Asistir a las sesiones de orientacion",

                    "Organizar un horario de estudio"

                ]),

                fecha_limite=(
                    hoy - timedelta(days=3)
                    if estado_compromiso != "PENDIENTE"
                    else hoy + timedelta(days=random.randint(-3, 15))
                ),

                estado=estado_compromiso

            )

            # SEGUIMIENTO DE COMPROMISOS

            crear(

                m.Seguimiento,

                compromiso=compromiso,

                avance="Evaluacion ficticia del compromiso",

                estado=estado_compromiso,

                autor=tutor

            )

            # DERIVACIONES

            if estado == "DERIVADO":

                derivacion = crear(

                    m.Derivacion,

                    caso=caso,

                    servicio=random.choice([

                        "Bienestar estudiantil",

                        "Orientacion psicologica",

                        "Apoyo academico",

                        "Asistencia social"

                    ]),

                    responsable=bienestar,

                    motivo="Derivacion ficticia de demostracion",

                    estado=random.choice([
                        "PENDIENTE",
                        "EN_ATENCION"
                    ])

                )

                crear(

                    m.SeguimientoDerivacion,

                    derivacion=derivacion,

                    estado=derivacion.estado,

                    resultado_autorizado="Seguimiento de prueba",

                    autor=bienestar

                )

            # CIERRE DE CASOS

            if estado == "CERRADO":

                crear(

                    m.CierreCaso,

                    caso=caso,

                    resultado="Proceso tutorial finalizado",

                    motivo="Cierre de caso ficticio",

                    autor=tutor

                )

            # ENCUESTAS DE SATISFACCION

            crear(

                m.Satisfaccion,

                estudiante=estudiante,

                sesion=sesiones[-1],

                puntuacion=random.choices(
                    [1, 2, 3, 4, 5],
                    weights=[2, 3, 15, 35, 45]
                )[0],

                comentario="Encuesta ficticia de demostracion"

            )

            # ALERTAS

            if nivel == "ALTO" and estado != "CERRADO":

                crear(

                    m.Alerta,

                    estudiante=estudiante,

                    motivo="Factor de riesgo alto de demostracion",

                    atendida=False

                )

        # PERMANENCIA ESTUDIANTIL

        cerrados = [

            caso.estudiante_id

            for caso in casos

            if caso.estado == "CERRADO"

        ]

        retiros = random.sample(cerrados, 3)

        disponibles = [

            alumno.pk

            for alumno in alumnos

            if alumno.pk not in retiros

        ]

        reincorporados = random.sample(disponibles, 3)

        for alumno in alumnos:

            if alumno.pk in retiros:

                permanencia = "RETIRO"

            elif alumno.pk in reincorporados:

                permanencia = "REINCORPORACION"

            else:

                permanencia = "CONTINUIDAD"

            crear(

                m.Permanencia,

                estudiante=alumno,

                estado=permanencia,

                fecha=hoy,

                motivo="Registro ficticio de demostracion"

            )

        # RESULTADO

        self.stdout.write(
            self.style.SUCCESS(
                "DATOS DE DEMOSTRACION GENERADOS"
            )
        )

        self.stdout.write("Estudiantes: 24")
        self.stdout.write("Tutores: 3")
        self.stdout.write("Asignaciones: 24")
        self.stdout.write("Casos activos: 15")
        self.stdout.write("Casos derivados: 6")
        self.stdout.write("Casos cerrados: 9")
        self.stdout.write(f"Sesiones: {total_sesiones}")
        self.stdout.write("Encuestas: 24")
        self.stdout.write("Permanencia del lote: 87.5%")

        if options["simular"]:

            transaction.set_rollback(True)

            self.stdout.write(
                "SIMULACION: No se guardaron los registros."
            )

