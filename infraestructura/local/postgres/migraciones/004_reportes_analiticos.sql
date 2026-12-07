CREATE TABLE analisis_ejecuciones (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    referencia varchar(80) NOT NULL UNIQUE,
    fecha_corte timestamptz NOT NULL,
    publicado_en timestamptz NOT NULL DEFAULT now(),
    resumen jsonb NOT NULL,
    entradas jsonb NOT NULL,
    CHECK (jsonb_typeof(resumen) = 'object'),
    CHECK (jsonb_typeof(entradas) = 'object')
);
