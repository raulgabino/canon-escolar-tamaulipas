# El canon escolar de Tamaulipas

Whitepaper editorial sobre las **3,476 escuelas de Tamaulipas con nombre de persona o personaje**. Análisis de quién está en la fachada de los planteles públicos y particulares del estado: género, ocupación, época histórica, nacionalidad y origen regional.

> Diez nombres concentran 590 menciones — uno de cada seis planteles.

## Estructura

- `index.html` — la página, autocontenida (HTML + CSS + JS inline)
- `imagenes/` — 11 retratos editoriales (estilo ink + hatching)
- `extraer_personas.py` — pipeline de extracción y normalización
- `escuelas_con_nombre_de_persona_o_personaje.csv` — dataset filtrado (fuente: Atlas Digital SET Tamaulipas, scraping)
- `ranking_*.csv` — outputs del pipeline (personas, conceptos colectivos, figuras religiosas)
- `CONTEXTO_PROYECTO.md` — contexto, decisiones metodológicas y hallazgos

## Correr en local

```bash
python3 -m http.server 8090
# abrir http://localhost:8090/
```

## Autoría

Análisis y diseño: **Raúl Gabino Quilantán** · raulgabino@gmail.com · Tamaulipas · 2026.
