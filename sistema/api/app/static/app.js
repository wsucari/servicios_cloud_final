"use strict";

const $ = (selector) => document.querySelector(selector);
const PAGE_SIZE = 20;
const state = { view: "cursos", courses: [], coursesLoaded: false, courseRequest: 0,
  students: { offset: 0, query: "", request: 0 },
  enrollments: { offset: 0, filters: {}, student: null, request: 0 },
  picker: { offset: 0, query: "", selected: null, request: 0 } };
const titles = { cursos: ["Cursos", "Explora la oferta académica y registra nuevas matrículas."],
  alumnos: ["Alumnos", "Acompaña a cada alumno desde su primer registro."],
  matriculas: ["Matrículas", "Organiza las inscripciones y consulta cada registro."],
  reportes: ["Reportes", "Consulta la distribución de matrículas y la actividad de la plataforma."] };
const dateFormatter = new Intl.DateTimeFormat("es-PE", { timeZone: "America/Lima", dateStyle: "medium", timeStyle: "short" });

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}
function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const use = document.createElementNS(svg.namespaceURI, "use");
  use.setAttribute("href", `#${name}`); svg.setAttribute("aria-hidden", "true"); svg.append(use); return svg;
}
function button(text, callback, className = "plain-button text-button") {
  const element = node("button", text, className); element.type = "button";
  element.addEventListener("click", callback); return element;
}
function badge(active, label = "Activo") { return node("span", active ? label : "Inactivo", `badge${active ? "" : " inactive"}`); }
function fullName(student) { return `${student.nombres} ${student.apellidos}`; }
function avatar(student) { return node("span", `${student.nombres[0] || ""}${student.apellidos[0] || ""}`.toUpperCase(), "avatar"); }
function date(value) { return dateFormatter.format(new Date(value)); }
function showError(id, message) { const target = $(id); target.textContent = message || ""; target.hidden = !message; }
function notice(message) { $("#notice span").textContent = message; $("#notice").hidden = false; }
function setConnection(available) {
  $("#connection").textContent = available ? "● Servicios disponibles" : "● Servicio no disponible";
  $("#connection").dataset.ok = String(available);
}

async function api(path, { method = "GET", body } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 15000);
  try {
    const response = await fetch(path, { method, signal: controller.signal, cache: "no-store",
      headers: body ? { "Content-Type": "application/json" } : {}, body: body ? JSON.stringify(body) : undefined });
    const data = await response.json();
    if (!response.ok) {
      if (response.status === 503) setConnection(false);
      const labels = { nombres: "Nombres", apellidos: "Apellidos", email: "Correo", alumno_id: "Alumno", curso_id: "Curso", desde: "Desde", hasta: "Hasta" };
      const message = typeof data.detail === "string" ? data.detail : Array.isArray(data.detail)
        ? `Revisa los campos: ${[...new Set(data.detail.map((item) => labels[item.loc.at(-1)] || "Datos del formulario"))].join(", ")}.`
        : "No se pudo completar la operación. Vuelve a intentarlo.";
      throw new Error(message);
    }
    if (path.startsWith("/api/v1/") || path === "/ready") setConnection(true);
    return data;
  } catch (error) {
    if (error.name === "AbortError" || error instanceof TypeError || error instanceof SyntaxError) {
      setConnection(false);
      throw new Error(method === "GET" ? "No se pudo conectar con el servicio. Vuelve a intentarlo en unos momentos."
        : "No se pudo confirmar el registro. Consulta el listado antes de reintentar; el servicio puede haberlo guardado.");
    }
    throw error;
  } finally { clearTimeout(timer); }
}

