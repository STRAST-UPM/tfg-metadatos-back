# QUÉ ES: la puerta de entrada del back.
#
# Una API es como la ventanilla de una oficina: la página web pide algo y aquí se
# recoge la petición, se encarga el trabajo a quien sabe hacerlo y se devuelve la
# respuesta. Hay dos ventanillas:
#   /health   -> "¿estás ahí?"  (la usa la bombilla de la web)
#   /generar  -> "te doy un archivo, devuélveme sus metadatos"

import tempfile
import uuid
from pathlib import Path
from shutil import copyfileobj

from fastapi import FastAPI, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from formatos import corregir_tipos, en_todos_los_formatos
from src.modules.metadata_generation_pipeline import MetadataGenerationPipeline
from validacion import validar

app = FastAPI(title="Generador de metadatos DCAT-AP")

# Por seguridad, los navegadores no dejan que una web hable con otra dirección si
# esta no lo permite. Aquí lo permitimos, porque la web y el back están separados.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

generador = MetadataGenerationPipeline()   # el de Pilar, sin cambios


@app.get("/health")
def health():
    return {"status": "ok"}


# Recibe el archivo y, si está publicado en algún sitio, su dirección web.
# El código 422 significa "he entendido la petición, pero algo de lo enviado no vale".
@app.post("/generar")
def generar(archivo: UploadFile, url: str = Form("")):
    # 1. Comprobamos lo que nos han enviado
    if url and not url.startswith(("http://", "https://")):
        raise HTTPException(422, "La dirección debe empezar por http:// o https://")
    nombre = Path((archivo.filename or "").replace("\\", "/")).name   # solo el nombre, sin carpetas
    if not nombre:
        raise HTTPException(422, "El archivo no tiene nombre")

    # Cada dataset necesita un identificador único. Si está publicado, sirve su
    # dirección; si no, creamos un código que no se repite.
    identificador = url or f"urn:uuid:{uuid.uuid4()}"

    # 2. Guardamos el archivo en una carpeta que se borra sola al terminar, porque
    #    el generador necesita leerlo del disco, y le pedimos los metadatos.
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / nombre
        with ruta.open("wb") as destino:
            copyfileobj(archivo.file, destino)
        try:
            gestor, _ = generador.build_manager(ruta, dataset_url=identificador, dataset_id=identificador)
            metadatos = gestor.generate_jsonld()
        except Exception as error:   # por ejemplo, un archivo dañado
            raise HTTPException(422, f"No se ha podido leer el archivo: {error}") from error

    # 3. El generador usa la fecha del archivo, que aquí es la del momento en que se
    #    ha subido. No es la fecha real de los datos, así que preferimos no ponerla.
    for elemento in metadatos["@graph"]:
        elemento.pop("dct:issued", None)
        elemento.pop("dct:modified", None)
        # Sin dirección web, tampoco decimos dónde se descarga: sería inventárselo
        if not url:
            for campo in ("dcat:accessURL", "dcat:downloadURL", "dcat:landingPage"):
                elemento.pop(campo, None)
    corregir_tipos(metadatos)

    # 4. Devolvemos lo que la web va a mostrar
    return {
        "formatos": en_todos_los_formatos(metadatos),
        "validacion": validar(metadatos),
    }