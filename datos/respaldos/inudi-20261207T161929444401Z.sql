--
-- PostgreSQL database dump
--

\restrict d8fHfD5VUgkXH04mvXIL5X8ggNRsTBWSXrnWPqGQWQQTqVTSvZUMn6A9x1IMcgD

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
ALTER TABLE IF EXISTS ONLY public.alumnos DROP CONSTRAINT IF EXISTS alumnos_pkey;
ALTER TABLE IF EXISTS ONLY public.alumnos DROP CONSTRAINT IF EXISTS alumnos_email_unico;
DROP TABLE IF EXISTS public.matriculas;
DROP TABLE IF EXISTS public.esquema_migraciones;
DROP TABLE IF EXISTS public.cursos;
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
1	Ana María	Pérez Demo	ana.20261204210545908340@example.com	2026-12-04 21:05:46.050061+00	t
4	Alumno	Concurrencia Demo	concurrente.20261204210545908340@example.com	2026-12-04 21:05:46.33256+00	t
11	Alumno	Inactivo Demo	inactivo.20261204210545908340@example.com	2026-12-04 21:05:48.107228+00	f
13	Lucía	Quispe Demo	pantallas.1796656140993@example.com	2026-12-07 15:09:01.481496+00	t
15	Ana María	Pérez Demo	ana.20261207151209426840@example.com	2026-12-07 15:12:09.539889+00	t
17	Alumno	Concurrencia Demo	concurrente.20261207151209426840@example.com	2026-12-07 15:12:09.753238+00	t
25	Alumno	Inactivo Demo	inactivo.20261207151209426840@example.com	2026-12-07 15:12:11.021962+00	f
27	Alumno UI 01	Paginación Demo	paginacion.20261207151216966164.01@example.com	2026-12-07 15:12:17.019443+00	t
28	Alumno UI 02	Paginación Demo	paginacion.20261207151216966164.02@example.com	2026-12-07 15:12:17.086211+00	t
29	Alumno UI 03	Paginación Demo	paginacion.20261207151216966164.03@example.com	2026-12-07 15:12:17.129715+00	t
30	Alumno UI 04	Paginación Demo	paginacion.20261207151216966164.04@example.com	2026-12-07 15:12:17.198266+00	t
31	Alumno UI 05	Paginación Demo	paginacion.20261207151216966164.05@example.com	2026-12-07 15:12:17.266395+00	t
32	Alumno UI 06	Paginación Demo	paginacion.20261207151216966164.06@example.com	2026-12-07 15:12:17.337352+00	t
33	Alumno UI 07	Paginación Demo	paginacion.20261207151216966164.07@example.com	2026-12-07 15:12:17.406819+00	t
34	Alumno UI 08	Paginación Demo	paginacion.20261207151216966164.08@example.com	2026-12-07 15:12:17.480404+00	t
35	Alumno UI 09	Paginación Demo	paginacion.20261207151216966164.09@example.com	2026-12-07 15:12:17.550271+00	t
36	Alumno UI 10	Paginación Demo	paginacion.20261207151216966164.10@example.com	2026-12-07 15:12:17.742752+00	t
37	Alumno UI 11	Paginación Demo	paginacion.20261207151216966164.11@example.com	2026-12-07 15:12:17.852829+00	t
38	Alumno UI 12	Paginación Demo	paginacion.20261207151216966164.12@example.com	2026-12-07 15:12:18.042628+00	t
39	Alumno UI 13	Paginación Demo	paginacion.20261207151216966164.13@example.com	2026-12-07 15:12:18.156475+00	t
40	Alumno UI 14	Paginación Demo	paginacion.20261207151216966164.14@example.com	2026-12-07 15:12:18.342534+00	t
41	Alumno UI 15	Paginación Demo	paginacion.20261207151216966164.15@example.com	2026-12-07 15:12:18.42681+00	t
42	Alumno UI 16	Paginación Demo	paginacion.20261207151216966164.16@example.com	2026-12-07 15:12:18.514879+00	t
43	Alumno UI 17	Paginación Demo	paginacion.20261207151216966164.17@example.com	2026-12-07 15:12:18.574636+00	t
44	Alumno UI 18	Paginación Demo	paginacion.20261207151216966164.18@example.com	2026-12-07 15:12:18.662421+00	t
45	Alumno UI 19	Paginación Demo	paginacion.20261207151216966164.19@example.com	2026-12-07 15:12:18.723614+00	t
46	Alumno UI 20	Paginación Demo	paginacion.20261207151216966164.20@example.com	2026-12-07 15:12:18.781349+00	t
47	Alumno UI 21	Paginación Demo	paginacion.20261207151216966164.21@example.com	2026-12-07 15:12:18.834802+00	t
48	Alumno Kubernetes	Demo Local	kubernetes.20261207155258543696@example.com	2026-12-07 15:53:04.307923+00	t
49	Ana María	Pérez Demo	ana.20261207155321449435@example.com	2026-12-07 15:53:21.574685+00	t
51	Alumno	Concurrencia Demo	concurrente.20261207155321449435@example.com	2026-12-07 15:53:21.759303+00	t
59	Alumno	Inactivo Demo	inactivo.20261207155321449435@example.com	2026-12-07 15:53:23.6603+00	f
\.


--
-- Data for Name: cursos; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.cursos (id, codigo, nombre, descripcion, activo) FROM stdin;
1	DEMO-INV	Investigación científica	Curso ficticio para probar el catálogo.	t
2	DEMO-PRO	Gestión de proyectos	Curso ficticio para probar el proceso de matrícula.	t
3	DEMO-CLD	Servicios Cloud	Curso ficticio para el proyecto académico.	t
\.


--
-- Data for Name: esquema_migraciones; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.esquema_migraciones (archivo, sha256, fecha) FROM stdin;
002_alumnos_matriculas.sql	567b34a274f52ab7d26829f43ee04bb0f4a3eabb3d2c040b322f5a38dc406261	2026-12-04 21:00:45.541432+00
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
\.


--
-- Name: alumnos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.alumnos_id_seq', 60, true);


--
-- Name: cursos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.cursos_id_seq', 3, true);


--
-- Name: matriculas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.matriculas_id_seq', 61, true);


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

\unrestrict d8fHfD5VUgkXH04mvXIL5X8ggNRsTBWSXrnWPqGQWQQTqVTSvZUMn6A9x1IMcgD