function listStatus(id, message, retry, error = false) {
  const target = $(id); target.replaceChildren(node("span", message)); target.classList.toggle("error", error);
  if (retry) target.append(button("Reintentar", retry, "button secondary compact"));
}
function clearStatus(id) { $(id).replaceChildren(); $(id).classList.remove("error"); }
function options(select, courses, placeholder) {
  const current = select.value; select.replaceChildren(new Option(placeholder, ""));
  for (const course of courses) select.add(new Option(course.nombre, String(course.id)));
  if (Array.from(select.options).some((option) => option.value === current)) select.value = current;
}
async function connection() {
  try { await api("/ready"); }
  catch { setConnection(false); }
}
async function loadCourses() {
  const request = ++state.courseRequest;
  listStatus("#course-status", "Cargando cursos…"); $("#course-list").replaceChildren(); $("#course-count").textContent = "—";
  try {
    const courses = await api("/api/v1/cursos");
    if (request !== state.courseRequest) return false;
    state.courses = courses; state.coursesLoaded = true;
    options($("#filter-course"), courses, "Todos los cursos");
    options($("#enrollment-course"), courses.filter((course) => course.activo), "Selecciona un curso");
    renderCourses(); return true;
  } catch (error) {
    if (request !== state.courseRequest) return false;
    state.coursesLoaded = false;
    listStatus("#course-status", error.message, loadCourses, true); return false;
  }
}
function renderCourses() {
  if (!state.coursesLoaded) return;
  const search = $("#course-search").value.trim().toLocaleLowerCase("es");
  const courses = state.courses.filter((course) => `${course.nombre} ${course.codigo}`.toLocaleLowerCase("es").includes(search));
  $("#course-count").textContent = courses.length;
  $("#course-list").replaceChildren(); clearStatus("#course-status");
  if (!courses.length) listStatus("#course-status", search ? "No hay cursos que coincidan con tu búsqueda." : "Todavía no hay cursos en el catálogo.");
  for (const [index, course] of courses.entries()) {
    const card = node("article", undefined, "course-card");
    const cover = node("div", undefined, "course-cover"); cover.setAttribute("aria-hidden", "true");
    cover.append(icon("book"), node("span", String(index + 1).padStart(2, "0"), "course-number"));
    const body = node("div", undefined, "course-body");
    body.append(node("span", course.codigo, "course-code"), node("h3", course.nombre), node("p", course.descripcion));
    const bottom = node("div", undefined, "course-bottom");
    const enroll = button("Matricular alumno", () => openEnrollment(course.id)); enroll.append(icon("arrow")); enroll.disabled = !course.activo;
    bottom.append(badge(course.activo, "Disponible"), enroll); body.append(bottom); card.append(cover, body); $("#course-list").append(card);
  }
}
function pagination(prefix, offset, length) {
  $(`#${prefix}-prev`).disabled = offset === 0;
  $(`#${prefix}-next`).disabled = length <= PAGE_SIZE;
  $(`#${prefix}-page`).textContent = length ? `Mostrando ${offset + 1}–${offset + Math.min(length, PAGE_SIZE)}` : "Sin registros en esta página";
}
async function loadStudents() {
  const { students } = state; const request = ++students.request;
  listStatus("#student-status", "Cargando alumnos…"); $("#student-rows").replaceChildren(); $("#student-table").hidden = true;
  $("#student-prev").disabled = $("#student-next").disabled = true; $("#student-page").textContent = "";
  try {
    const params = new URLSearchParams({ limite: PAGE_SIZE + 1, desplazamiento: students.offset });
    if (students.query) params.set("buscar", students.query);
    const rows = await api(`/api/v1/alumnos?${params}`); if (request !== students.request) return;
    clearStatus("#student-status"); pagination("student", students.offset, rows.length);
    $("#student-table").hidden = !rows.length;
    if (!rows.length) listStatus("#student-status", students.query ? "No se encontraron alumnos. Prueba con otro nombre o correo." : "Todavía no hay alumnos en esta página. Registra un nuevo alumno para comenzar.");
    for (const student of rows.slice(0, PAGE_SIZE)) {
      const row = node("tr"); const nameCell = node("td"); const name = node("div", undefined, "student-name");
      name.append(avatar(student), node("strong", fullName(student))); nameCell.append(name);
      const status = node("td"); status.append(badge(student.activo));
      const actions = node("td"); const group = node("div", undefined, "table-actions");
      const enroll = button("Matricular", () => openEnrollment(null, student)); enroll.disabled = !student.activo;
      const view = button("Ver matrículas", () => {
        state.enrollments.student = student; state.enrollments.offset = 0;
        if (state.view === "matriculas") loadEnrollments(); else location.hash = "matriculas";
      });
      group.append(enroll, view); actions.append(group);
      row.append(nameCell, node("td", student.email), node("td", date(student.fecha_registro)), status, actions); $("#student-rows").append(row);
    }
  } catch (error) { if (request === students.request) listStatus("#student-status", error.message, loadStudents, true); }
}
async function loadEnrollments() {
  const { enrollments } = state; const request = ++enrollments.request;
  $("#student-filter").hidden = !enrollments.student;
  $("#student-filter span").textContent = enrollments.student ? `Alumno: ${fullName(enrollments.student)}` : "";
  listStatus("#enrollment-status", "Cargando matrículas…"); $("#enrollment-rows").replaceChildren(); $("#enrollment-table").hidden = true;
  $("#enrollment-prev").disabled = $("#enrollment-next").disabled = true; $("#enrollment-page").textContent = "";
  try {
    const params = new URLSearchParams({ limite: PAGE_SIZE + 1, desplazamiento: enrollments.offset, ...enrollments.filters });
    if (enrollments.student) params.set("alumno_id", enrollments.student.id);
    const rows = await api(`/api/v1/matriculas?${params}`); if (request !== enrollments.request) return;
    clearStatus("#enrollment-status"); pagination("enrollment", enrollments.offset, rows.length);
    $("#enrollment-table").hidden = !rows.length;
    if (!rows.length) listStatus("#enrollment-status", "No hay matrículas para esta consulta. Puedes cambiar los filtros o registrar una nueva.");
    for (const enrollment of rows.slice(0, PAGE_SIZE)) {
      const row = node("tr"); const student = node("td"); student.append(node("strong", enrollment.alumno_nombre), node("span", enrollment.alumno_email, "subtext"));
      const course = node("td"); course.append(node("strong", enrollment.curso_nombre), node("span", enrollment.curso_codigo, "subtext"));
      const status = node("td"); status.append(badge(true, "Activa"));
      row.append(node("td", `#${String(enrollment.id).padStart(4, "0")}`), student, course, node("td", date(enrollment.fecha)), status); $("#enrollment-rows").append(row);
    }
  } catch (error) { if (request === enrollments.request) listStatus("#enrollment-status", error.message, loadEnrollments, true); }
}

