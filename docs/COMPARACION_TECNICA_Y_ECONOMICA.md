# INUDI Perú · Comparación de infraestructura física y nube

Análisis documental a 36 meses, USD constantes, precios consultados el 7 de diciembre de 2026. La alternativa cloud se estima con tarifas públicas; no se crearon cuentas ni se desplegaron recursos.

## Base común y diferencias

Se compara el [mismo escenario de matrículas y actividad](DISENO_DATA_CENTER.md): crecimiento anual 30 %, 2 solicitudes/s medias y pico inicial 50/s, p95 objetivo <= 1 s, tres réplicas API y tres PostgreSQL, análisis diario con dos Workers, copias externas y seguimiento. Se usa el mismo presupuesto de servicios de **17.5 CPU/75 GiB**, con tres nodos de **8 vCPU/32 GiB** y capacidad transaccional después de perder uno. Los objetivos son propuestas sin prueba empresarial.

| Criterio | Infraestructura física propuesta | Azure de referencia, East US |
| --- | --- | --- |
| Cómputo | 3 hosts 8 núcleos/64 GiB; cada uno ofrece una VM 8 vCPU/32 GiB. | 3 VM Linux D8s_v5, 8 vCPU/32 GiB cada una. |
| Ubicación | Un recinto, tres dominios de fallo de host. | Tres zonas de disponibilidad de una región. Disponibilidad de SKU/cupo por zona sin comprobar en una cuenta. |
| Datos | SSD espejo por host y PostgreSQL replicado entre hosts. | P15 LRS 256 GiB por VM; replicación PostgreSQL entre zonas. LRS no es redundancia de la BD entre zonas. |
| Sistema | Volumen virtual 64 GiB sobre espejo. | E6 Standard SSD LRS 64 GiB por VM, sin almacenamiento temporal local en Dsv5. |
| Red | Dos switches 10 GbE, firewalls HA y dos enlaces 100 Mbps. | VNet privada, NSG/NetworkPolicy, balanceador Standard y NAT Standard por zona. |
| Entrada / administración | TLS 443 y VPN; BMC, clúster y BD sin acceso público directo. | Una IPv4 del balanceador, regla TLS 443 y regla VPN UDP 51820; VM sin IP pública y sin SSH publicado. Tres IPv4 adicionales para NAT. |
| Copias | NAS local y segundo NAS en otro recinto; repositorio protegido. | Blob Hot GRS, envolvente 2 TiB, retención y protección de borrado propuestas. |
| Administración | Hipervisores, SO, Kubernetes, PostgreSQL y aplicaciones propios; además energía/recinto. | SO, Kubernetes, PostgreSQL y aplicaciones propios. Microsoft opera infraestructura física. |
| Energía / temperatura | UPS A/B, generador y dos climatizadores N+1 propuestos. | Incluidas en la tarifa del proveedor; sin calcular un PUE propio ni atribuir un diseño físico exacto no publicado. |
| Crecimiento | Compra, instalación y ampliación física. | Ajuste de VM/discos o nodos, sujeto a cuotas y nueva estimación. |
| Riesgo de sitio | Un incidente del recinto puede detener todo el cómputo. | Varias zonas reducen el fallo de una zona; una pérdida regional aún exige recuperación. |

Azure se eligió como **referencia analítica**, no por obligación de la guía ni como recomendación de compra. La [ficha Dsv5](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/dsv5-series) confirma tamaño y ausencia de disco temporal. Un núcleo físico no equivale en rendimiento a una vCPU; la RAM física adicional del presupuesto no se atribuye a la carga base. La nube propuesta ofrece mayor aislamiento geográfico dentro de una región que un único recinto: la comparación normaliza carga y fallo de host, **no presume idénticos dominios de fallo ni disponibilidad final**.

En nube, las VM se distribuyen en tres zonas y en tres subredes privadas de una VNet 10.30.0.0/16. Las subredes Azure son regionales: la asignación de cada VM a una zona es independiente de su subred. Los pods/servicios conservan prefijos separados. Un balanceador zonalmente redundante dirigiría TLS a ingreso replicado. El acceso administrativo usaría VPN terminada en los nodos detrás de otra regla del balanceador y restringida por origen; no se presupuesta Bastion, VPN Gateway ni WAF administrado. Tres NAT Standard zonales, asociados a las respectivas subredes, permiten salida sin IP pública por VM; Blob se restringiría por identidad, TLS y firewall de almacenamiento. El [recurso NAT](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource) distingue Standard zonal de StandardV2: el cálculo usa Standard, no mezcla sus tarifas.

![Topología cloud propuesta](../evidencias/diseno/figuras/topologia-cloud.png)

