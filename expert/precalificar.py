#!/usr/bin/env python3
"""Precalificación de clientes de Expert Group.

Lee una ficha JSON (formato de expert/clientes/ejemplo.json), calcula los
indicadores de expert/precalificacion.md, asigna un semáforo y sugiere
productos y documentos faltantes.

Uso:
    python3 expert/precalificar.py expert/clientes/ejemplo.json
    python3 expert/precalificar.py expert/clientes/ejemplo.json --json

Es una estimación interna: no es una aprobación ni una oferta de crédito.
"""

import argparse
import json
import sys

VERDE, AMARILLO, ROJO = "verde", "amarillo", "rojo"

TASA_REF_MENSUAL = {"vivienda": 0.004}
TASA_REF_DEFECTO = 0.015

NECESIDADES = {
    "consumo", "vivienda", "capital_trabajo", "equipos", "licitacion",
    "facturas", "liquidez_activos", "expansion", "proyecto",
}

RECOMENDACIONES = {
    "consumo": {
        VERDE: ["Créditos de consumo"],
        AMARILLO: ["Créditos de consumo (con codeudor o consolidación de deudas)"],
        ROJO: ["Regularizar deudas antes de postular a crédito"],
    },
    "vivienda": {
        VERDE: ["Crédito hipotecario (banco)"],
        AMARILLO: ["Crédito hipotecario (mutuaria o con complemento de renta)"],
        ROJO: ["Ahorrar pie y regularizar deudas antes de postular"],
    },
    "capital_trabajo": {
        VERDE: ["Capital de trabajo"],
        AMARILLO: ["Capital de trabajo con garantía FOGAPE", "Factoring"],
        ROJO: ["Factoring", "Leaseback"],
    },
    "equipos": {
        VERDE: ["Leasing"],
        AMARILLO: ["Leasing"],
        ROJO: ["Leaseback (si tiene activos propios)"],
    },
    "licitacion": {
        VERDE: ["Boletas de garantía"],
        AMARILLO: ["Boletas de garantía con garantía adicional"],
        ROJO: ["Boletas de garantía con garantía en efectivo o vía fondo"],
    },
    "facturas": {
        VERDE: ["Factoring"],
        AMARILLO: ["Factoring"],
        ROJO: ["Factoring (sujeto a la calidad del deudor)"],
    },
    "liquidez_activos": {
        VERDE: ["Leaseback"],
        AMARILLO: ["Leaseback"],
        ROJO: ["Leaseback"],
    },
    "expansion": {
        VERDE: ["Inyección de capital"],
        AMARILLO: ["Inyección de capital"],
        ROJO: ["Inyección de capital (deuda estructurada)"],
    },
    "proyecto": {
        VERDE: ["Levantamiento de capitales"],
        AMARILLO: ["Levantamiento de capitales"],
        ROJO: ["Levantamiento de capitales"],
    },
}

DOCS_PERSONA = {
    "dependiente": ["cedula", "liquidaciones", "cotizaciones_afp", "informe_comercial"],
    "independiente": ["cedula", "declaracion_renta", "boletas_honorarios", "informe_comercial"],
}
DOCS_EMPRESA = [
    "carpeta_tributaria", "balances", "escritura_sociedad", "poderes",
    "certificado_tgr", "informe_comercial",
]
DOCS_POR_NECESIDAD = {
    "vivienda": ["tasacion"],
    "equipos": ["cotizacion_bien"],
    "licitacion": ["bases_licitacion"],
    "facturas": ["facturas"],
    "liquidez_activos": ["tasacion"],
    "expansion": ["plan_negocio"],
    "proyecto": ["plan_negocio", "tasacion"],
}

NOMBRES_DOCS = {
    "cedula": "Cédula de identidad",
    "liquidaciones": "Últimas liquidaciones de sueldo",
    "cotizaciones_afp": "Certificado de cotizaciones AFP (12 meses)",
    "declaracion_renta": "Declaraciones de renta (F22) de 2 años",
    "boletas_honorarios": "Boletas de honorarios (12 meses)",
    "carpeta_tributaria": "Carpeta tributaria electrónica SII",
    "balances": "Balances y estados de resultados (2 años)",
    "escritura_sociedad": "Escritura y vigencia de la sociedad",
    "poderes": "Poderes de representantes legales",
    "certificado_tgr": "Certificado de deuda TGR",
    "informe_comercial": "Informe comercial (Equifax/DICOM, CMF)",
    "plan_negocio": "Plan de negocio y proyecciones",
    "tasacion": "Tasación del activo o propiedad",
    "cotizacion_bien": "Cotización o factura proforma del bien",
    "bases_licitacion": "Bases de la licitación o contrato",
    "facturas": "Facturas electrónicas cedibles",
}


