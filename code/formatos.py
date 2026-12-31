# QUÉ ES: el traductor. Los mismos metadatos se pueden guardar en tres formatos,
# igual que un texto se puede guardar en Word o en PDF: cambia el archivo, no lo
# que dice. La traducción la hace rdflib, una librería ya existente.

import json

from rdflib import Graph

# nombre que usamos nosotros -> nombre que usa rdflib
OTROS_FORMATOS = {"turtle": "turtle", "rdfxml": "pretty-xml"}


# Carga los metadatos en rdflib, que los entiende como una red de datos conectados
def cargar(metadatos: dict) -> Graph:
    return Graph().parse(data=json.dumps(metadatos), format="json-ld")


# Devuelve los metadatos escritos en los tres formatos
def en_todos_los_formatos(metadatos: dict) -> dict[str, str]:
    grafo = cargar(metadatos)
    textos = {"jsonld": json.dumps(metadatos, ensure_ascii=False, indent=2)}
    for nombre, nombre_rdflib in OTROS_FORMATOS.items():
        textos[nombre] = grafo.serialize(format=nombre_rdflib)
    return textos


# DCAT-AP exige decir de qué tipo son dos datos, y el generador no lo hace.
# Los valores no cambian: solo se les añade la etiqueta que falta.
def corregir_tipos(metadatos: dict) -> None:
    metadatos["@context"]["xsd"] = "http://www.w3.org/2001/XMLSchema#"
    for elemento in metadatos["@graph"]:
        if "dcat:byteSize" in elemento:       # el tamaño: un número que no puede ser negativo
            elemento["dcat:byteSize"] = {
                "@value": str(elemento["dcat:byteSize"]), "@type": "xsd:nonNegativeInteger"}
        if "spdx:checksumValue" in elemento:  # la huella: un número en hexadecimal
            elemento["spdx:checksumValue"]["@type"] = "xsd:hexBinary"