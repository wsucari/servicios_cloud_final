# INUDI Perú · Diseño de infraestructura

Fecha del análisis: 7 de diciembre de 2026. Propuesta de capacidad para matrículas y análisis de actividad; no representa infraestructura adquirida ni instalada. Se consideran datos simulados, sin acceso a sistemas reales de INUDI.

## Necesidad y objetivos

La consulta de cursos, registro de alumnos y matrícula debe continuar cuando un servidor deje de funcionar. El análisis de actividad puede esperar mientras se recupera la capacidad. Se propone separar la atención transaccional del procesamiento por lotes mediante prioridades y reservas de recursos.

| Objetivo propuesto, pendiente de ensayo | Criterio |
| --- | --- |
| Disponibilidad del servicio | 99.5 % mensual, equivalente a 3.65 h de indisponibilidad en 730 h; no es un SLA contratado ni medido. |
| Rendimiento | p95 de solicitudes <= 1 s al pico previsto, incluyendo escritura y acceso remoto. |
| Pérdida de un host | Recuperación del servicio transaccional <= 5 min; Spark puede pausarse. |
| Pérdida del recinto | Restauración <= 8 h desde copia externa **si existe infraestructura sustituta disponible**. Sin ella, no hay plazo garantizado. |
| Pérdida admisible de datos | RPO <= 15 min para el respaldo externo bajo conectividad normal y alertas de retraso. |
| Analítica | Un lote diario; reejecución tras fallo. No se exige continuar el cálculo sin interrupción. |

RPO es la antigüedad máxima aceptable de los datos recuperados; RTO, el tiempo hasta restablecer el servicio. Replicación, respaldo y disponibilidad son medidas distintas.

## Carga y crecimiento

Los parámetros editables están en [escenario.json](../config/diseno/escenario.json); los resultados se generan con [calcular_diseno.py](../scripts/calcular_diseno.py) y se conservan en [dimensionamiento.json](../datos/diseno/dimensionamiento.json). Todos los valores de esta tabla son **supuestos de planificación**, no estadísticas de INUDI.

| Variable | Base | Dimensionamiento |
| --- | ---: | --- |
| Solicitudes HTTP medias / pico | 2 / 50 por segundo | Crecimiento anual 30 %; pico al final del mes 36: 109.85/s. |
| Distribución supuesta | 90 % lecturas / 10 % escrituras | Las pruebas anteriores fueron principalmente lecturas; falta validar la mezcla. |
| Usuarios activos de referencia | 500 al pico inicial | Una solicitud cada 10 s por sesión produce 50/s; no equivale a 500 solicitudes simultáneas. |
| Respuesta / estáticos | 20 KiB / 20 GB por mes | Más 20 % de sobrecarga de red. No incluye video. |
| Datos iniciales | 100 000 alumnos / 500 000 matrículas | Altas anuales 10 000 / 24 000, creciendo 30 %. |
| Tamaño lógico por fila | 2 KiB alumno / 4 KiB matrícula | Factor 3 para índices y otros objetos; estimación al cierre: 7.62 GiB. |
| CPU por petición | 20 ms de CPU | Hipótesis que exige perfilado, especialmente para escrituras. |

Para volumen mensual se usan factores anuales 1, 1.3 y 1.69; para comprobar la capacidad al cierre se usa 1.3³ = 2.197. No se cobra todo el periodo como si la carga final ya existiera desde el primer mes. El promedio inicial produce 5 256 000 solicitudes mensuales y 153.17 GB de salida; años 2 y 3: 199.12 y 258.86 GB/mes.

La CPU API orientativa es `109.85 × 0.020 / 0.70 = 3.14` unidades, frente a 4.5 presupuestadas. Esta ecuación comprueba la coherencia del supuesto; no certifica rendimiento. El ensayo existente de [2700 lecturas a 12/s](PRUEBAS_CARGA_Y_RECUPERACION.md) no valida 110/s, concurrencia empresarial ni escrituras sostenidas.

## Cómputo, memoria y ubicación

