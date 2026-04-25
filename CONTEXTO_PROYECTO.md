# Contexto del proyecto — Escuelas y personajes (Tamaulipas)

**Fecha de creación:** 24 abril 2026
**Estado:** análisis y página local completados
**Carpeta raíz:** `/Users/raulquilantan/Desktop/AI/Escuelas y personajes/`

---

## Qué es esto

Análisis de las **3,476 escuelas públicas de Tamaulipas** que llevan el nombre de una persona o personaje, partiendo del CSV oficial clasificado por la Secretaría de Educación de Tamaulipas. El objetivo: descubrir quién está dentro del aula antes de que entren los niños — qué memoria heredan, qué nombres se repiten, qué ocupaciones, qué géneros, qué orígenes.

Es un proyecto hermano del [Atlas de los Héroes de Tamaulipas](../atlas-heroes-tamaulipas/) (microsite Next.js que cubre las 7,818 escuelas totales). Aquí trabajamos sólo con el subconjunto de planteles con nombre de persona/personaje y el resultado se entrega como una **página HTML estática** que comparte el lenguaje visual del atlas pero vive sola, en local, sin dependencias de build.

---

## Fuente de verdad

- **Principal:** `escuelas_con_nombre_de_persona_o_personaje.csv` — 3,476 filas, 22 columnas, exportadas de la SET. Columnas clave para el análisis: `nombre`, `nombre_normalizado`, `criterio_clasificacion`, `municipio`, `subcategoria`.
- **Apoyo (no autoritativo):** `mapeo_imagenes.md` — describe los 20 retratos ya generados para el atlas, con metadatos curados (género, ocupación, origen, época). Útil como semilla pero **no como fuente de verdad de conteos** (sus cifras vienen de un dataset distinto, las 7,818 escuelas, y por tanto son mayores que las del CSV de este proyecto).

> **Regla**: si hay discrepancia entre el CSV y el MD, gana el CSV. El MD sólo se usa para identificar a los personajes que ya tienen retrato y para heredar el lenguaje visual.

---

## Cómo se hizo el análisis

### 1. Extracción de nombres

`extraer_personas.py` lee el CSV y aprovecha la columna `criterio_clasificacion`, que ya identifica el patrón por el cual cada escuela fue clasificada como "con nombre de persona". Hay 7 tipos de criterio:

| Tipo | Casos | Estrategia |
|---|---:|---|
| nombre propio reconocido | 1,322 | Usar el nombre capturado tal cual |
| nombre de pila detectado | 1,142 | Limpiar `nombre_normalizado` (quitar descriptores y títulos) |
| título/honorífico seguido de nombre | 603 | Igual que arriba, anclado por el título |
| personaje/colectivo heroico o ficticio | 174 | Bucket "concepto" — analizado aparte |
| apellido/alias de persona reconocido | 120 | Limpiar y mapear con tabla de aliases |
| figura religiosa/personaje | 78 | Bucket "religioso" — analizado aparte |
| nombre propio único | 23 | Usar tal cual (Cuauhtémoc, etc.) |
| figura religiosa | 14 | Bucket "religioso" |

### 2. Normalización por aliases

Las variantes ortográficas y nombres parciales se unificaron contra un nombre canónico. Ejemplos:

- `BENITO JUAREZ`, `LIC BENITO JUAREZ`, `BENITO JUAREZ GARCIA`, `JUAREZ` → **BENITO JUAREZ**
- `LAZARO CARDENAS`, `LAZARO CARDENAS DEL RIO`, `CARDENAS DEL RIO` → **LAZARO CARDENAS DEL RIO**
- `LA CORREGIDORA`, `CORREGIDORA`, `JOSEFA ORTIZ`, `JOSEFA ORTIZ DOMINGUEZ` → **JOSEFA ORTIZ DE DOMINGUEZ**
- `CRI CRI`, `GABILONDO SOLER` → **FRANCISCO GABILONDO SOLER**

La tabla completa vive en `extraer_personas.py` (`CANONICAL_ALIASES`).

### 3. Desambiguación

- "La Corregidora" se reclasifica de concepto a persona (Josefa Ortiz). Suma 67 escuelas en lugar de 38, llevándola al puesto 3.
- "Cri Cri" se reclasifica de concepto a persona (Francisco Gabilondo Soler).
- "Niños Héroes", "Insurgentes", "Mártires de la Revolución", "Libertadores" se mantienen como conceptos colectivos.
- "Don Bosco", "Jesús", "San Juan" y similares se aíslan en bucket religioso.

### 4. Enriquecimiento manual del top 10

Sólo el **top 10** se enriqueció con datos verificables uno a uno (género, fechas de nacimiento/muerte, ocupación, lugar de origen, forma de muerte, época). El resto del ranking aparece sin enriquecer, sólo con conteos.

---

## Resultados clave

### Top 10 individual

| # | Persona | Escuelas | Municipios | Género | Origen | Ocupación | Época |
|--:|---|--:|--:|---|---|---|---|
| 01 | Benito Juárez | 87 | 33 | H | Oaxaca · MX | Político | Reforma |
| 02 | Miguel Hidalgo y Costilla | 68 | 29 | H | Guanajuato · MX | Religioso/militar | Independencia |
| 03 | Josefa Ortiz de Domínguez | 67 | 31 | M | Michoacán · MX | Política | Independencia |
| 04 | Emiliano Zapata | 66 | 30 | H | Morelos · MX | Militar | Revolución |
| 05 | Francisco I. Madero | 55 | 26 | H | Coahuila · MX | Político | Revolución |
| 06 | Lázaro Cárdenas del Río | 52 | 23 | H | Michoacán · MX | Político/militar | Posrevolución |
| 07 | **Lauro Aguirre** | 46 | 24 | H | **Tamaulipas · MX** | Educador | Porfiriato |
| 08 | José María Morelos y Pavón | 45 | 20 | H | Michoacán · MX | Religioso/militar | Independencia |
| 09 | Justo Sierra Méndez | 45 | 24 | H | Campeche · MX | Educador | Porfiriato |
| 10 | Vicente Guerrero | 38 | 21 | H | Guerrero · MX | Militar/político | Independencia |

