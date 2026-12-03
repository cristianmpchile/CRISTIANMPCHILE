# Metodología de precalificación

La precalificación es una **estimación interna** para orientar al cliente y
elegir la entidad correcta. No es una aprobación. El script
`expert/precalificar.py` aplica estas reglas a una ficha JSON.

## Indicadores

| Indicador | Fórmula | Verde | Amarillo | Rojo |
|---|---|---|---|---|
| Carga financiera (persona) | cuotas mensuales actuales + cuota nueva estimada, sobre renta líquida mensual | ≤ 35% | 35% a 50% | > 50% |
| Dividendo / renta (hipotecario) | dividendo estimado sobre renta líquida | ≤ 25% | 25% a 35% | > 35% |
| Pie hipotecario | pie disponible sobre valor de la propiedad | ≥ 20% | 10% a 20% | < 10% |
| Deuda financiera / ventas anuales (empresa) | deuda financiera total sobre ventas de 12 meses | ≤ 30% | 30% a 50% | > 50% |
| Deuda financiera / EBITDA (empresa) | deuda financiera total sobre EBITDA anual | ≤ 3 | 3 a 5 | > 5 o EBITDA ≤ 0 |
| Antigüedad | meses de actividad o de empleo | ≥ 24 | 12 a 23 | < 12 |
| Comportamiento | morosidad en DICOM, CMF o TGR | sin morosidad | aclarada | vigente |

La cuota nueva estimada se calcula con una tasa referencial mensual
(por defecto 1,5% para consumo y empresas, 0,4% para hipotecario) solo como
ejercicio; no es una tasa ofrecida.

## Semáforo general

- **Verde (perfil bancario):** ningún indicador en rojo y como máximo uno en
  amarillo. Ir a bancos y comparar ofertas.
- **Amarillo (perfil mixto):** sin rojos críticos pero con dos o más amarillos.
  Ir a bancos con garantías (FOGAPE, aval, codeudor) y tener factoring o
  mutuaria como alternativa.
- **Rojo (perfil no bancario):** morosidad vigente o dos o más rojos. Priorizar
  factoring, leaseback o fondos de inversión, y un plan para regularizar.

## Recomendación de productos

El script sugiere productos según la necesidad declarada y el perfil:

| Necesidad | Verde | Amarillo | Rojo |
|---|---|---|---|
| consumo | Créditos de consumo | Créditos de consumo (con codeudor o consolidación) | Regularizar deudas antes de postular |
| vivienda | Crédito hipotecario (banco) | Crédito hipotecario (mutuaria) | Ahorrar pie y regularizar |
| capital_trabajo | Capital de trabajo | Capital de trabajo con FOGAPE + Factoring | Factoring, Leaseback |
| equipos | Leasing | Leasing | Leaseback (si tiene activos) |
| licitacion | Boletas de garantía | Boletas de garantía con garantía adicional | Boletas con garantía en efectivo o fondo |
| facturas | Factoring | Factoring | Factoring (según calidad del deudor) |
| liquidez_activos | Leaseback | Leaseback | Leaseback |
| expansion | Inyección de capital | Inyección de capital | Inyección de capital (deuda estructurada) |
| proyecto | Levantamiento de capitales | Levantamiento de capitales | Levantamiento de capitales |

## Documentos faltantes

El script compara los documentos marcados como disponibles en la ficha con los
documentos base de `requisitos-por-entidad.md` y lista los que faltan.