El modelo de servicio es **IaaS** para VM/red/discos y almacenamiento de objetos administrado para copias. Kubernetes autogestionado proporciona una capa de orquestación de contenedores; no se contrató un CaaS administrado. PostgreSQL seguiría autogestionado, sin tarifa PaaS de base de datos. AKS, Azure Database for PostgreSQL y otros PaaS serían comparaciones diferentes. La propuesta no es una nube híbrida: no conecta el recinto con Azure ni estima ExpressRoute. La ejecución comprobada continúa exclusivamente en la PC; la exigencia original híbrida/cloud y su aceptación pendiente se conservan en [requisitos](REQUISITOS_Y_RUBRICA.md).

## Método económico

Se usa un año de 8760 h y un mes promedio de 730 h: 36 meses = 26 280 h por recurso continuo. TCO = desembolso inicial + suma de gastos mensuales + recambios previstos. No se suman depreciación ni valor de compra dos veces. Valor residual base cero, sin financiación, descuento, inflación ni variación cambiaria; no es un análisis de inversión descontado. USD evita introducir una conversión PEN no verificada.

Se incluyen instalación, administración común de ocho horas/mes a USD 25/h, una reserva de incidentes de USD 100/mes y dominio/DNS de USD 5/mes en ambos casos. El físico añade dos horas/mes, espacio, dos ISP, custodia externa, electricidad, mantenimiento y pruebas del generador. No se asegura atención 24x7 con esas horas ni con la reserva de incidentes; un contrato con ese alcance debe cotizarse en ambos escenarios.

Precios antes de impuestos, aranceles, transporte internacional y financiación; **no son cotizaciones puestas en Perú**. La contingencia física de 15 % cubre incertidumbre general y no sustituye la liquidación de importación. El análisis excluye desarrollo de software, puestos del personal, conexiones de usuarios finales, alojamiento de videos, pagos, capacitación y costos de una parada no valorados; esas exclusiones se aplican a ambos. Tampoco financia un segundo centro completo en espera para sustituir el sitio perdido.

## Inversión y costo total

| Resultado estimado | Físico USD | Cloud USD |
| --- | ---: | ---: |
| Equipos y adecuación, base | 34 234.24 | 0.00 |
| Contingencia física 15 % | 5 135.14 | 0.00 |
| Instalación | 1 000.00 | 400.00 |
| **Desembolso inicial total** | **40 369.38** | **400.00** |
| Operación mensual, año 1 | 977.72 | 1 531.71 |
| Operación mensual, año 2 | 977.72 | 1 535.94 |
| Operación mensual, año 3 | 977.72 | 1 541.43 |
| Recambio baterías, mes 30 | 1 200.00 | 0.00 |
| **TCO a 36 meses** | **76 767.31** | **55 708.91** |

En este escenario, cloud resulta **USD 21 058.40 menor a 36 meses**, aunque su gasto recurrente es mayor. No hay cruce de costos acumulados dentro del horizonte: la inversión física no se recupera frente al cloud durante esos 36 meses. No se extrapola una fecha de equilibrio más allá del periodo sin considerar reposición de equipos y nuevos supuestos. Son resultados del modelo, no cobros reales ni prueba de que cloud sea siempre más económico.

![Costo acumulado estimado](../evidencias/diseno/figuras/comparacion-costos.png)

El detalle por equipo, costo unitario, cantidad, operación, año y sensibilidad está en [tablas generadas](../datos/diseno/TABLAS.md). [comparacion.json](../datos/diseno/comparacion.json) conserva los 36 flujos mensuales y sus componentes sin redondear; se redondea solo para presentar. Puede haber diferencias de centavos al sumar cifras mostradas.

## Tarifas cloud y cantidades

La [API pública de precios Azure](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices) permite consultar USD sin cuenta. Se guardan respuestas originales, URLs, unidades, fecha de vigencia de cada medidor y selección en [precios_seleccionados.json](../datos/diseno/precios_seleccionados.json). Fecha de vigencia de una tarifa y fecha de consulta no son necesariamente iguales. Se usan Linux, Consumption/PAYG y East US; los medidores globales se identifican como tales.

