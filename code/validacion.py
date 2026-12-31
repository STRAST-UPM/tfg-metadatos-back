# QUÉ ES: el corrector. Comprueba si los metadatos siguen las normas de DCAT-AP.
#
# Las normas no las hemos escrito nosotros: son los archivos oficiales de la
# Comisión Europea (versión 3.0.1), que el Dockerfile descarga en la carpeta shacl/.
# SHACL es el lenguaje en el que están escritas y pyshacl, el programa que las aplica.

from pathlib import Path

from pyshacl import validate
from rdflib import RDF, SH, Graph

from formatos import cargar

CARPETA = Path(__file__).parent / "shacl"
OBLIGATORIAS = Graph().parse(CARPETA / "shapes.ttl")
RECOMENDADAS = Graph().parse(CARPETA / "shapes_recommended.ttl")


# Devuelve dos listas: errores (incumple una norma) y avisos (se podría completar)
def validar(metadatos: dict) -> dict[str, list[str]]:
    grafo = cargar(metadatos)
    resultado = {
        "errores": revisar(grafo, OBLIGATORIAS),
        "avisos": revisar(grafo, RECOMENDADAS),
    }
    # Las normas oficiales solo revisan lo que hay; no notan que falte el catálogo entero
    if not any(elemento.get("@type") == "dcat:Catalog" for elemento in metadatos["@graph"]):
        resultado["avisos"].append("Falta el catálogo (dcat:Catalog), que la especificación pide a quien publica")
    return resultado


# Pasa las normas y escribe cada problema en una frase
def revisar(grafo: Graph, normas: Graph) -> list[str]:
    _, informe, _ = validate(grafo, shacl_graph=normas)
    problemas = set()
    for problema in informe.objects(None, SH.result):
        elemento = informe.value(problema, SH.focusNode)              # dónde está
        campo = informe.value(problema, SH.resultPath)                # en qué campo
        regla = informe.value(problema, SH.sourceConstraintComponent)  # qué norma incumple

        tipo = grafo.value(elemento, RDF.type)
        lugar = nombre_corto(grafo, tipo) if tipo else str(elemento)
        if campo:
            lugar += " › " + nombre_corto(grafo, campo)

        if regla == SH.MinCountConstraintComponent:
            problemas.add(f"{lugar}: falta")
        elif regla == SH.DatatypeConstraintComponent:
            problemas.add(f"{lugar}: el tipo de dato no es el que pide la norma")
        else:
            problemas.add(f"{lugar}: {informe.value(problema, SH.resultMessage)}")
    return sorted(problemas)


# "http://purl.org/dc/terms/title" -> "dct:title"
def nombre_corto(grafo: Graph, direccion) -> str:
    grafo.bind("dcatap", "http://data.europa.eu/r5r/")
    grafo.bind("dct", "http://purl.org/dc/terms/", replace=True)
    return grafo.namespace_manager.normalizeUri(direccion)