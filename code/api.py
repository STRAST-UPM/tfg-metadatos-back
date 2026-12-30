# nuevo respecto al de pilar: permite usar el generador desde la web

import tempfile
from pathlib import Path
from shutil import copyfileobj

from fastapi import FastAPI, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

# el generador de pilar, sin modificar
from src.modules.metadata_generation_pipeline import MetadataGenerationPipeline

app = FastAPI(title="Generador de metadatos DCAT-AP")

# deja que el front, que está en otra dirección (otro puerto), pueda llamar a esta API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

generador = MetadataGenerationPipeline()


# la web la usa para saber si el back está encendido
@app.get("/health")
def health():
    return {"status": "ok"}


# recibe un dataset y devuelve sus metadatos DCAT-AP en JSON-LD
@app.post("/generar")
def generar(archivo: UploadFile, url: str = Form()):
    if not url.startswith(("http://", "https://")):
        raise HTTPException(422, "La URL debe empezar por http:// o https://")

    # nos quedamos solo con el nombre, por si llega con una ruta delante
    nombre = Path((archivo.filename or "").replace("\\", "/")).name
    if not nombre:
        raise HTTPException(422, "El archivo no tiene nombre")

    # el generador lee archivos del disco: guardamos el recibido en una carpeta
    # temporal, con su nombre original, que se borra sola al terminar
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / nombre
        with ruta.open("wb") as destino:
            copyfileobj(archivo.file, destino)
        try:
            gestor, _ = generador.build_manager(ruta, dataset_url=url, dataset_id=url)
            metadatos = gestor.generate_jsonld()
        except Exception as error:
            # por ejemplo, un archivo dañado o que no está en UTF-8
            raise HTTPException(422, f"No se ha podido leer el archivo: {error}") from error

    # el generador toma las fechas del archivo en disco, que aquí serían las de la
    # subida y no las del dataset: mejor no darlas que dar unas falsas
    for nodo in metadatos["@graph"]:
        nodo.pop("dct:issued", None)
        nodo.pop("dct:modified", None)

    return metadatos