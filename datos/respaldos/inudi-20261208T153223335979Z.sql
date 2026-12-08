--
-- PostgreSQL database dump
--

\restrict G9HCfCJUDjIKgLDod9v3D8NREMOo0ISHoATlhlUSnxYENOkPnO4sQgTzWaafmET

-- Dumped from database version 16.16
-- Dumped by pg_dump version 16.16

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE IF EXISTS ONLY public.matriculas DROP CONSTRAINT IF EXISTS matriculas_curso_id_fkey;
ALTER TABLE IF EXISTS ONLY public.matriculas DROP CONSTRAINT IF EXISTS matriculas_alumno_id_fkey;
DROP INDEX IF EXISTS public.matriculas_curso_fecha_idx;
DROP INDEX IF EXISTS public.matriculas_alumno_fecha_idx;
ALTER TABLE IF EXISTS ONLY public.matriculas DROP CONSTRAINT IF EXISTS matriculas_pkey;
ALTER TABLE IF EXISTS ONLY public.matriculas DROP CONSTRAINT IF EXISTS matriculas_alumno_curso_unico;
ALTER TABLE IF EXISTS ONLY public.esquema_migraciones DROP CONSTRAINT IF EXISTS esquema_migraciones_pkey;
ALTER TABLE IF EXISTS ONLY public.cursos DROP CONSTRAINT IF EXISTS cursos_pkey;
ALTER TABLE IF EXISTS ONLY public.cursos DROP CONSTRAINT IF EXISTS cursos_codigo_key;
ALTER TABLE IF EXISTS ONLY public.analisis_ejecuciones DROP CONSTRAINT IF EXISTS analisis_ejecuciones_referencia_key;
ALTER TABLE IF EXISTS ONLY public.analisis_ejecuciones DROP CONSTRAINT IF EXISTS analisis_ejecuciones_pkey;
ALTER TABLE IF EXISTS ONLY public.alumnos DROP CONSTRAINT IF EXISTS alumnos_pkey;
ALTER TABLE IF EXISTS ONLY public.alumnos DROP CONSTRAINT IF EXISTS alumnos_email_unico;
DROP TABLE IF EXISTS public.matriculas;
DROP TABLE IF EXISTS public.esquema_migraciones;
DROP TABLE IF EXISTS public.cursos;
DROP TABLE IF EXISTS public.analisis_ejecuciones;
DROP TABLE IF EXISTS public.alumnos;
SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alumnos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.alumnos (
    id bigint NOT NULL,
    nombres character varying(100) NOT NULL,
    apellidos character varying(100) NOT NULL,
    email character varying(254) NOT NULL,
    fecha_registro timestamp with time zone DEFAULT now() NOT NULL,
    activo boolean DEFAULT true NOT NULL,
    CONSTRAINT alumnos_apellidos_check CHECK ((length(btrim((apellidos)::text)) > 0)),
    CONSTRAINT alumnos_email_formato CHECK (((email)::text ~ '^[^[:space:]@]+@[^[:space:]@]+[.][^[:space:]@]+$'::text)),
    CONSTRAINT alumnos_email_normalizado CHECK (((email)::text = lower(btrim((email)::text)))),
    CONSTRAINT alumnos_nombres_check CHECK ((length(btrim((nombres)::text)) > 0))
);


--
-- Name: alumnos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.alumnos ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.alumnos_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: analisis_ejecuciones; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.analisis_ejecuciones (
    id bigint NOT NULL,
    referencia character varying(80) NOT NULL,
    fecha_corte timestamp with time zone NOT NULL,
    publicado_en timestamp with time zone DEFAULT now() NOT NULL,
    resumen jsonb NOT NULL,
    entradas jsonb NOT NULL,
    CONSTRAINT analisis_ejecuciones_entradas_check CHECK ((jsonb_typeof(entradas) = 'object'::text)),
    CONSTRAINT analisis_ejecuciones_resumen_check CHECK ((jsonb_typeof(resumen) = 'object'::text))
);


--
-- Name: analisis_ejecuciones_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.analisis_ejecuciones ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.analisis_ejecuciones_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: cursos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.cursos (
    id bigint NOT NULL,
    codigo character varying(30) NOT NULL,
    nombre character varying(150) NOT NULL,
    descripcion text DEFAULT ''::text NOT NULL,
    activo boolean DEFAULT true NOT NULL
);