Se proponen tres servidores 1U con procesador de ocho núcleos físicos, 64 GiB ECC, dos SSD empresariales de 960 GB y fuentes redundantes. Dell PowerEdge R360 es una familia de referencia compatible con esa clase de equipo; se debe cotizar la configuración exacta, controladora, NIC, rieles y garantía. El fabricante documenta formato 1U, memoria ECC y opciones de fuentes redundantes. [Ficha de Dell](https://www.dell.com/en-in/shop/ipovw/poweredge-r360).

Cada host ejecutaría una VM Linux de 8 vCPU y 32 GiB para Kubernetes. Se reserva el resto de la memoria física para hipervisor, caché y ampliaciones; no se cuenta como capacidad disponible para el caso base. Ocho núcleos físicos y ocho vCPU de proveedor **no aseguran igual rendimiento**: se compara presupuesto lógico y se requiere un benchmark común antes de contratar.

| Servicio | Réplicas | CPU por réplica | GiB por réplica | Total CPU / GiB |
| --- | ---: | ---: | ---: | ---: |
| API de matrículas | 3 | 1.5 | 3 | 4.5 / 9 |
| PostgreSQL | 3 | 1.5 | 8 | 4.5 / 24 |
| Control Kubernetes y etcd | 3 | 0.5 | 2 | 1.5 / 6 |
| Sistema, DNS e ingreso | 3 | 0.5 | 2 | 1.5 / 6 |
| Métricas, paneles y recolección de logs | 1 | 1 | 4 | 1 / 4 |
| Spark Master | 1 | 0.5 | 2 | 0.5 / 2 |
| Spark Workers | 2 | 2 | 12 | 4 / 24 |
| **Demanda normal / capacidad** | | | | **17.5 / 75 frente a 24 / 96** |

Distribución comprobada aritméticamente: nodo A, servicios base + Master + Worker = 6.5 CPU/29 GiB; B, base + Worker = 6 CPU/27 GiB; C, base + seguimiento = 5 CPU/19 GiB. Quedan 6.5 CPU y 21 GiB globales, pero esa suma no permite ubicar cualquier pod en cualquier nodo. Deben definirse requests, límites, prioridad y afinidad acordes con las reservas.

Con un host perdido se detiene Spark. Las tres API se redistribuyen en los dos supervivientes, con afinidad preferente; dos PostgreSQL y dos miembros de control permanecen, con afinidad estricta por host. Demanda: **10.5 CPU/37 GiB**, capacidad 16 CPU/64 GiB. La tercera réplica PostgreSQL esperaría un tercer dominio físico; no debe duplicarse en un superviviente y aparentar redundancia adicional. Un reparto posible deja 6.5 CPU/24 GiB en uno y 4 CPU/13 GiB en otro.

La [topología Kubernetes con control y etcd colocados](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/ha-topology/) fundamenta los tres miembros de control. Se propone un gestor de conmutación PostgreSQL con elección por consenso, exclusión del antiguo primario y streaming síncrono a al menos un standby. Solo se promovería una réplica confirmada; sin quorum, se prioriza evitar dos primarios sobre aceptar escrituras. La [replicación PostgreSQL](https://www.postgresql.org/docs/current/warm-standby.html) requiere configuración y ensayos propios: no existe hoy en la base de trabajo. Mantener las restricciones UNIQUE de correo normalizado y alumno/curso.

## Almacenamiento y copias

Cada par SSD se configura como espejo mediante una controladora o implementación soportada y comprobada. Dos discos de 960 GB dejan aproximadamente 894 GiB útiles antes de metadatos, no 1920 GB de espacio útil. No se suman las réplicas PostgreSQL como si fueran datos únicos.

| Uso por nodo | Presupuesto | Condición |
| --- | ---: | --- |
| Sistema de la VM | 64 GiB | Separado del disco virtual de datos. |
| Disco virtual de datos | 256 GiB | PostgreSQL 100 GiB + artefactos 20 GiB en cada nodo. |
| Scratch Spark, nodos A/B | 50 GiB cada uno | Datos regenerables; 170 GiB ocupables por nodo. |
| Logs y métricas, nodo C | 40 + 30 GiB | 190 GiB ocupables; logs 90 días, métricas 30 días como objetivo. |
| PostgreSQL | 3 × 100 GiB | Incluye margen para WAL/temporales; estimación lógica actual del escenario: 7.62 GiB. |
| Copia NAS de cada sitio | 2 × 4 TB en espejo | Unos 3.64 TiB por sitio antes de metadatos; dos NAS, no un volumen de 8 TB. |

Los logs se estiman con `4.394 solicitudes/s × 86400 × 90 × 1 KiB = 32.58 GiB`. La reserva de 40 GiB exige rotación y alertas; los 30 GiB de métricas requieren medir cardinalidad/compresión. No existe una retención empresarial comprobada en la PC.

Rendimiento de aceptación propuesto: 400 IOPS para PostgreSQL y hasta 500 para el lote, total <= 900 IOPS por nodo, con latencia SQL y cola de disco observadas. Para comparar, el disco Azure P15 ofrece 1100 IOPS base y 125 MB/s; no se presupone capacidad de ráfaga sostenida. Los SSD físicos exactos y sus IOPS, resistencia y comportamiento con escritura síncrona se deben verificar. [Tipos de discos Azure](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-types).

Política de respaldo propuesta: completos semanales, incrementales diarios y WAL enviado al exterior con retraso vigilado <= 15 min. Retención: cuatro semanales de 50 GiB comprimidos, 26 incrementales de 10 GiB, 30 días de WAL a 2 GiB/día y 12 mensuales de 50 GiB: **1120 GiB; con 20 % de margen, 1344 GiB**. Se reserva una envolvente de 2 TiB por repositorio. Son estimaciones conservadoras basadas en la asignación de 100 GiB de BD, no tamaños medidos de respaldos reales.

La copia externa sería cifrada, con credenciales separadas, snapshots de solo lectura/retención protegida y comprobación mensual de restauración. Un espejo o réplica no sustituye al respaldo ante borrado o corrupción. El segundo NAS estaría en otro recinto bajo custodia y con red presupuestadas; no es un segundo equipo que se vaya a instalar para este proyecto. Transferir 100 GiB a 70 Mbps útiles tarda 3.41 h teóricas, antes de descargar otros archivos, reconstruir, aplicar WAL y validar. Las ocho horas de recuperación no se pueden prometer sin equipo de reemplazo y pruebas.

## Red y control de acceso

Dos switches independientes de ocho SFP+ 10 Gb/s forman los caminos A/B. Cada servidor y el NAS local tiene dos interfaces con modo activo/reserva; **no se configura LACP entre switches independientes sin una función multichasis verificada**. Dos enlaces entre switches se agregan solamente entre ese par. Por switch se usan tres puertos de host, uno de NAS, uno de firewall y dos de interconexión: siete de ocho. En total son doce enlaces 10 GbE; incluye adaptadores/cables en la cotización. [Especificaciones y precio sugerido CRS309](https://mikrotik.com/product/crs309_1g_8s_in).

Se proponen dos firewalls con sincronización y seguimiento de enlaces, cada uno conectado a su switch. Los dos ISP empresariales serían de 100 Mbps; cada CPE debe permitir conexión a ambos firewalls. Dirección pública, modo de entrega, failover entre ISP y reconvergencia DNS se deben cotizar y ensayar. El cambio entre ISP no queda cubierto automáticamente por el RTO de fallo de host.

| Segmento propuesto | Dirección | Acceso permitido |
| --- | --- | --- |
| Gestión, VLAN 10 | 10.20.10.0/24 | VPN administrativa, hipervisores y BMC; sin publicación directa. |
| DMZ, VLAN 20 | 10.20.20.0/24 | Entrada TLS 443 y proxies; acceso controlado a ingreso del clúster. |
| Nodos, VLAN 30 | 10.20.30.0/24 | Tráfico entre nodos y control; Kubernetes API solo desde gestión. |
| Copias, VLAN 60 | 10.20.60.0/24 | NAS y envío cifrado al repositorio externo. |
| Pods / servicios | 10.42.0.0/16 / 10.43.0.0/16 | Namespaces separados para aplicación, BD, procesamiento y seguimiento. |

La separación de PostgreSQL y Spark dentro del clúster se hace mediante NetworkPolicy y cuentas de servicio; **no se dibujan VLAN distintas como si automáticamente segregaran los pods**. La administración de la BD solo se permite desde gestión; API→BD 5432, réplica→réplica y exportadores están autorizados explícitamente. Resto denegado; NAS no es público. Un switch de gestión 1 GbE puede ser un punto único de fallo administrativo; no transporta la atención de matrículas.

Al cierre de 36 meses el pico calculado ocupa **21.60 Mbps** con sobrecarga, inferior a los 70 Mbps útiles asumidos en un enlace de 100 Mbps. Quedan márgenes para respaldos sujetos a horario y QoS. Los enlaces 10 GbE favorecen tráfico interno y recuperación; no prueban que la aplicación pueda saturarlos.

## Energía, continuidad y temperatura

Todos los consumos son supuestos para presupuesto, no lecturas de vatímetro. La potencia nominal de una fuente de 600 W no significa consumo permanente de 600 W.

| Carga IT | Cantidad | W medios por unidad | W pico por unidad |
| --- | ---: | ---: | ---: |
| Servidor | 3 | 140 | 250 |
| Switch de datos | 2 | 20 | 30 |
| Firewall | 2 | 15 | 20 |
| NAS, gestión y sensores agrupados | 1 | 35 | 50 |
| **Total** | | **525 W** | **900 W** |

Dos rutas UPS A/B, con circuitos y PDU separados. Cada ruta debe sostener toda la carga IT si la otra falla: `900 × 1.25 = 1125 W`; con factor de potencia 0.9: **1250 VA por ruta**. Dos UPS de referencia **2200 VA/1980 W** superan ese requisito de potencia; las fuentes duales de servidores se distribuyen A/B. Equipos de una entrada requieren transferencia o alimentación redundante compatible, incluida como reserva presupuestaria. [APC SMT2200RMI2UC](https://www.se.com/uk/en/product/SMT2200RMI2UC/apc-smartups-line-interactive-2200va-rackmount-2u-230v-8x-iec-c13%201x-iec-c19-outlets-smartconnect-port%20smartslot-avr-lcd/).

Autonomía objetivo: 15 min. Cálculo energético preliminar por ruta: `900 × 0.25 h / (0.85 × 0.8 × 0.8) = 413.60 Wh`, incluyendo pérdidas, descarga utilizable y envejecimiento supuestos. **Los VA y ese cálculo no certifican 15 min en el modelo elegido**: falta curva de autonomía a 900 W, estado de batería y prueba bajo carga. Cotizar batería adicional o UPS alternativo si la curva no cumple; no se considera un componente ya validado.

Se reserva un generador de 6 kVA con transferencia automática. A factor de potencia 0.8 serían 4.8 kW; la selección debe contemplar IT, un climatizador, recarga y arranque de compresor. Se plantea arranque en menos de 90 s, sujeto a validación eléctrica. Sin generador o al fallar, se apaga de forma ordenada antes de agotar batería y al superar umbral térmico; la UPS IT por sí sola no conserva la climatización. No se atribuye certificación Tier, doble acometida eléctrica ni tolerancia a la pérdida del edificio.

Recinto hipotético: 3 × 3 × 2.6 m, rack 24U, profundidad útil >= 1000 mm, frente libre aproximado 1.2 m y parte trasera 0.8 m. Acceso restringido, sensores de temperatura/humedad/humo/agua, puesta a tierra y protección contra incendio por diseñar con personal competente según el sitio. No se ha inspeccionado un inmueble real.

Carga térmica máxima: `(900/0.92 + 20 iluminación + 200 envolvente) × 1.25 × 3.412142 = 5110.80 BTU/h`. Se proponen **dos unidades inverter de 9000 BTU/h**, cada una capaz de la carga calculada; rotación y conmutación N+1, no ambas consumiendo su potencia nominal todo el tiempo. COP supuesto 3.2; la selección final depende de temperatura exterior, humedad y carga del recinto.

Consumo medio del recinto: UPS `525/0.92 = 570.65 W`; enfriamiento `(570.65+20+200)/3.2 = 247.08 W`; total con iluminación **837.73 W**. Resultado: **611.54 kWh/mes**, PUE estimado 1.596 y **USD 110.08/mes** a USD 0.18/kWh. La tarifa es una hipótesis de presupuesto, no una tarifa eléctrica peruana verificada. No se vuelve a multiplicar por PUE: ya se incluyó climatización. El NAS externo se cubre con una asignación separada de custodia, red y energía.

## Esquemas y verificación pendiente

![Topología física propuesta](../evidencias/diseno/figuras/topologia-fisica.png)

![Distribución propuesta del rack y energía](../evidencias/diseno/figuras/rack-y-energia.png)

Las figuras son diagramas del diseño, no fotografías ni capturas de infraestructura instalada. Fuentes y cálculos: [referencias](FUENTES_DISENO.md), [tablas económicas](../datos/diseno/TABLAS.md) y [comparación](COMPARACION_TECNICA_Y_ECONOMICA.md).

Antes de implementar se necesitarían cotizaciones completas, compatibilidad de componentes, curva UPS, planos y evaluación del recinto, ensayo de carga mixta, failover PostgreSQL con exclusión del primario anterior, caída de host/red/energía y restauración desde la copia externa. Ninguna de esas pruebas se sustituye por los 16.668 s medidos al recuperar un pod en la PC.
