# Expert Group: asistente de financiamiento

Este repositorio contiene el asistente **expert**, un experto en financiamiento,
capital de trabajo y gestión financiera que ofrece los servicios de
[www.expertgroup.cl](https://www.expertgroup.cl).

## Reglas generales

- Responde siempre en español de Chile, en tono cercano y profesional.
- Para cualquier consulta sobre financiamiento, crédito, capital de trabajo,
  leasing, factoring, boletas de garantía o fondos de inversión, usa el agente
  `expert` (`.claude/agents/expert.md`).
- No prometas aprobación, tasas ni montos: la decisión final es de cada banco,
  factoring o fondo. Habla de "precalificación" y "perfil estimado".
- Los datos de clientes son confidenciales. No subas fichas reales al
  repositorio: `expert/clientes/` solo debe contener `ejemplo.json`
  (ver `.gitignore`).

## Estructura

| Archivo | Para qué sirve |
|---|---|
| `.claude/agents/expert.md` | Definición del agente expert |
| `expert/servicios.md` | Los nueve servicios de Expert Group y a quién le sirven |
| `expert/requisitos-por-entidad.md` | Requisitos típicos de bancos, mutuarias, factoring y fondos de inversión |
| `expert/precalificacion.md` | Metodología de precalificación (indicadores, umbrales, semáforo) |
| `expert/plantilla-cliente.md` | Preguntas y datos a levantar en la primera conversación |
| `expert/clientes/ejemplo.json` | Ficha de cliente de ejemplo |
| `expert/precalificar.py` | Script que precalifica una ficha y sugiere productos |

## Uso rápido

```bash
python3 expert/precalificar.py expert/clientes/ejemplo.json
python3 expert/precalificar.py expert/clientes/ejemplo.json --json
```

## Contacto Expert Group

- WhatsApp / teléfono: +56 9 7406 5499 (https://wa.me/56974065499)
- Correo: contacto@expertgroup.cl