def cuota_francesa(monto, tasa_mensual, plazo_meses):
    """Cuota fija mensual (sistema francés)."""
    if not monto or not plazo_meses:
        return 0.0
    if tasa_mensual == 0:
        return monto / plazo_meses
    return monto * tasa_mensual / (1 - (1 + tasa_mensual) ** -plazo_meses)


def semaforo_mayor_mejor(valor, verde_min, amarillo_min):
    if valor >= verde_min:
        return VERDE
    if valor >= amarillo_min:
        return AMARILLO
    return ROJO


def semaforo_menor_mejor(valor, verde_max, amarillo_max):
    if valor <= verde_max:
        return VERDE
    if valor <= amarillo_max:
        return AMARILLO
    return ROJO


def pct(x):
    return f"{x * 100:.1f}%".replace(".", ",")


def clp(x):
    return "$" + f"{round(x):,}".replace(",", ".")


def evaluar(ficha):
    tipo = ficha.get("tipo")
    if tipo not in ("persona", "empresa"):
        raise ValueError("El campo 'tipo' debe ser 'persona' o 'empresa'.")

    necesidad = ficha.get("necesidad", {})
    tipo_nec = necesidad.get("tipo")
    if tipo_nec not in NECESIDADES:
        raise ValueError(
            f"necesidad.tipo debe ser uno de: {', '.join(sorted(NECESIDADES))}."
        )
    monto = float(necesidad.get("monto") or 0)
    plazo = int(necesidad.get("plazo_meses") or 0)
    deudas = ficha.get("deudas", {})
    garantias = ficha.get("garantias", {})

    indicadores = []
    alertas = []

    def agregar(nombre, valor_txt, estado, critico=False):
        indicadores.append(
            {"indicador": nombre, "valor": valor_txt, "estado": estado, "critico": critico}
        )

    tasa = TASA_REF_MENSUAL.get(tipo_nec, TASA_REF_DEFECTO)
    cuota_nueva = cuota_francesa(monto, tasa, plazo)

    if tipo == "persona":
        p = ficha.get("persona", {})
        renta = float(p.get("renta_liquida_mensual") or 0) + float(
            p.get("renta_complementaria") or 0
        )
        if renta <= 0:
            agregar("Renta líquida mensual", "sin información", ROJO, critico=True)
        else:
            cuotas = float(deudas.get("cuotas_mensuales") or 0)
            if tipo_nec == "vivienda":
                agregar(
                    "Dividendo / renta",
                    pct(cuota_nueva / renta),
                    semaforo_menor_mejor(cuota_nueva / renta, 0.25, 0.35),
                )
            carga = (cuotas + cuota_nueva) / renta
            agregar(
                "Carga financiera (con cuota nueva)",
                pct(carga),
                semaforo_menor_mejor(carga, 0.35, 0.50),
            )
        if tipo_nec == "vivienda":
            valor = float(garantias.get("valor_propiedad_objetivo") or 0)
            pie = float(garantias.get("pie_disponible") or 0)
            if valor > 0:
                agregar(
                    "Pie disponible",
                    pct(pie / valor),
                    semaforo_mayor_mejor(pie / valor, 0.20, 0.10),
                )
            else:
                alertas.append("Falta el valor de la propiedad objetivo para evaluar el pie.")
        antig = int(p.get("antiguedad_meses") or 0)
    else:
        e = ficha.get("empresa", {})
        ventas = float(e.get("ventas_anuales") or 0)
        ebitda = float(e.get("ebitda_anual") or 0)
        deuda = float(deudas.get("deuda_financiera_total") or 0)
        deuda_post = deuda + monto if tipo_nec in (
            "capital_trabajo", "equipos"
        ) else deuda
        if ventas > 0:
            r = deuda_post / ventas
            agregar(
                "Deuda financiera / ventas (con crédito nuevo)"
                if deuda_post != deuda else "Deuda financiera / ventas",
                pct(r),
                semaforo_menor_mejor(r, 0.30, 0.50),
            )
        else:
            agregar("Ventas anuales", "sin información", ROJO)
        if ebitda > 0:
            r = deuda_post / ebitda
            agregar(
                "Deuda financiera / EBITDA",
                f"{r:.1f}x".replace(".", ","),
                semaforo_menor_mejor(r, 3, 5),
            )
        else:
            agregar("EBITDA", "cero, negativo o sin información", ROJO)
        antig = int(e.get("antiguedad_meses") or 0)
        if tipo_nec in ("capital_trabajo", "facturas") and e.get("vende_a_credito"):
            alertas.append(
                "Vende a crédito: el factoring es una alternativa o complemento natural."
            )

    agregar(
        "Antigüedad",
        f"{antig} meses",
        semaforo_mayor_mejor(antig, 24, 12),
    )

    morosidad = deudas.get("morosidad", "ninguna")
    estado_mora = {"ninguna": VERDE, "aclarada": AMARILLO, "vigente": ROJO}.get(
        morosidad, AMARILLO
    )
    agregar("Comportamiento de pago", morosidad, estado_mora, critico=morosidad == "vigente")
    if deudas.get("deuda_tributaria"):
        agregar("Deuda tributaria (SII/TGR)", "sí", ROJO, critico=True)

    rojos = sum(1 for i in indicadores if i["estado"] == ROJO)
    amarillos = sum(1 for i in indicadores if i["estado"] == AMARILLO)
    criticos = any(i["critico"] for i in indicadores)

    if criticos or rojos >= 2:
        semaforo = ROJO
        perfil = "Perfil no bancario por ahora: priorizar alternativas fuera de la banca y regularizar."
    elif rojos == 1 or amarillos >= 2:
        semaforo = AMARILLO
        perfil = "Perfil mixto: banca con garantías o codeudor, con alternativa no bancaria."
    else:
        semaforo = VERDE
        perfil = "Perfil bancario: postular a bancos y comparar ofertas."

    productos = list(RECOMENDACIONES[tipo_nec][semaforo])
    if tipo == "empresa":
        tiene_activos = any(
            float(pr.get("valor") or 0) > float(pr.get("deuda") or 0)
            for pr in garantias.get("propiedades", [])
        ) or float(garantias.get("vehiculos_maquinaria") or 0) > 0
        if semaforo != VERDE and tiene_activos and "Leaseback" not in productos:
            productos.append("Leaseback")
        if (
            ficha.get("empresa", {}).get("vende_a_credito")
            and "Factoring" not in productos
            and tipo_nec in ("capital_trabajo",)
        ):
            productos.append("Factoring")
    productos = productos[:3]

    if tipo == "persona":
        situacion = ficha.get("persona", {}).get("situacion", "dependiente")
        requeridos = list(DOCS_PERSONA.get(situacion, DOCS_PERSONA["dependiente"]))
    else:
        requeridos = list(DOCS_EMPRESA)
    for d in DOCS_POR_NECESIDAD.get(tipo_nec, []):
        if d not in requeridos:
            requeridos.append(d)
    disponibles = set(ficha.get("documentos", []))
    faltantes = [d for d in requeridos if d not in disponibles]

    return {
        "cliente": ficha.get("nombre", "(sin nombre)"),
        "tipo": tipo,
        "necesidad": tipo_nec,
        "monto": monto,
        "plazo_meses": plazo,
        "cuota_referencial": round(cuota_nueva),
        "tasa_referencial_mensual": tasa,
        "indicadores": indicadores,
        "semaforo": semaforo,
        "perfil": perfil,
        "productos_sugeridos": productos,
        "documentos_faltantes": faltantes,
        "alertas": alertas,
    }


