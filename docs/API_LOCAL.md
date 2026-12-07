# API local de alumnos y matrículas

Documento interno de mantenimiento. Base: `http://127.0.0.1:8010`; pantallas en `/`. Los contratos de alumnos, cursos y matrículas se conservan. El encabezado `X-INUDI-Instancia` y el campo `instancia` de los logs permiten comprobar réplicas; no contienen datos del alumno. El resumen JSON está en `/api/v1`. Se deshabilitan `/docs`, `/redoc` y `/openapi.json` para evitar publicar metadatos y versiones en el producto. Entorno con datos ficticios y sin autenticación. Ver [Pantallas](INTERFAZ_LOCAL.md), [Kubernetes local](KUBERNETES_LOCAL.md) y [Normas de presentación](NORMAS_PRESENTACION.md).

## Operaciones

| Método | Ruta | Función |
| --- | --- | --- |
| GET | `/api/v1/cursos` | Consultar cursos existentes. |
| POST | `/api/v1/alumnos` | Crear alumno con nombres, apellidos y correo. |
| GET | `/api/v1/alumnos` | Listar alumnos; búsqueda por nombre/correo y paginación. |
| GET | `/api/v1/alumnos/{id}` | Consultar un alumno. |
| POST | `/api/v1/matriculas` | Registrar un alumno en un curso. |
| GET | `/api/v1/matriculas` | Listar y filtrar matrículas. |
| GET | `/api/v1/matriculas/{id}` | Consultar una matrícula. |
| GET | `/api/v1/reportes` | Consultar el último corte de resultados analíticos publicado. |

## Crear alumno

Enviar `POST /api/v1/alumnos` con un cuerpo JSON como este, usando datos ficticios:

```json
{
  "nombres": "Sofía",
  "apellidos": "Quispe Rojas",
  "email": "sofia.alumno.demo@example.com"
}
```

La respuesta HTTP 201 incluye `id`, nombres, apellidos, correo normalizado, `fecha_registro` y `activo`. Conservar el ID devuelto para matricular. Repetir el mismo correo devuelve HTTP 409; no crea otro alumno.

Los nombres se recortan y se unifican los espacios consecutivos. El correo se valida con `EmailStr`/`email-validator`, se recorta y se guarda en minúsculas. No se envían correos. Los nombres no son identificadores únicos: dos personas pueden tener el mismo nombre.

La identidad del alumno en este prototipo es su correo normalizado. Todavía no se modelan DNI, cambios de correo, fusiones de personas o registros de producción.

## Registrar matrícula

Consultar primero `/api/v1/cursos`. En `POST /api/v1/matriculas`, enviar `alumno_id` y `curso_id` como enteros positivos usando los IDs reales de las respuestas anteriores.

```json
{
  "alumno_id": 1,
  "curso_id": 1
}
```

Los números son solo un ejemplo: reemplazarlos por los IDs del alumno recién creado y del curso elegido. Los datos de prueba ya pueden incluir una matrícula para el par `1, 1`.

HTTP 201 devuelve ID, alumno, curso, fecha UTC, estado `ACTIVA` y datos descriptivos para consultar el registro. Un segundo intento para el mismo alumno y curso devuelve HTTP 409. Un alumno puede matricularse en varios cursos y varios alumnos pueden matricularse en el mismo curso.

## Consultas

- Alumnos: `buscar`, `limite` (1 a 100, por defecto 50) y `desplazamiento` (desde 0).
- Matrículas: `alumno_id`, `curso_id`, `estado=ACTIVA`, `desde=AAAA-MM-DD`, `hasta=AAAA-MM-DD`, `limite` y `desplazamiento`.
- Las listas se ordenan por ID descendente. Los filtros de fecha comprenden días completos en UTC, incluyendo ambos extremos.
- Los identificadores deben ser enteros positivos dentro del rango `bigint` de PostgreSQL. En el cuerpo JSON no se aceptan booleanos ni strings como IDs.

## Integridad y respuestas

| Situación | Resultado |
| --- | --- |
| Alumno o matrícula creados | 201 |
| Consulta válida | 200 |
| Correo repetido o matrícula alumno/curso repetida | 409 |
| Alumno o curso inactivo al matricular | 409 |
| Alumno, curso o matrícula inexistente | 404 |
| Correo/nombre/ID inválido, campo extra o filtros inválidos | 422 |
| Error de disponibilidad de la base de datos | 503 |

PostgreSQL conserva `UNIQUE(email)` y `UNIQUE(alumno_id, curso_id)`, además de claves foráneas. La protección de duplicados no depende de una consulta previa de la API. La inscripción valida existencia y actividad dentro de una transacción, con bloqueo compartido de las filas de alumno/curso.

Por ahora hay una sola matrícula por alumno y curso, con estado `ACTIVA`. Cohortes, reingresos, anulación, edición, pagos y autenticación no forman parte de esta etapa.

## Actualización y pruebas

```powershell
.\scripts\iniciar-local.ps1
python -B scripts/verificar_matriculas.py
```

El inicio aplica migraciones pendientes antes de actualizar la API. El verificador crea datos ficticios con un identificador de ejecución y los conserva; no limpia la base. Comprueba solicitudes simultáneas, restricciones SQL, filtros, respaldo/restauración y secuencias de IDs. Guarda evidencia y las solicitudes usadas dentro del repositorio.

Referencias técnicas: [restricciones de PostgreSQL 16](https://www.postgresql.org/docs/16/ddl-constraints.html), [bloqueos de PostgreSQL](https://www.postgresql.org/docs/16/explicit-locking.html), [EmailStr de Pydantic](https://docs.pydantic.dev/latest/api/networks/#pydantic.networks.EmailStr).