**Suma top 10:** 569 escuelas = 17.5% de las 3,243 atribuciones a personas, o 1 de cada 6 fachadas.

### Cinco hallazgos

1. **El panteón cabe en una mano.** 10 nombres concentran el 17.5% del imaginario.
2. **El homenaje exige ausencia.** 0/10 vivos. 5/10 murieron asesinados o fusilados (Hidalgo, Morelos, Guerrero, Madero, Zapata).
3. **El tamaulipeco no se mira al espejo.** Sólo Lauro Aguirre representa al estado en el top 10. En top 20: + Estefanía Castañeda y Alberto Carrera Torres.
4. **La escuela se llama soldado, no maestro.** 4 militares + 4 políticos vs 2 educadores reales. Los pedagogos del top 20 (Montessori, Mistral, Piaget, Vasconcelos) son en su mayoría extranjeros.
5. **Juárez es el único ubicuo.** Aparece en 33 de 43 municipios. El resto del top 10 vive concentrado en menos de 25.

### Top conceptos colectivos
Niños Héroes (42), Insurgentes (12), Hermanos… (10), Mártires de la Revolución (10), Héroe de Nacozari (6), Héroes de Chapultepec (6), Libertadores (4).

### Top figuras religiosas
Jesús (34), San Juan (8), Don Bosco (5), San José (5), San Miguel (4), Santa Lucía (4).

---

## Lenguaje visual

El HTML reproduce el "whitepaper editorial" del Atlas de los Héroes de Tamaulipas:

- **Paleta:** ink `#0A0A0A`, paper `#FFFFFF`, accent rojo `#E63946`, muted `#6B7280`
- **Tipografía:** Cormorant Garamond (serif, titulares) + Inter (sans, cuerpo)
- **Único acento de color:** la letra **"T"** itálica roja y un puñado de remates editoriales (puntos al final de titulares, números de hallazgo)
- **Retratos:** estilo ink + gray hatching con un sello "T" rojo en cada uno (heredados del atlas)
- **Layout:** columna de lectura máx 72ch, secciones de 6/9 rem, separadores sutiles, dropcaps, fade-up al scroll, animación reducida si el sistema lo pide
- **Sin frameworks:** HTML + CSS embebido + ~10 líneas de JS para el IntersectionObserver

---

## Archivos del proyecto

```
Escuelas y personajes/
├── escuelas_con_nombre_de_persona_o_personaje.csv  # fuente principal (no editar)
├── mapeo_imagenes.md                                # contexto de fotos del atlas
├── extraer_personas.py                              # pipeline: CSV → rankings
├── ranking_personas.csv                             # output: ranking completo de personas
├── ranking_conceptos.csv                            # output: conceptos colectivos
├── ranking_religiosos.csv                           # output: figuras religiosas
├── index.html                                       # la página final, autocontenida
├── imagenes/                                        # 11 retratos copiados del atlas
│   ├── 00-hero-fachada.png
│   ├── 01-juarez.png … 19-sierra-justo.png
└── CONTEXTO_PROYECTO.md                             # este archivo
```

---

## Cómo correr la página en local

Ya configurada en `~/.claude/launch.json` como `escuelas-personajes` en puerto 8090. Para servir manualmente:

```bash
cd "/Users/raulquilantan/Desktop/AI/Escuelas y personajes"
python3 -m http.server 8090
# abrir http://localhost:8090/
```

Para regenerar los rankings tras editar `extraer_personas.py`:

```bash
python3 extraer_personas.py
```

---

## Pendientes / posibles extensiones

- **Top 20–30 enriquecido**: incluir Montessori, Mistral, Piaget, Estefanía Castañeda, Alberto Carrera Torres, Vasconcelos. Habilitaría secciones nuevas: "Cinco mujeres del canon", "Pedagogos importados", "Tamaulipecos del top 30".
- **Mapa por municipio**: cruzar `municipio × persona` para visualizar qué nombre domina cada plaza (Reynosa, Matamoros, Victoria…). Datos ya calculados en el script auxiliar; falta integrar al HTML.
- **Línea de vida**: graficar las décadas de nacimiento del top 30 sobre una línea de tiempo (Independencia → contemporáneo). Confirmaría visualmente que casi todos nacieron antes de 1900.
- **Enriquecimiento masivo**: usar Wikidata para clasificar las 1,175 personas distintas por género y origen, y reportar % global, no sólo del top 10. Existe un pipeline en `atlas-heroes-tamaulipas/scripts/` que ya hace algo así para las 7,818 escuelas — adaptable.
- **Versión publicable**: empaquetar `index.html` + `imagenes/` y subir a un host estático (Vercel, GitHub Pages) si se quiere salir del local.

---

## Decisiones de diseño que deben preservarse

- El CSV es la fuente de verdad. No mezclar conteos con `personajes.json` del atlas (cubre dataset distinto).
- Conceptos colectivos y figuras religiosas se reportan **aparte**. No se suman al ranking individual.
- "La Corregidora" se fusiona con Josefa Ortiz (es alias, no concepto) — confirmado en sesión.
- Estilo visual hereda del atlas exactamente; cualquier cambio cromático rompe la familia.
- Página debe correr en local sin build. Nada de Node, nada de bundlers.