ICONO = {VERDE: "🟢", AMARILLO: "🟡", ROJO: "🔴"}


def imprimir(r):
    print(f"Precalificación Expert Group: {r['cliente']} ({r['tipo']})")
    print(f"Necesidad: {r['necesidad']} por {clp(r['monto'])} a {r['plazo_meses']} meses")
    if r["cuota_referencial"]:
        print(
            f"Cuota referencial: {clp(r['cuota_referencial'])} "
            f"(tasa ejercicio {pct(r['tasa_referencial_mensual'])} mensual, no es oferta)"
        )
    print("\nIndicadores:")
    for i in r["indicadores"]:
        print(f"  {ICONO[i['estado']]} {i['indicador']}: {i['valor']}")
    print(f"\nSemáforo: {ICONO[r['semaforo']]} {r['semaforo'].upper()}")
    print(r["perfil"])
    print("\nProductos sugeridos:")
    for p in r["productos_sugeridos"]:
        print(f"  - {p}")
    if r["documentos_faltantes"]:
        print("\nDocumentos que faltan:")
        for d in r["documentos_faltantes"]:
            print(f"  - {NOMBRES_DOCS.get(d, d)}")
    if r["alertas"]:
        print("\nNotas:")
        for a in r["alertas"]:
            print(f"  - {a}")
    print(
        "\nEstimación interna, sujeta a evaluación de cada entidad. "
        "Contacto: WhatsApp +56 9 7406 5499 · contacto@expertgroup.cl"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Precalifica una ficha de cliente.")
    parser.add_argument("ficha", help="Ruta al archivo JSON del cliente")
    parser.add_argument("--json", action="store_true", help="Salida en JSON")
    args = parser.parse_args(argv)

    try:
        with open(args.ficha, encoding="utf-8") as f:
            ficha = json.load(f)
        resultado = evaluar(ficha)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        imprimir(resultado)
    return 0


if __name__ == "__main__":
    sys.exit(main())
