-- Ajusta solo los registros generados previamente, conservando IDs y relaciones.
UPDATE cursos SET codigo = 'INV-001', descripcion = 'Métodos y herramientas para desarrollar proyectos de investigación.' WHERE codigo = 'DEMO-INV';
UPDATE cursos SET codigo = 'GPR-001', descripcion = 'Planificación, seguimiento y evaluación de proyectos.' WHERE codigo = 'DEMO-PRO';
UPDATE cursos SET codigo = 'ADT-001', nombre = 'Análisis de datos', descripcion = 'Preparación, análisis e interpretación de información para la toma de decisiones.' WHERE codigo = 'DEMO-CLD';

UPDATE alumnos SET
    nombres = (ARRAY['Ana María', 'Lucía', 'Valeria', 'Camila', 'Javier', 'Marcos', 'Daniela', 'Mateo', 'Sofía', 'Diego', 'Paola', 'Andrés'])[1 + (id % 12)::integer],
    apellidos = (ARRAY['Pérez Torres', 'Salas Ramos', 'Luna Flores', 'Ríos Castro', 'Vargas León', 'Ortega Ruiz', 'Mendoza Soto', 'Quispe Ramos'])[1 + (id % 8)::integer],
    email = 'alumno.' || id::text || '@example.com'
WHERE email ~ '^(ana\.|concurrente\.|inactivo\.|pantallas\.|paginacion\.|kubernetes\.)';