--
-- Name: cursos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.cursos ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.cursos_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: esquema_migraciones; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.esquema_migraciones (
    archivo text NOT NULL,
    sha256 character(64) NOT NULL,
    fecha timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: matriculas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.matriculas (
    id bigint NOT NULL,
    alumno_id bigint NOT NULL,
    curso_id bigint NOT NULL,
    fecha timestamp with time zone DEFAULT now() NOT NULL,
    estado character varying(20) DEFAULT 'ACTIVA'::character varying NOT NULL,
    CONSTRAINT matriculas_estado_check CHECK (((estado)::text = 'ACTIVA'::text))
);


--
-- Name: matriculas_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.matriculas ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.matriculas_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Data for Name: alumnos; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.alumnos (id, nombres, apellidos, email, fecha_registro, activo) FROM stdin;
73	Elena	Rojas Salazar	elena.20261207t183318730499z@example.com	2026-12-07 18:33:25.099981+00	t
61	Ana María	Pérez Torres	ana.20261207162035678883@example.com	2026-12-07 16:20:35.786839+00	t
63	Valeria	Luna Flores	valeria.20261207162035678883@example.com	2026-12-07 16:20:36.01122+00	t
1	Lucía	Salas Ramos	alumno.1@example.com	2026-12-04 21:05:46.050061+00	t
4	Javier	Vargas León	alumno.4@example.com	2026-12-04 21:05:46.33256+00	t
11	Andrés	Ríos Castro	alumno.11@example.com	2026-12-04 21:05:48.107228+00	f
13	Lucía	Ortega Ruiz	alumno.13@example.com	2026-12-07 15:09:01.481496+00	t
15	Camila	Quispe Ramos	alumno.15@example.com	2026-12-07 15:12:09.539889+00	t
17	Marcos	Salas Ramos	alumno.17@example.com	2026-12-07 15:12:09.753238+00	t
25	Lucía	Salas Ramos	alumno.25@example.com	2026-12-07 15:12:11.021962+00	f
27	Camila	Ríos Castro	alumno.27@example.com	2026-12-07 15:12:17.019443+00	t
28	Javier	Vargas León	alumno.28@example.com	2026-12-07 15:12:17.086211+00	t
29	Marcos	Ortega Ruiz	alumno.29@example.com	2026-12-07 15:12:17.129715+00	t
30	Daniela	Mendoza Soto	alumno.30@example.com	2026-12-07 15:12:17.198266+00	t
31	Mateo	Quispe Ramos	alumno.31@example.com	2026-12-07 15:12:17.266395+00	t
32	Sofía	Pérez Torres	alumno.32@example.com	2026-12-07 15:12:17.337352+00	t
33	Diego	Salas Ramos	alumno.33@example.com	2026-12-07 15:12:17.406819+00	t
34	Paola	Luna Flores	alumno.34@example.com	2026-12-07 15:12:17.480404+00	t
35	Andrés	Ríos Castro	alumno.35@example.com	2026-12-07 15:12:17.550271+00	t
36	Ana María	Vargas León	alumno.36@example.com	2026-12-07 15:12:17.742752+00	t
37	Lucía	Ortega Ruiz	alumno.37@example.com	2026-12-07 15:12:17.852829+00	t
38	Valeria	Mendoza Soto	alumno.38@example.com	2026-12-07 15:12:18.042628+00	t
39	Camila	Quispe Ramos	alumno.39@example.com	2026-12-07 15:12:18.156475+00	t
40	Javier	Pérez Torres	alumno.40@example.com	2026-12-07 15:12:18.342534+00	t
41	Marcos	Salas Ramos	alumno.41@example.com	2026-12-07 15:12:18.42681+00	t
42	Daniela	Luna Flores	alumno.42@example.com	2026-12-07 15:12:18.514879+00	t
43	Mateo	Ríos Castro	alumno.43@example.com	2026-12-07 15:12:18.574636+00	t
44	Sofía	Vargas León	alumno.44@example.com	2026-12-07 15:12:18.662421+00	t
45	Diego	Ortega Ruiz	alumno.45@example.com	2026-12-07 15:12:18.723614+00	t
46	Paola	Mendoza Soto	alumno.46@example.com	2026-12-07 15:12:18.781349+00	t
47	Andrés	Quispe Ramos	alumno.47@example.com	2026-12-07 15:12:18.834802+00	t
48	Ana María	Pérez Torres	alumno.48@example.com	2026-12-07 15:53:04.307923+00	t
49	Lucía	Salas Ramos	alumno.49@example.com	2026-12-07 15:53:21.574685+00	t
51	Camila	Ríos Castro	alumno.51@example.com	2026-12-07 15:53:21.759303+00	t
59	Andrés	Ríos Castro	alumno.59@example.com	2026-12-07 15:53:23.6603+00	f
71	Marcos	Ramos Soto	marcos.20261207162035678883@example.com	2026-12-07 16:20:37.16263+00	f
\.


--
-- Data for Name: analisis_ejecuciones; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.analisis_ejecuciones (id, referencia, fecha_corte, publicado_en, resumen, entradas) FROM stdin;
1	20261207T162536931468Z	2026-12-07 16:25:45.566348+00	2026-12-07 16:27:52.475074+00	{"errores": [{"cantidad": 16, "estado_http": 404}, {"cantidad": 71, "estado_http": 409}, {"cantidad": 44, "estado_http": 422}, {"cantidad": 4, "estado_http": 503}], "por_hora": [{"hora": 10, "errores": 71, "solicitudes": 220}, {"hora": 11, "errores": 32, "solicitudes": 44}, {"hora": 15, "errores": 0, "solicitudes": 2}, {"hora": 16, "errores": 32, "solicitudes": 44}], "por_curso": [{"codigo": "INV-001", "nombre": "Investigación científica", "curso_id": 1, "matriculas": 30}, {"codigo": "GPR-001", "nombre": "Gestión de proyectos", "curso_id": 2, "matriculas": 4}, {"codigo": "ADT-001", "nombre": "Análisis de datos", "curso_id": 3, "matriculas": 1}], "total_errores": 135, "total_matriculas": 35, "total_solicitudes": 310}	{"sha256": {"actividad.csv": "264d74ffa73fd0a92c28512a476a80ba7506d616cc490f58af7d4be049be8a98", "matriculas.csv": "90550267e7a58e00bc0c7899b79e20b3aca0b3a9cb371c1e1c680c340df22d1d"}, "actividad": 310, "matriculas": 35}
\.


--
-- Data for Name: cursos; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.cursos (id, codigo, nombre, descripcion, activo) FROM stdin;
1	INV-001	Investigación científica	Métodos y herramientas para desarrollar proyectos de investigación.	t
2	GPR-001	Gestión de proyectos	Planificación, seguimiento y evaluación de proyectos.	t
3	ADT-001	Análisis de datos	Preparación, análisis e interpretación de información para la toma de decisiones.	t
\.


--
-- Data for Name: esquema_migraciones; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.esquema_migraciones (archivo, sha256, fecha) FROM stdin;
002_alumnos_matriculas.sql	567b34a274f52ab7d26829f43ee04bb0f4a3eabb3d2c040b322f5a38dc406261	2026-12-04 21:00:45.541432+00
003_presentacion_catalogo.sql	218b2cb980405a17b180ffc070f9974738c85f552f863d1baf756f83ab04f7ce	2026-12-07 16:19:30.12747+00
004_reportes_analiticos.sql	80bc54237b5096260e3997cafa7e82afde68711f0a31b19c7afd6c9ce1cb3e0c	2026-12-07 16:19:30.385258+00
\.


--
-- Data for Name: matriculas; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.matriculas (id, alumno_id, curso_id, fecha, estado) FROM stdin;
1	1	1	2026-12-04 21:05:46.541133+00	ACTIVA
3	1	2	2026-12-04 21:05:46.668024+00	ACTIVA
4	4	1	2026-12-04 21:05:46.926217+00	ACTIVA
13	13	3	2026-12-07 15:09:27.213036+00	ACTIVA
15	15	1	2026-12-07 15:12:09.979839+00	ACTIVA
17	15	2	2026-12-07 15:12:10.077542+00	ACTIVA
18	17	1	2026-12-07 15:12:10.344976+00	ACTIVA
27	27	1	2026-12-07 15:12:17.048327+00	ACTIVA
28	28	1	2026-12-07 15:12:17.10673+00	ACTIVA
29	29	1	2026-12-07 15:12:17.148318+00	ACTIVA
30	30	1	2026-12-07 15:12:17.226982+00	ACTIVA
31	31	1	2026-12-07 15:12:17.312196+00	ACTIVA
32	32	1	2026-12-07 15:12:17.380641+00	ACTIVA
33	33	1	2026-12-07 15:12:17.444884+00	ACTIVA
34	34	1	2026-12-07 15:12:17.500466+00	ACTIVA
35	35	1	2026-12-07 15:12:17.652612+00	ACTIVA
36	36	1	2026-12-07 15:12:17.767995+00	ACTIVA
37	37	1	2026-12-07 15:12:17.948869+00	ACTIVA
38	38	1	2026-12-07 15:12:18.065289+00	ACTIVA
39	39	1	2026-12-07 15:12:18.252182+00	ACTIVA
40	40	1	2026-12-07 15:12:18.369713+00	ACTIVA
41	41	1	2026-12-07 15:12:18.463517+00	ACTIVA
42	42	1	2026-12-07 15:12:18.546695+00	ACTIVA
43	43	1	2026-12-07 15:12:18.613668+00	ACTIVA
44	44	1	2026-12-07 15:12:18.681333+00	ACTIVA
45	45	1	2026-12-07 15:12:18.741666+00	ACTIVA
46	46	1	2026-12-07 15:12:18.813193+00	ACTIVA
47	47	1	2026-12-07 15:12:18.851893+00	ACTIVA
48	48	1	2026-12-07 15:53:04.408988+00	ACTIVA
50	49	1	2026-12-07 15:53:21.873516+00	ACTIVA
52	49	2	2026-12-07 15:53:22.00899+00	ACTIVA
53	51	1	2026-12-07 15:53:22.135464+00	ACTIVA
62	61	1	2026-12-07 16:20:36.208383+00	ACTIVA
64	61	2	2026-12-07 16:20:36.282105+00	ACTIVA
65	63	1	2026-12-07 16:20:36.438285+00	ACTIVA
74	73	1	2026-12-07 18:33:25.972722+00	ACTIVA
\.


--
-- Name: alumnos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.alumnos_id_seq', 73, true);


--
-- Name: analisis_ejecuciones_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.analisis_ejecuciones_id_seq', 1, true);


--
-- Name: cursos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.cursos_id_seq', 3, true);


--
-- Name: matriculas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.matriculas_id_seq', 89, true);


--
-- Name: alumnos alumnos_email_unico; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alumnos
    ADD CONSTRAINT alumnos_email_unico UNIQUE (email);


--
-- Name: alumnos alumnos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alumnos
    ADD CONSTRAINT alumnos_pkey PRIMARY KEY (id);


--
-- Name: analisis_ejecuciones analisis_ejecuciones_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.analisis_ejecuciones
    ADD CONSTRAINT analisis_ejecuciones_pkey PRIMARY KEY (id);


--
-- Name: analisis_ejecuciones analisis_ejecuciones_referencia_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.analisis_ejecuciones
    ADD CONSTRAINT analisis_ejecuciones_referencia_key UNIQUE (referencia);


--
-- Name: cursos cursos_codigo_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cursos
    ADD CONSTRAINT cursos_codigo_key UNIQUE (codigo);


--
-- Name: cursos cursos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cursos
    ADD CONSTRAINT cursos_pkey PRIMARY KEY (id);


--
-- Name: esquema_migraciones esquema_migraciones_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.esquema_migraciones
    ADD CONSTRAINT esquema_migraciones_pkey PRIMARY KEY (archivo);


--
-- Name: matriculas matriculas_alumno_curso_unico; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matriculas
    ADD CONSTRAINT matriculas_alumno_curso_unico UNIQUE (alumno_id, curso_id);


--
-- Name: matriculas matriculas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matriculas
    ADD CONSTRAINT matriculas_pkey PRIMARY KEY (id);


--
-- Name: matriculas_alumno_fecha_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX matriculas_alumno_fecha_idx ON public.matriculas USING btree (alumno_id, fecha DESC, id DESC);


--
-- Name: matriculas_curso_fecha_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX matriculas_curso_fecha_idx ON public.matriculas USING btree (curso_id, fecha DESC, id DESC);


--
-- Name: matriculas matriculas_alumno_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matriculas
    ADD CONSTRAINT matriculas_alumno_id_fkey FOREIGN KEY (alumno_id) REFERENCES public.alumnos(id) ON DELETE RESTRICT;


--
-- Name: matriculas matriculas_curso_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.matriculas
    ADD CONSTRAINT matriculas_curso_id_fkey FOREIGN KEY (curso_id) REFERENCES public.cursos(id) ON DELETE RESTRICT;


--
-- PostgreSQL database dump complete
--

\unrestrict G9HCfCJUDjIKgLDod9v3D8NREMOo0ISHoATlhlUSnxYENOkPnO4sQgTzWaafmET

