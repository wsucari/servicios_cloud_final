# Configuración portable

Guardar aquí los archivos de configuración de desarrollo necesarios para iniciar el sistema en esta PC. Se versionan también los archivos ocultos de trabajo y la configuración local con rutas relativas al repositorio.

`local.env` es la configuración ejecutable actual de Compose y de los scripts: proyecto local, puerto 8010 y base PostgreSQL. Contiene credenciales ficticias exclusivas de desarrollo y se versiona expresamente.

`kubernetes/local.json` fija versiones, imagen K3s, cuotas y puertos del clúster. `kubernetes/conexion-generada.json` registra credenciales ficticias y la conexión/política al PostgreSQL actual; el inicio lo recalcula, por lo que una IP antigua del archivo no se toma como configuración permanente. Ver [Kubernetes local](../docs/KUBERNETES_LOCAL.md).

Documentar cada archivo y variable en [Configuración](../docs/CONFIGURACION.md). Las credenciales reales de nube se obtendrán del entorno autorizado del equipo; aquí no hay una cuenta cloud configurada.