function openStudent() {
  $("#student-form").reset(); showError("#student-error", ""); $("#student-dialog").showModal();
}
async function openEnrollment(courseId = null, student = null) {
  state.picker.offset = 0; state.picker.query = ""; state.picker.selected = student;
  $("#picker-search").value = ""; $("#enrollment-form").reset(); showError("#enrollment-error", "");
  $("#enrollment-dialog").showModal(); renderSelected(); loadPicker();
  if (!state.coursesLoaded && !await loadCourses()) { showError("#enrollment-error", "No se pudo cargar el catálogo. Cierra el formulario y actualiza los datos para reintentar."); return; }
  if (courseId) $("#enrollment-course").value = String(courseId);
}
function renderSelected() {
  const student = state.picker.selected; $("#selected-student").hidden = !student;
  $("#selected-student").textContent = student ? `Seleccionado: ${fullName(student)} · ${student.email}` : "";
  for (const option of document.querySelectorAll(".picker-option")) option.setAttribute("aria-pressed", String(option.dataset.id === String(student?.id)));
}
async function loadPicker() {
  const { picker } = state; const request = ++picker.request;
  $("#picker-results").replaceChildren(); $("#picker-status").textContent = "Buscando alumnos…";
  $("#picker-prev").disabled = $("#picker-next").disabled = true;
  try {
    const params = new URLSearchParams({ limite: PAGE_SIZE + 1, desplazamiento: picker.offset });
    if (picker.query) params.set("buscar", picker.query);
    const rows = await api(`/api/v1/alumnos?${params}`); if (request !== picker.request) return;
    $("#picker-status").textContent = rows.length ? "Selecciona un alumno de la lista:" : "No se encontraron alumnos. Regístralo primero desde Alumnos.";
    $("#picker-prev").disabled = picker.offset === 0; $("#picker-next").disabled = rows.length <= PAGE_SIZE;
    for (const student of rows.slice(0, PAGE_SIZE)) {
      const option = button(undefined, () => { picker.selected = student; renderSelected(); showError("#enrollment-error", ""); }, "picker-option");
      option.dataset.id = student.id; option.setAttribute("aria-pressed", String(picker.selected?.id === student.id));
      const description = node("span"); description.append(node("strong", fullName(student)), node("span", student.email, "subtext"));
      option.append(avatar(student), description, student.activo ? icon("check") : badge(false)); option.disabled = !student.activo;
      $("#picker-results").append(option);
    }
  } catch (error) { if (request === picker.request) $("#picker-status").replaceChildren(node("span", error.message), button("Reintentar", loadPicker)); }
}
async function submit(dialogId, action) {
  const dialog = $(dialogId); if (dialog.dataset.busy === "true") return;
  dialog.dataset.busy = "true"; dialog.setAttribute("aria-busy", "true");
  const controls = [...dialog.querySelectorAll("button, input, select")].map((element) => [element, element.disabled]);
  controls.forEach(([element]) => { element.disabled = true; });
  try { await action(); }
  finally { controls.forEach(([element, disabled]) => { element.disabled = disabled; }); dialog.dataset.busy = "false"; dialog.removeAttribute("aria-busy"); }
}
$("#student-form").addEventListener("submit", (event) => {
  event.preventDefault(); const form = event.currentTarget;
  const payload = Object.fromEntries(new FormData(form)); showError("#student-error", "");
  for (const key of ["nombres", "apellidos"]) {
    if (!payload[key].trim()) { showError("#student-error", "Nombres y apellidos deben contener texto."); form.elements[key].focus(); return; }
  }
  submit("#student-dialog", async () => {
    $("#student-submit").textContent = "Guardando…";
    try {
      const student = await api("/api/v1/alumnos", { method: "POST", body: payload });
      $("#student-dialog").close(); state.students.offset = 0; state.students.query = ""; $("#student-search").value = "";
      notice(`Alumno registrado: ${fullName(student)}. Ya puedes matricularlo en un curso.`); await loadStudents();
    } catch (error) { showError("#student-error", error.message); }
    finally { $("#student-submit").textContent = "Guardar alumno"; }
  });
});
$("#enrollment-form").addEventListener("submit", (event) => {
  event.preventDefault(); showError("#enrollment-error", "");
  if (!state.picker.selected) { showError("#enrollment-error", "Selecciona un alumno de los resultados de búsqueda."); $("#picker-search").focus(); return; }
  const payload = { alumno_id: state.picker.selected.id, curso_id: Number($("#enrollment-course").value) };
  if (!Number.isSafeInteger(payload.alumno_id) || !Number.isSafeInteger(payload.curso_id) || payload.curso_id <= 0) { showError("#enrollment-error", "No se pudo identificar al alumno o curso. Actualiza los datos."); return; }
  submit("#enrollment-dialog", async () => {
    $("#enrollment-submit").textContent = "Registrando…";
    try {
      const enrollment = await api("/api/v1/matriculas", { method: "POST", body: payload });
      $("#enrollment-dialog").close(); resetFilters();
      notice(`Matrícula #${enrollment.id} registrada: ${enrollment.alumno_nombre} en ${enrollment.curso_nombre}.`);
      if (state.view === "matriculas") await loadEnrollments(); else location.hash = "matriculas";
    } catch (error) { showError("#enrollment-error", error.message); }
    finally { $("#enrollment-submit").textContent = "Registrar matrícula"; }
  });
});

