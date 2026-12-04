-- Se aplica con scripts/migrar_base_datos.py dentro de una transaccion.
-- No modifica ni reinicializa los cursos existentes.
CREATE TABLE alumnos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombres varchar(100) NOT NULL CHECK (length(btrim(nombres)) > 0),
    apellidos varchar(100) NOT NULL CHECK (length(btrim(apellidos)) > 0),
    email varchar(254) NOT NULL,
    fecha_registro timestamptz NOT NULL DEFAULT now(),
    activo boolean NOT NULL DEFAULT true,
    CONSTRAINT alumnos_email_normalizado CHECK (email = lower(btrim(email))),
    CONSTRAINT alumnos_email_formato CHECK (email ~ '^[^[:space:]@]+@[^[:space:]@]+[.][^[:space:]@]+$'),
    CONSTRAINT alumnos_email_unico UNIQUE (email)
);

CREATE TABLE matriculas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    alumno_id bigint NOT NULL REFERENCES alumnos(id) ON DELETE RESTRICT,
    curso_id bigint NOT NULL REFERENCES cursos(id) ON DELETE RESTRICT,
    fecha timestamptz NOT NULL DEFAULT now(),
    estado varchar(20) NOT NULL DEFAULT 'ACTIVA' CHECK (estado = 'ACTIVA'),
    CONSTRAINT matriculas_alumno_curso_unico UNIQUE (alumno_id, curso_id)
);

CREATE INDEX matriculas_curso_fecha_idx ON matriculas (curso_id, fecha DESC, id DESC);
CREATE INDEX matriculas_alumno_fecha_idx ON matriculas (alumno_id, fecha DESC, id DESC);
