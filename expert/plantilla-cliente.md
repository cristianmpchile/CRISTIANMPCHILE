# Plantilla de levantamiento de cliente

Usa esta plantilla en la primera conversación. Pregunta de a pocas cosas. Al
terminar, guarda la ficha como `expert/clientes/<rut-o-alias>.json` con el
formato de `ejemplo.json` y ejecuta `expert/precalificar.py`.

> Los archivos de clientes reales están excluidos del repositorio por
> `.gitignore`. Nunca los subas.

## 1. Identificación

| Campo JSON | Pregunta |
|---|---|
| `nombre` | ¿Cómo te llamas o cómo se llama la empresa? |
| `tipo` | ¿Es para ti como persona (`persona`) o para tu empresa (`empresa`)? |
| `rut` | RUT (opcional en la primera conversación) |
| `contacto.telefono`, `contacto.email` | ¿Cómo te contactamos? |
| `region` | ¿En qué región estás? |

## 2. Necesidad

| Campo JSON | Pregunta |
|---|---|
| `necesidad.tipo` | ¿Para qué necesitas el dinero? Uno de: `consumo`, `vivienda`, `capital_trabajo`, `equipos`, `licitacion`, `facturas`, `liquidez_activos`, `expansion`, `proyecto` |
| `necesidad.monto` | ¿Cuánto necesitas? (CLP) |
| `necesidad.plazo_meses` | ¿En cuánto tiempo te gustaría pagarlo? |
| `necesidad.urgencia` | ¿Para cuándo lo necesitas? |
| `necesidad.descripcion` | Cuéntame un poco más |

## 3. Ingresos y actividad

**Persona**
| Campo JSON | Pregunta |
|---|---|
| `persona.situacion` | `dependiente` o `independiente` |
| `persona.renta_liquida_mensual` | ¿Cuál es tu renta líquida mensual? |
| `persona.antiguedad_meses` | ¿Cuánto tiempo llevas en tu trabajo o actividad? |
| `persona.renta_complementaria` | ¿Alguien puede complementar renta (cónyuge, codeudor)? |

**Empresa**
| Campo JSON | Pregunta |
|---|---|
| `empresa.giro` | ¿A qué se dedica la empresa? |
| `empresa.antiguedad_meses` | ¿Desde cuándo opera (inicio de actividades)? |
| `empresa.ventas_anuales` | Ventas de los últimos 12 meses (según F29) |
| `empresa.ebitda_anual` | Resultado operacional más depreciación aproximado |
| `empresa.trabajadores` | Número de trabajadores |
| `empresa.vende_a_credito` | ¿Vendes con factura a 30, 60 o 90 días? |
| `empresa.principales_clientes` | ¿Quiénes son tus principales clientes? |

## 4. Deudas y comportamiento

| Campo JSON | Pregunta |
|---|---|
| `deudas.deuda_financiera_total` | ¿Cuánto debes hoy en total a bancos y financieras? |
| `deudas.cuotas_mensuales` | ¿Cuánto pagas al mes en cuotas? |
| `deudas.morosidad` | ¿Tienes deudas atrasadas? `ninguna`, `aclarada` o `vigente` |
| `deudas.deuda_tributaria` | ¿Debes algo al SII o a la Tesorería? (true/false) |

## 5. Garantías y activos

| Campo JSON | Pregunta |
|---|---|
| `garantias.propiedades` | Lista de propiedades con `valor` y `deuda` |
| `garantias.vehiculos_maquinaria` | Valor aproximado de vehículos y maquinaria propios |
| `garantias.pie_disponible` | Para hipotecario o leasing: ¿cuánto pie tienes? |
| `garantias.valor_propiedad_objetivo` | Para hipotecario: valor de la propiedad que quieres |
| `garantias.aval` | ¿Hay socios o familiares dispuestos a ser aval? (true/false) |

## 6. Documentos disponibles

Marca en `documentos` los que el cliente ya tiene: `cedula`, `liquidaciones`,
`cotizaciones_afp`, `declaracion_renta`, `boletas_honorarios`,
`carpeta_tributaria`, `balances`, `escritura_sociedad`, `poderes`,
`certificado_tgr`, `informe_comercial`, `plan_negocio`, `tasacion`,
`cotizacion_bien`, `bases_licitacion`, `facturas`.

## 7. Cierre

- Explica el resultado de la precalificación.
- Recomienda uno o dos caminos.
- Lista los documentos que faltan.
- Acuerda el siguiente paso y deja el contacto: WhatsApp +56 9 7406 5499,
  contacto@expertgroup.cl.
