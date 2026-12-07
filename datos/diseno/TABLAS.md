# INUDI Perú · Cálculo de infraestructura

Estimación a 36 meses en USD constantes. Fecha de consulta: 2026-12-07. No es una cotización ni un gasto efectuado.

| Concepto | Físico USD | Cloud USD |
| --- | --- | --- |
| Desembolso inicial | 40,369.38 | 400.00 |
| Mensual año 1 | 977.72 | 1,531.71 |
| Mensual año 2 | 977.72 | 1,535.94 |
| Mensual año 3 | 977.72 | 1,541.43 |
| Baterías mes 30 | 1,200.00 | 0.00 |
| Total 36 meses | 76,767.31 | 55,708.91 |

## Inversión física

| Equipo | Cantidad | USD/unidad | USD total | Origen |
| --- | --- | --- | --- | --- |
| Servidor 1U, 8 núcleos, 64 GiB ECC, 2 SSD 960 GB, dos PSU | 3 | 5,000.00 | 15,000.00 | reserva por cotizar (F01) |
| NIC dual 10 GbE compatible | 3 | 250.00 | 750.00 | reserva por cotizar (S01) |
| Switch MikroTik CRS309 | 2 | 269.00 | 538.00 | precio sugerido fabricante (F02) |
| Enlaces DAC/ópticos 10 GbE | 12 | 40.00 | 480.00 | reserva por cotizar (S01) |
| Firewall con HA y puertos suficientes | 2 | 600.00 | 1,200.00 | reserva por cotizar (S01) |
| UPS APC SMT2200RMI2UC | 2 | 1,533.12 | 3,066.24 | referencia comercial USD, pendiente cotización Perú (F03,F04) |
| Rack 24U de profundidad útil >= 1000 mm | 1 | 1,000.00 | 1,000.00 | reserva por cotizar (S01) |
| NAS 2 bahías con 2 HDD 4 TB y enlace 10 GbE | 2 | 1,000.00 | 2,000.00 | reserva por cotizar (S01) |
| Climatizador inverter 9000 BTU/h instalado | 2 | 1,000.00 | 2,000.00 | reserva por cotizar (S01) |
| Generador 6 kVA con ATS e instalación | 1 | 5,000.00 | 5,000.00 | reserva por cotizar (S01) |
| PDU, transferencia, switch de gestión, patch y sensores | 1 | 1,200.00 | 1,200.00 | reserva por cotizar (S01) |
| Adecuación eléctrica, tierra y seguridad del recinto | 1 | 2,000.00 | 2,000.00 | reserva por cotizar (S01) |

CAPEX base 34,234.24; contingencia 15 % 5,135.14; instalación 1,000.00.

## Operación física mensual

| Concepto | USD/mes |
| --- | --- |
| Electricidad y climatización | 110.08 |
| Dos conexiones empresariales | 200.00 |
| Espacio propio (costo de oportunidad) | 100.00 |
| Custodia externa, energía y red del segundo NAS | 50.00 |
| Pruebas del generador y combustible | 20.00 |
| Administración común | 200.00 |
| Administración física adicional | 50.00 |
| Mantenimiento y piezas (5 % del CAPEX base/año) | 142.64 |
| Dominio/DNS | 5.00 |
| Reserva de incidentes, sin contrato 24x7 | 100.00 |

## Operación cloud mensual, año 1

| Concepto | USD/mes |
| --- | --- |
| 3 VM Linux D8s_v5, 24x7 | 840.96 |
| 3 discos datos P15, 256 GiB | 114.04 |
| 3 discos OS E6, 64 GiB | 14.40 |
| Operaciones discos OS | 0.60 |
| Backup Hot GRS 2048 GiB | 93.80 |
| Operaciones backup | 1.04 |
| Georreplicación backup (reserva de tarifa) | 18.00 |
| Balanceador hasta cinco reglas | 19.02 |
| 3 NAT Standard zonales | 105.63 |
| 4 IPv4 públicas Standard | 14.60 |
| Salida Internet tras 100 GB/mes | 4.63 |
| Transferencia entre zonas, misma VNet/región | 0.00 |
| Administración común | 200.00 |
| Dominio/DNS | 5.00 |
| Reserva de incidentes, sin contrato 24x7 | 100.00 |

## Sensibilidad un factor a la vez

| Escenario | TCO USD |
| --- | --- |
| fisico_capex_menos_30_pct | 63,415.96 |
| fisico_capex_mas_30_pct | 90,118.67 |
| fisico_electricidad_012 | 75,446.38 |
| fisico_electricidad_025 | 78,308.40 |
| cloud_consumo_menos_20_pct | 46,843.13 |
| cloud_consumo_mas_20_pct | 64,574.70 |
| cloud_si_az_costase_002_usd_gb | 57,148.91 |

Los alcances, exclusiones y referencias están en [comparación técnica y económica](../../docs/COMPARACION_TECNICA_Y_ECONOMICA.md).
