-- Etapa 1. Datos ficticios: no son el catálogo real de INUDI.
BEGIN;

CREATE TABLE cursos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    codigo varchar(30) NOT NULL UNIQUE,
    nombre varchar(150) NOT NULL,
    descripcion text NOT NULL DEFAULT '',
    activo boolean NOT NULL DEFAULT true
);

INSERT INTO cursos (codigo, nombre, descripcion) VALUES
    ('DEMO-INV', 'Investigación científica', 'Curso ficticio para probar el catálogo.'),
    ('DEMO-PRO', 'Gestión de proyectos', 'Curso ficticio para probar el proceso de matrícula.'),
    ('DEMO-CLD', 'Servicios Cloud', 'Curso ficticio para el proyecto académico.');

COMMIT;
