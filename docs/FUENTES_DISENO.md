# Fuentes del diseño y del presupuesto

Consultadas el **2026-12-07, America/Lima**. Las URLs sirven para comprobar la información; no implican contratación. Los precios cambian y no son ofertas vinculantes. El catálogo estructurado se conserva en [fuentes.json](../datos/diseno/fuentes.json).

| ID | Fuente primaria o comercial directa | Uso y condición |
| --- | --- | --- |
| F01 | [Dell PowerEdge R360](https://www.dell.com/en-in/shop/ipovw/poweredge-r360) | Familia, 1U, CPU/memoria ECC, fuentes redundantes, rieles y conectividad. **No hay precio verificado del equipo completo**; USD 5000/unidad es una reserva por cotizar. |
| F02 | [MikroTik CRS309](https://mikrotik.com/product/crs309_1g_8s_in) | Ocho SFP+ 10 Gb/s, puerto de gestión y precio sugerido USD 269. No equivale a precio entregado en Perú. |
| F03 | [Schneider Electric / APC SMT2200RMI2UC](https://www.se.com/uk/en/product/SMT2200RMI2UC/apc-smartups-line-interactive-2200va-rackmount-2u-230v-8x-iec-c13%201x-iec-c19-outlets-smartconnect-port%20smartslot-avr-lcd/) | 2200 VA/1980 W, 230 V, 2U. No se ha verificado autonomía de 15 min a 900 W. No se usa el precio GBP en el presupuesto USD. |
| F04 | [Newtown Spares, mismo SKU](https://www.newtownspares.com/smt2200rmi2uc/) | Referencia anunciada USD 1533.12/unidad. Condición, batería, garantía, impuestos y envío Perú por cotizar. El peso mostrado por el comercio es inconsistente y no se usa para diseño físico. |
| F05 | [Azure Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices) | Fuente de tarifas USD, Consumption, East US o Global. JSON originales y consultas en [tmp/diseno](../tmp/diseno/); selección con meterId y vigencia en [precios](../datos/diseno/precios_seleccionados.json). |
| F06 | [VM Dsv5](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/dsv5-series) | D8s_v5: 8 vCPU/32 GiB; sin disco temporal local. |
| F07 | [Tipos de discos Azure](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-types) / [precios de discos](https://azure.microsoft.com/en-us/pricing/details/managed-disks/) | P15 256 GiB, 1100 IOPS base, 125 MB/s. Shared Disk Mount no aplicado; discos de montaje exclusivo. |
| F08 | [Bandwidth Azure](https://azure.microsoft.com/en-us/pricing/details/bandwidth/) | Salida desde Norteamérica: 100 GB mensuales iniciales sin cargo y siguiente tramo USD 0.087/GB. GB de red en base decimal en el cálculo. |
| F09 | [Costos y unidades Blob](https://learn.microsoft.com/en-us/azure/storage/common/storage-plan-manage-costs) / [niveles de acceso](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview) | Capacidad en base 2; se selecciona Hot GRS para no aplicar permanencia Cool a archivos de corta retención. |
| F10 | [Precios Blob](https://azure.microsoft.com/en-us/pricing/details/storage/blobs/) | La transferencia de georreplicación es un concepto adicional; **USD 0.03/GiB es una reserva**, no precio específico verificado. |
| F11 | [Recurso NAT Gateway](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-gateway-resource) | Standard zonal frente a StandardV2; se presupuestan tres Standard. |
| F12 | [Zonas de disponibilidad Azure](https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview) | Transferencia entre zonas de la misma región sin cargo. Prima sobre antiguos medidores aún presentes en la API. |
| F13 | [Topologías HA Kubernetes](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/ha-topology/) | Tres miembros de control/etcd colocados; propuesta, no implementación nueva. |
| F14 | [Replicación PostgreSQL](https://www.postgresql.org/docs/current/warm-standby.html) | Streaming, sincronía y límites del archivo de WAL; no demuestra failover ya configurado. |
| S01 | [Supuestos editables](../config/diseno/escenario.json) | Carga, reserva de precios físicos, COP, tarifa eléctrica, personal, red, espacio, mantenimiento y objetivos. Son hipótesis propias sin cotización local. |

## Trazabilidad

- [entradas_sha256.json](../datos/diseno/entradas_sha256.json) identifica parámetros, scripts de cálculo/figuras y todas las respuestas API conservadas, incluso alternativas descartadas.
- `azure-blob.json` conserva Cool GRS consultado antes de elegir Hot; no alimenta el TCO.
- `azure-red.json` incluye medidores adicionales no utilizados. `azure-lb.json` y `azure-nat.json` tienen alcance global; el selector excluye otras regiones.
- Linux PAYG se selecciona por producto/medidor/unidad/tramo y región, evitando sumar Windows, Spot, Low Priority o reservas.
- La primera consulta de VM no incluía marca horaria propia; la fecha de recopilación de esta sesión se documenta aquí y en el catálogo. No se inventa una hora exacta de descarga.
- El enlace de servidor de SaveMyServer redirigió al catálogo; StarTech no devolvió precio verificable. Se conservan como consultas no utilizadas en el catálogo, sin atribuirles un precio.

Las fuentes técnicas no sustituyen dimensionamiento del inmueble, compatibilidad completa de un pedido, contratos de soporte ni pruebas de carga y recuperación. La revisión numérica solo valida cálculos y trazabilidad.
