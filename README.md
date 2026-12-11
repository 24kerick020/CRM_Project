# CRM Tutoría y Acompañamiento Estudiantil

## 1. Descripción del proyecto

Sistema web institucional desarrollado para gestionar
la tutoría y el acompañamiento estudiantil del
IES Público Chancay.

El sistema permite registrar estudiantes, casos de
seguimiento, factores de riesgo, sesiones de tutoría
y perfiles de usuarios mediante una arquitectura
basada en Python, Django y SQLite.

## 2. Información académica

- Institución: IES Público Chancay.
- Programa: Desarrollo de Sistemas de Información.
- Ciclo: VI.
- Año: 2026.
- Proyecto: CRM Tutoría y Acompañamiento Estudiantil.

## 3. Integrantes

| Nombres y apellidos | Código estudiantil |
|---|---|
| Erick Sebastian Caceres Caveduque | 0000001 |
| Marco Antonio Zamudio Mota | 0000002 |

## 4. Objetivo general

Desarrollar un sistema web CRM para gestionar el
acompañamiento personalizado de los estudiantes,
identificar factores de riesgo y realizar el
seguimiento de las intervenciones tutoriales.

## 5. Tecnologías utilizadas

- Visual Studio Code.
- Python.
- Django.
- SQLite.
- Django ORM.
- Django Authentication.
- Django Admin.
- Faker.
- Git y GitHub.

Dependencias incorporadas para futuras funcionalidades:

- Django REST Framework.
- Simple JWT.
- ReportLab.
- OpenPyXL.
- QRCode.
- Python Decouple.
- Pillow.

## 6. Arquitectura del sistema

El proyecto utiliza la arquitectura MVT
(Model - View - Template) de Django.

## 7. Diagrama entidad-relación

```mermaid
erDiagram
    ESTUDIANTE ||--o{ CASO_SEGUIMIENTO : registra
    CASO_SEGUIMIENTO ||--o{ SESION_TUTORIA : contiene
    USER ||--o{ SESION_TUTORIA : realiza
    USER ||--|| PERFIL_TUTOR : posee
```

## 8. Matriz de roles y permisos

C = Crear
R = Consultar
U = Actualizar
D = Eliminar

| Entidad | Responsable | Tutor docente | Coordinador |
|---|---|---|---|
| Estudiante | CRU | R | CRUD |
| CasoSeguimiento | CRU | R | CRUD |
| SesionTutoria | Sin acceso | CRUD | CRUD |
| PerfilTutor | Sin acceso | Sin acceso | CRUD |

Esta matriz corresponde a los permisos iniciales
implementados en la evaluación parcial.

El proyecto final incorporará también los roles de
Administrador, Estudiante y Bienestar Estudiantil,
además de restricciones por expediente.

## 9. Instalación local

### Clonar el repositorio

    git clone URL_DEL_REPOSITORIO
    cd CRM_Tutoria_Estudiantil

### Crear el entorno virtual

    py -m venv tutor_crm_env

### Activar el entorno virtual en Windows

    .\tutor_crm_env\Scripts\Activate.ps1

### Instalar dependencias

    python -m pip install -r requirements.txt

### Ejecutar migraciones

    python manage.py migrate

### Crear un superusuario

    python manage.py createsuperuser

### Configurar roles y usuarios de prueba

    python manage.py setup_tutor_roles

### Generar datos ficticios

    python manage.py seed_tutor_data

Ejecutar la siembra únicamente en una base de datos
de pruebas recién preparada para evitar duplicados.

### Verificar el backend

    python verify_backend.py

### Comprobar Django

    python manage.py check

### Iniciar el servidor

    python manage.py runserver

## 10. Acceso al sistema

Panel de administración:

http://127.0.0.1:8000/admin/

## 11. Datos de prueba

El verificador comprueba como mínimo:

- 10 estudiantes.
- 15 casos de seguimiento.
- 20 sesiones de tutoría.
- 3 grupos RBAC iniciales.
- Usuarios de prueba por grupo.
- Perfiles relacionados uno a uno con los usuarios.

## 12. Seguridad

- Autenticación mediante Django.
- Grupos y permisos RBAC.
- Contraseñas almacenadas mediante hash.
- Perfiles automáticos mediante Signals.
- Exclusión de archivos privados mediante .gitignore.

## 13. Estado del proyecto

Primera etapa: infraestructura y backend inicial.

Las interfaces personalizadas, los seis roles
definitivos, los módulos de acompañamiento, el
dashboard, los reportes y la API REST serán
implementados en las siguientes etapas.

La base de datos elegida para el desarrollo es SQLite.
Su sustitución por MySQL en la entrega final dependerá
de las indicaciones del docente.