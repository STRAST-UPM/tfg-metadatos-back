# Back: el motor de la herramienta

Recibe un archivo de datos y devuelve su ficha descriptiva (sus *metadatos*):
título, descripción, formato, fechas... La ficha sigue DCAT-AP, el estándar
europeo para describir datos.

El back no se ve. La página web (el *front*) le envía el archivo y él responde.

## Qué pasa cuando llega un archivo

1. `api.py` lo recibe.
2. El generador de Pilar lo lee y crea la ficha.
3. `formatos.py` la escribe en tres formatos.
4. `validacion.py` comprueba si sigue las normas europeas.
5. `api.py` lo devuelve todo a la web.

## Dónde está cada cosa

| Archivo | Para qué sirve |
|---|---|
| `code/api.py` | La puerta de entrada: recibe las peticiones de la web |
| `code/formatos.py` | Escribe la ficha en JSON-LD, Turtle o RDF/XML |
| `code/validacion.py` | Comprueba si la ficha sigue las normas de DCAT-AP |
| `code/src/` | El generador original, de Pilar. No se modifica |
| `code/main.py` | Usa el generador original desde la terminal, sin web |
| `code/compare_metadata.py` | Comparador original, por carpetas |
| `requirements.txt` | Programas de otras personas que necesitamos |
| `Dockerfile` | La receta para empaquetar todo y que funcione en cualquier ordenador |

Dentro de `code/src/`:

| Carpeta | Para qué sirve |
|---|---|
| `extractors/` | Un lector por tipo de archivo: CSV, JSON, Excel... |
| `components/` | Completa la ficha: idioma, organismo que publica, códigos oficiales |
| `data_models/` | Las casillas que tiene la ficha |
| `modules/` | Dirige el proceso, paso a paso |

## Autoría

El generador de `code/src/`, `main.py` y `compare_metadata.py` es de Pilar.
Este proyecto parte de su trabajo y lo usa como base de comparación.