function resetFilters() { $("#enrollment-filters").reset(); state.enrollments.filters = {}; state.enrollments.student = null; state.enrollments.offset = 0; }
async function loadReports() {
  $("#report-content").hidden = true;
  listStatus("#report-status", "Consultando información…");
  try {
    const report = await api("/api/v1/reportes");
    const format = (value) => Number(value).toLocaleString("es-PE");
    $("#report-cutoff").textContent = `Corte de información: ${date(report.fecha_corte)}`;
    $("#report-enrollments").textContent = format(report.total_matriculas);
    $("#report-requests").textContent = format(report.total_solicitudes);
    $("#report-errors").textContent = format(report.total_errores);
    $("#report-rate").textContent = `${(report.total_solicitudes ? 100 * report.total_errores / report.total_solicitudes : 0).toLocaleString("es-PE", {maximumFractionDigits: 1})} %`;
    $("#report-courses").replaceChildren();
    const maxCourse = Math.max(1, ...report.por_curso.map((course) => course.matriculas));
    for (const course of report.por_curso) {
      const row = node("div", undefined, "report-bar-row");
      const label = node("div", undefined, "report-bar-label"); label.append(node("span", course.nombre), node("strong", format(course.matriculas)));
      const track = node("div", undefined, "report-bar-track"); const fill = node("div", undefined, "report-bar-fill");
      fill.style.width = `${100 * course.matriculas / maxCourse}%`; track.append(fill); row.append(label, track); $("#report-courses").append(row);
    }
    $("#report-hours").replaceChildren();
    const maxHour = Math.max(1, ...report.por_hora.map((hour) => hour.solicitudes));
    for (let hour = 0; hour < 24; hour++) {
      const value = report.por_hora.find((entry) => entry.hora === hour)?.solicitudes || 0;
      const column = node("div", undefined, "hour-column"); column.style.height = `${Math.max(1, 100 * value / maxHour)}%`;
      column.title = `${String(hour).padStart(2, "0")}:00 · ${format(value)} solicitudes`; $("#report-hours").append(column);
    }
    $("#report-error-rows").replaceChildren();
    const labels = {400: "Solicitud no válida", 401: "Acceso no autorizado", 403: "Acceso restringido", 404: "Recurso no encontrado", 409: "Conflicto de registro", 422: "Datos no válidos", 500: "Error de atención", 503: "Servicio no disponible"};
    for (const error of report.errores) { const row = node("tr"); row.append(node("td", labels[error.estado_http] || "Otras incidencias"), node("td", format(error.cantidad))); $("#report-error-rows").append(row); }
    if (!report.errores.length) { const cell = node("td", "No se registraron incidencias."); cell.colSpan = 2; const row = node("tr"); row.append(cell); $("#report-error-rows").append(row); }
    clearStatus("#report-status"); $("#report-content").hidden = false;
  } catch (error) { listStatus("#report-status", error.message, loadReports, true); }
}
function route() {
  const view = location.hash.slice(1); state.view = Object.hasOwn(titles, view) ? view : "cursos";
  const [title, description] = titles[state.view];
  $("#page-title").textContent = $("#breadcrumb").textContent = title; $("#page-description").textContent = description;
  document.title = `${title} · INUDI`;
  for (const key of Object.keys(titles)) {
    $(`#view-${key}`).hidden = key !== state.view;
    const nav = $(`[data-nav="${key}"]`); nav.classList.toggle("active", key === state.view);
    if (key === state.view) nav.setAttribute("aria-current", "page"); else nav.removeAttribute("aria-current");
  }
  $("#primary-action span").textContent = state.view === "alumnos" ? "Nuevo alumno" : "Nueva matrícula";
  $("#primary-action").hidden = state.view === "reportes";
  if (state.view === "cursos") { if (state.coursesLoaded) renderCourses(); else loadCourses(); }
  else if (state.view === "alumnos") loadStudents(); else if (state.view === "reportes") loadReports(); else loadEnrollments();
}
$("#primary-action").addEventListener("click", () => state.view === "alumnos" ? openStudent() : openEnrollment());
$("#refresh").addEventListener("click", async () => {
  $("#refresh").disabled = true;
  try { await Promise.all([connection(), loadCourses(), state.view === "alumnos" ? loadStudents() : state.view === "matriculas" ? loadEnrollments() : state.view === "reportes" ? loadReports() : Promise.resolve()]); }
  finally { $("#refresh").disabled = false; }
});
$("#notice button").addEventListener("click", () => { $("#notice").hidden = true; });
$(".skip-link").addEventListener("click", (event) => { event.preventDefault(); $("#contenido").focus(); });
$("#course-search").addEventListener("input", renderCourses);
$("#student-search-form").addEventListener("submit", (event) => { event.preventDefault(); state.students.query = $("#student-search").value.trim(); state.students.offset = 0; loadStudents(); });
$("#picker-form").addEventListener("submit", (event) => { event.preventDefault(); state.picker.query = $("#picker-search").value.trim(); state.picker.offset = 0; loadPicker(); });
for (const [prefix, key, loader] of [["student", "students", loadStudents], ["enrollment", "enrollments", loadEnrollments], ["picker", "picker", loadPicker]]) {
  for (const [direction, step] of [["prev", -1], ["next", 1]]) $(`#${prefix}-${direction}`).addEventListener("click", () => { state[key].offset = Math.max(0, state[key].offset + step * PAGE_SIZE); loader(); });
}
$("#enrollment-filters").addEventListener("submit", (event) => {
  event.preventDefault();
  const from = $("#filter-from").value; const to = $("#filter-to").value;
  if (from && to && from > to) { listStatus("#enrollment-status", "La fecha desde no puede ser posterior a hasta.", null, true); return; }
  const filters = {}; if (from) filters.desde = from; if (to) filters.hasta = to;
  if ($("#filter-course").value) filters.curso_id = $("#filter-course").value;
  state.enrollments.filters = filters; state.enrollments.offset = 0; loadEnrollments();
});
$("#clear-filters").addEventListener("click", () => { resetFilters(); loadEnrollments(); });
$("#student-filter button").addEventListener("click", () => { state.enrollments.student = null; state.enrollments.offset = 0; loadEnrollments(); });
for (const close of document.querySelectorAll("[data-close]")) close.addEventListener("click", () => { const dialog = document.getElementById(close.dataset.close); if (dialog.dataset.busy !== "true") dialog.close(); });
for (const dialog of document.querySelectorAll("dialog")) dialog.addEventListener("cancel", (event) => { if (dialog.dataset.busy === "true") event.preventDefault(); });
window.addEventListener("hashchange", route);
connection(); route(); if (state.view !== "cursos") loadCourses();