| Concepto | Cantidad base | Precio público USD | Criterio |
| --- | ---: | ---: | --- |
| D8s_v5 Linux | 3 × 730 h/mes | 0.384 / VM-h | 840.96/mes, sin Spot, Windows ni reservas. |
| Premium SSD P15 LRS | 3 discos de 256 GiB | 38.012142 / disco-mes | No se habilita shared disk ni ráfaga bajo demanda. |
| Standard SSD E6 LRS | 3 discos OS de 64 GiB | 4.80 / disco-mes | Más 1 millón operaciones/mes por disco a 0.002 por 10 000. |
| Blob Hot GRS | Envolvente de 2048 GiB | 0.0458 / GiB-mes | 93.80/mes, primer tramo. La API etiqueta GB; almacenamiento usa base 2. |
| Operaciones Blob | 100 000 escrituras + 100 000 lecturas/mes | 0.10 / 10 000; 0.004 / 10 000 | 1.04/mes, asignación conservadora. |
| Load Balancer Standard | Un balanceador, <= 5 reglas | 0.025/h + 0.005/GB | Tráfico de aplicación con sobrecarga incluida. |
| NAT Standard | 3 zonales | 0.045/h + 0.045/GB | Actualizaciones 50 GB/mes + lectura de copia de 100 GiB/mes. |
| IPv4 Standard | 4 | 0.005/IP-h | Una de entrada + tres de NAT. |
| Salida Internet | 153.17/199.12/258.86 GB mensuales | Primeros 100 GB sin cargo, luego 0.087/GB | Tramo norteamericano; no se comparte esa franquicia con otros sistemas. |

Los discos tienen tamaño aprovisionado facturable; Blob factura ocupación real. Se presupuestan 2 TiB ocupados todo el periodo como techo conservador, aunque la política estimada requiere 1344 GiB con margen. No se multiplican los 2 TiB por el número de copias internas GRS: su precio ya corresponde a ese nivel de redundancia. Se usa Hot para evitar la permanencia mínima de Cool en WAL/incrementales con rotación diaria. [Unidades de Blob](https://learn.microsoft.com/en-us/azure/storage/common/storage-plan-manage-costs), [niveles de acceso](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview).

La georreplicación añade una **reserva de tarifa no verificada de USD 0.03/GiB × 600 GiB/mes = USD 18/mes**. El concepto sí existe en la [tarifa Blob](https://azure.microsoft.com/en-us/pricing/details/storage/blobs/), pero su valor específico debe confirmarse para el par de regiones. No se presenta esa reserva como medidor oficial consultado. GRS replica de forma asíncrona: no garantiza por sí sola el RPO de 15 min ante pérdida regional. Haría falta vigilar el retraso y validar acceso/recuperación en destino; de no cumplirse, el objetivo regional quedaría incumplido.

Se estima transferencia entre zonas de 2000 GB/mes sin cargo en el caso base, conforme a la [documentación vigente de zonas](https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview). La API conserva medidores antiguos de USD 0.01/GB por dirección: se retienen como material original, pero no se suman a la tarifa base contradiciendo la documentación. No se presupuestan VNet peering ni transferencias adicionales entre regiones fuera del respaldo. Los medidores Disk Mount son para montajes compartidos, que no se usan aquí. [Tarifa Managed Disks](https://azure.microsoft.com/en-us/pricing/details/managed-disks/).

## Sensibilidad y límites de decisión

El [cálculo reproducible](../scripts/calcular_diseno.py) evalúa un factor a la vez: CAPEX físico ±30 % incluyendo contingencia y mantenimiento proporcional, electricidad USD 0.12–0.25/kWh, consumo cloud ±20 % conservando administración/DNS/incidentes, y un cargo hipotético de USD 0.02/GB entre zonas. Los resultados están en [TABLAS.md](../datos/diseno/TABLAS.md); no son intervalos estadísticos ni cotizaciones alternativas. Cambiar varios factores a la vez puede cambiar la conclusión.

La mayoría del CAPEX físico son asignaciones por cotizar. Solo switches y UPS tienen referencias públicas unitarias; las condiciones de entrega y garantía se deben comprobar. No se usa como precio de servidor un enlace comercial que redirigió a un catálogo. Por tanto, la ventaja calculada de cloud está condicionada a los supuestos y al nivel de redundancia elegido. En un sitio ya equipado el costo incremental físico podría bajar; para mayor carga continua o compromisos cloud de varios años habría que recalcular ambas alternativas sin mezclar bases.

East US facilita una tarifa pública reproducible, pero no demuestra latencia aceptable desde Perú, residencia legal adecuada ni disponibilidad de recursos en una suscripción. Debe medirse latencia y revisar requisitos de datos antes de una selección real. No se consultaron ofertas privadas ni se aplicaron créditos, descuentos académicos o gratuidad.

Para el trabajo actual se conserva la ejecución en una única PC. El diseño y esta comparación aportan el análisis empresarial solicitado; no convierten las redes de la PC en una VNet, no implementan alta disponibilidad física y no prueban el cumplimiento del requisito de despliegue híbrido/cloud.
