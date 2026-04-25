"""
Extrae el nombre de la persona/personaje de cada escuela usando criterio_clasificacion
y nombre_normalizado. Genera un ranking y separa conceptos colectivos / figuras religiosas.
"""
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

CSV_PATH = Path(__file__).parent / "escuelas_con_nombre_de_persona_o_personaje.csv"
OUT_DIR = Path(__file__).parent

SCHOOL_DESCRIPTORS = [
    "CENTRO DE EDUCACION MEDIA SUPERIOR A DISTANCIA",
    "CENTRO DE ESTUDIOS DE BACHILLERATO",
    "CENTRO DE BACHILLERATO TECNOLOGICO INDUSTRIAL Y DE SERVICIOS",
    "CENTRO DE BACHILLERATO TECNOLOGICO AGROPECUARIO",
    "CENTRO DE ATENCION MULTIPLE",
    "CENTRO DE EDUCACION BASICA PARA ADULTOS",
    "CENTRO EDUCATIVO",
    "CENTRO ESCOLAR",
    "CENTRO INFANTIL",
    "ESCUELA PREPARATORIA NOCTURNA",
    "ESCUELA PREPARATORIA",
    "ESCUELA SECUNDARIA TECNICA",
    "ESCUELA SECUNDARIA GENERAL",
    "ESCUELA SECUNDARIA",
    "ESCUELA PRIMARIA",
    "ESCUELA TELESECUNDARIA",
    "ESCUELA NORMAL",
    "ESCUELA",
    "JARDIN DE NIÑOS",
    "JARDIN DE NINOS",
    "INSTITUTO TECNOLOGICO",
    "INSTITUTO CULTURAL",
    "INSTITUTO",
    "COLEGIO DE BACHILLERES",
    "COLEGIO",
    "PREPARATORIA NOCTURNA",
    "PREPARATORIA",
    "PRIMARIA",
    "SECUNDARIA",
    "BACHILLERATO TECNICO",
    "BACHILLERATO",
    "FACULTAD DE",
    "FACULTAD",
    "UNIVERSIDAD",
    "PLANTEL CONALEP",
    "CONALEP",
    "ACADEMIA MILITARIZADA",
    "ACADEMIA",
    "VILLA EDUCARE",
    "GUARDERIA INFANTIL",
    "GUARDERIA",
    "ESTANCIA INFANTIL",
    "ESTANCIA",
    "EDUCACION INICIAL",
    "EDUCACION",
    "TELESECUNDARIA",
    "EMSAD",
    "CECYTE",
    "CBTIS",
    "CBTA",
    "CECATI",
    "CETIS",
]

TITLES = [
    "PROFESORA",
    "PROFESOR",
    "PROFA",
    "PROF",
    "LICENCIADA",
    "LICENCIADO",
    "LIC",
    "DOCTORA",
    "DOCTOR",
    "DRA",
    "DR",
    "MAESTRA",
    "MAESTRO",
    "MTRA",
    "MTRO",
    "GENERAL",
    "GRAL",
    "INGENIERA",
    "INGENIERO",
    "ING",
    "C P",
    "CP",
    "CAPITAN",
    "CAP",
    "TENIENTE",
    "TTE",
    "CORONEL",
    "CORONELA",
    "CRNL",
    "DON",
    "SR",
    "SRA",
    "Y",
]

# Filler words at the start
LEADING_FILLERS = ["NUEVA", "NUEVO", "EX", "PARTICULAR", "OFICIAL", "FEDERAL", "ESTATAL"]


def strip_descriptors(s: str) -> str:
    """Quita descriptores de tipo de escuela."""
    s = " " + s + " "
    # Sort by length desc to prefer longer matches
    for d in sorted(SCHOOL_DESCRIPTORS, key=len, reverse=True):
        s = re.sub(r"\b" + re.escape(d) + r"\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def strip_titles(s: str) -> str:
    """Quita títulos honoríficos."""
    s = " " + s + " "
    for t in sorted(TITLES, key=len, reverse=True):
        s = re.sub(r"\b" + re.escape(t) + r"\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def strip_numbers_and_clave(s: str) -> str:
    """Quita números, claves, romanos, A C, etc."""
    s = re.sub(r"\b\d+\b", " ", s)
    s = re.sub(r"\b[IVX]+\b", " ", s)
    s = re.sub(r"\bNUM\b", " ", s)
    s = re.sub(r"\bNO\b", " ", s)
    s = re.sub(r"\bA C\b", " ", s)
    s = re.sub(r"\bSC\b", " ", s)
    s = re.sub(r"\bSIGLO\b", " ", s)
    s = re.sub(r"\bDR\b", " ", s)
    s = re.sub(r"\bCLAVE\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def clean_name(s: str) -> str:
    """Pipeline completo de limpieza."""
    s = s.upper()
    s = strip_descriptors(s)
    s = strip_titles(s)
    s = strip_numbers_and_clave(s)
    # Strip leading fillers
    parts = s.split()
    while parts and parts[0] in LEADING_FILLERS:
        parts = parts[1:]
    # Strip "DE" / "DEL" / "LA" / "EL" at start
    while parts and parts[0] in ("DE", "DEL", "LA", "EL", "Y"):
        parts = parts[1:]
    return " ".join(parts).strip()


# Aliases canónicos: variantes que apuntan al mismo personaje.
CANONICAL_ALIASES = {
    # Independencia
    "BENITO JUAREZ": "BENITO JUAREZ",
    "BENITO JUAREZ GARCIA": "BENITO JUAREZ",
    "JUAREZ": "BENITO JUAREZ",
    "MIGUEL HIDALGO": "MIGUEL HIDALGO Y COSTILLA",
    "MIGUEL HIDALGO Y COSTILLA": "MIGUEL HIDALGO Y COSTILLA",
    "HIDALGO": "MIGUEL HIDALGO Y COSTILLA",
    "MIGUEL HIDALGO COSTILLA": "MIGUEL HIDALGO Y COSTILLA",
    "JOSE MARIA MORELOS": "JOSE MARIA MORELOS Y PAVON",
    "JOSE MARIA MORELOS Y PAVON": "JOSE MARIA MORELOS Y PAVON",
    "MORELOS": "JOSE MARIA MORELOS Y PAVON",
    "MORELOS Y PAVON": "JOSE MARIA MORELOS Y PAVON",
    "EMILIANO ZAPATA": "EMILIANO ZAPATA",
    "EMILIANO ZAPATA SALAZAR": "EMILIANO ZAPATA",
    "ZAPATA": "EMILIANO ZAPATA",
    "VICENTE GUERRERO": "VICENTE GUERRERO",
    "GUERRERO": "VICENTE GUERRERO",
    "VICENTE GUERRERO SALDAÑA": "VICENTE GUERRERO",
    "JOSEFA ORTIZ DE DOMINGUEZ": "JOSEFA ORTIZ DE DOMINGUEZ",
    "JOSEFA ORTIZ": "JOSEFA ORTIZ DE DOMINGUEZ",
    "ORTIZ DE DOMINGUEZ": "JOSEFA ORTIZ DE DOMINGUEZ",
    "JOSEFA ORTIZ DOMINGUEZ": "JOSEFA ORTIZ DE DOMINGUEZ",
    "LA CORREGIDORA": "JOSEFA ORTIZ DE DOMINGUEZ",
    "CORREGIDORA": "JOSEFA ORTIZ DE DOMINGUEZ",
    "CORREGIDORA DE QUERETARO": "JOSEFA ORTIZ DE DOMINGUEZ",
    "LEONA VICARIO": "LEONA VICARIO",
    "IGNACIO ALLENDE": "IGNACIO ALLENDE",
    "ALLENDE": "IGNACIO ALLENDE",
    # Reforma
    "IGNACIO ZARAGOZA": "IGNACIO ZARAGOZA",
    "ZARAGOZA": "IGNACIO ZARAGOZA",
    "MELCHOR OCAMPO": "MELCHOR OCAMPO",
    # Revolución
    "FRANCISCO I MADERO": "FRANCISCO I. MADERO",
    "FRANCISCO MADERO": "FRANCISCO I. MADERO",
    "MADERO": "FRANCISCO I. MADERO",
    "VENUSTIANO CARRANZA": "VENUSTIANO CARRANZA",
    "CARRANZA": "VENUSTIANO CARRANZA",
    "FRANCISCO VILLA": "FRANCISCO VILLA",
    "PANCHO VILLA": "FRANCISCO VILLA",
    "VILLA": "FRANCISCO VILLA",
    "ALVARO OBREGON": "ALVARO OBREGON",
    "OBREGON": "ALVARO OBREGON",
    "FELIPE CARRILLO PUERTO": "FELIPE CARRILLO PUERTO",
    "RICARDO FLORES MAGON": "RICARDO FLORES MAGON",
    "FLORES MAGON": "RICARDO FLORES MAGON",
    "BELISARIO DOMINGUEZ": "BELISARIO DOMINGUEZ",
    # Posrevolución
    "LAZARO CARDENAS": "LAZARO CARDENAS DEL RIO",
    "LAZARO CARDENAS DEL RIO": "LAZARO CARDENAS DEL RIO",
    "CARDENAS DEL RIO": "LAZARO CARDENAS DEL RIO",
    "CARDENAS": "LAZARO CARDENAS DEL RIO",
    "ADOLFO LOPEZ MATEOS": "ADOLFO LOPEZ MATEOS",
    "LOPEZ MATEOS": "ADOLFO LOPEZ MATEOS",
    "MIGUEL ALEMAN": "MIGUEL ALEMAN VALDES",
    "MIGUEL ALEMAN VALDES": "MIGUEL ALEMAN VALDES",
    "JOSE VASCONCELOS": "JOSE VASCONCELOS CALDERON",
    "JOSE VASCONCELOS CALDERON": "JOSE VASCONCELOS CALDERON",
    "VASCONCELOS": "JOSE VASCONCELOS CALDERON",
    "EMILIO PORTES GIL": "EMILIO PORTES GIL",
    "PORTES GIL": "EMILIO PORTES GIL",
    "PLUTARCO ELIAS CALLES": "PLUTARCO ELIAS CALLES",
    "MANUEL AVILA CAMACHO": "MANUEL AVILA CAMACHO",
    "AVILA CAMACHO": "MANUEL AVILA CAMACHO",
    "ALFREDO V BONFIL": "ALFREDO V. BONFIL",
    "ALFREDO BONFIL": "ALFREDO V. BONFIL",
    # Educadores / científicos / pensadores
    "JUSTO SIERRA": "JUSTO SIERRA MENDEZ",
    "JUSTO SIERRA MENDEZ": "JUSTO SIERRA MENDEZ",
    "LAURO AGUIRRE": "LAURO AGUIRRE",
    "ESTEFANIA CASTAÑEDA": "ESTEFANIA CASTAÑEDA",
    "ESTEFANIA CASTANEDA": "ESTEFANIA CASTAÑEDA",
    "ROSAURA ZAPATA": "ROSAURA ZAPATA",
    "JAIME NUNO": "JAIME NUNO",
    "FRANCISCO GONZALEZ BOCANEGRA": "FRANCISCO GONZALEZ BOCANEGRA",
    "GABINO BARREDA": "GABINO BARREDA",
    "IGNACIO RAMIREZ": "IGNACIO RAMIREZ",
    "IGNACIO MANUEL ALTAMIRANO": "IGNACIO MANUEL ALTAMIRANO",
    "JOSE MARIA LUIS MORA": "JOSE MARIA LUIS MORA",
    # Cultura / arte
    "AMADO NERVO": "AMADO NERVO",
    "RUBEN DARIO": "RUBEN DARIO",
    "JOSE MARTI": "JOSE MARTI",
    "MIGUEL DE CERVANTES": "MIGUEL DE CERVANTES SAAVEDRA",
    "MIGUEL DE CERVANTES SAAVEDRA": "MIGUEL DE CERVANTES SAAVEDRA",
    "CERVANTES": "MIGUEL DE CERVANTES SAAVEDRA",
    "SOR JUANA INES DE LA CRUZ": "SOR JUANA INES DE LA CRUZ",
    "SOR JUANA": "SOR JUANA INES DE LA CRUZ",
    "JUANA INES DE LA CRUZ": "SOR JUANA INES DE LA CRUZ",
    "JOSE GUADALUPE POSADA": "JOSE GUADALUPE POSADA",
    "DIEGO RIVERA": "DIEGO RIVERA",
    "FRIDA KAHLO": "FRIDA KAHLO",
    "OCTAVIO PAZ": "OCTAVIO PAZ",
    # Tamaulipecos
    "PEDRO JOSE MENDEZ": "PEDRO JOSE MENDEZ",
    "JOSE DE ESCANDON": "JOSE DE ESCANDON",
    "JOSE DE ESCANDON Y HELGUERA": "JOSE DE ESCANDON",
    "JUAN JOSE DE LA GARZA": "JUAN JOSE DE LA GARZA",
    "MANUEL CAVAZOS LERMA": "MANUEL CAVAZOS LERMA",
    "PRAXEDIS BALBOA": "PRAXEDIS BALBOA",
    "MARTE R GOMEZ": "MARTE R. GOMEZ",
    "MARTE R. GOMEZ": "MARTE R. GOMEZ",
    "MAGDALENO AGUILAR": "MAGDALENO AGUILAR",
    "AMERICO VILLARREAL": "AMERICO VILLARREAL",
    # Pedagogos extranjeros
    "MONTESSORI": "MARIA MONTESSORI",
    "MARIA MONTESSORI": "MARIA MONTESSORI",
    "FREINET": "CELESTIN FREINET",
    "CELESTIN FREINET": "CELESTIN FREINET",
    "FROEBEL": "FRIEDRICH FROEBEL",
    "PIAGET": "JEAN PIAGET",
    "JEAN PIAGET": "JEAN PIAGET",
    "PESTALOZZI": "JOHANN HEINRICH PESTALOZZI",
    # Otros extranjeros
    "GUTEMBERG": "JOHANNES GUTENBERG",
    "GUTENBERG": "JOHANNES GUTENBERG",
    "ALBERT EINSTEIN": "ALBERT EINSTEIN",
    "EINSTEIN": "ALBERT EINSTEIN",
    "CRI CRI": "FRANCISCO GABILONDO SOLER",
    "FRANCISCO GABILONDO SOLER": "FRANCISCO GABILONDO SOLER",
    "GABILONDO SOLER": "FRANCISCO GABILONDO SOLER",
    "GUADALUPE VICTORIA": "GUADALUPE VICTORIA",
    "ALBERTO CARRERA TORRES": "ALBERTO CARRERA TORRES",
    "GABRIELA MISTRAL": "GABRIELA MISTRAL",
    "THOMAS EDISON": "THOMAS EDISON",
    "EDISON": "THOMAS EDISON",
    "ANNE FRANK": "ANNE FRANK",
    "MARTIN LUTHER KING": "MARTIN LUTHER KING",
    # Prehispánicos
    "CUAUHTEMOC": "CUAUHTEMOC",
    "NEZAHUALCOYOTL": "NEZAHUALCOYOTL",
    "MOCTEZUMA": "MOCTEZUMA",
    # Niños héroes y conceptos
    "NINOS HEROES": "NIÑOS HEROES",
    "NIÑOS HEROES": "NIÑOS HEROES",
    "NINOS HEROES DE CHAPULTEPEC": "NIÑOS HEROES",
    "INSURGENTES": "INSURGENTES",
    "FUNDADORES": "FUNDADORES",
    "FUNDADORES DE": "FUNDADORES",
    "BENEMERITO DE LAS AMERICAS": "BENEMERITO DE LAS AMERICAS",
    "LIBERTADORES": "LIBERTADORES",
    "CONSTITUYENTES": "CONSTITUYENTES",
    "DEFENSORES DE": "DEFENSORES",
    "HEROICO COLEGIO MILITAR": "HEROICO COLEGIO MILITAR",
}

CONCEPT_KEYS = {
    "NIÑOS HEROES",
    "INSURGENTES",
    "FUNDADORES",
    "BENEMERITO DE LAS AMERICAS",
    "LIBERTADORES",
    "CONSTITUYENTES",
    "DEFENSORES",
    "HEROICO COLEGIO MILITAR",
}

# Religious figures bucket
def is_religious(name: str) -> bool:
    return name.startswith("SAN ") or name.startswith("SANTA ") or name.startswith("SANTO ") or name in ("DON BOSCO", "JESUS", "VIRGEN")


def extract_canonical(criterio: str, nombre_norm: str) -> tuple[str, str]:
    """Return (canonical_name, bucket) where bucket is 'persona' | 'concepto' | 'religioso' | 'ambiguo'."""
    if ":" not in criterio:
        return ("", "ambiguo")
    prefix, captured = criterio.split(":", 1)
    prefix = prefix.strip()
    captured = captured.strip().upper()

    # Religious
    if "religiosa" in prefix.lower():
        return (captured, "religioso")

    # Concept/colectivo (puede que tras alias resulte ser persona real, ej. "LA CORREGIDORA" → Josefa Ortiz)
    if "colectivo" in prefix.lower() or "ficticio" in prefix.lower():
        canonical = CANONICAL_ALIASES.get(captured, captured)
        if canonical in CONCEPT_KEYS:
            return (canonical, "concepto")
        # Si el alias mapea a persona conocida, reclasificar
        if canonical in CANONICAL_ALIASES.values() and canonical not in CONCEPT_KEYS:
            return (canonical, "persona")
        return (canonical, "concepto")

    # nombre propio reconocido / único — use captured directly
    if "propio" in prefix.lower():
        canonical = CANONICAL_ALIASES.get(captured, captured)
        if canonical in CONCEPT_KEYS:
            return (canonical, "concepto")
        if is_religious(canonical):
            return (canonical, "religioso")
        return (canonical, "persona")

    # apellido/alias — try to recover full name from cleaned nombre_normalizado
    if "apellido" in prefix.lower():
        cleaned = clean_name(nombre_norm)
        canonical = CANONICAL_ALIASES.get(cleaned, CANONICAL_ALIASES.get(captured, cleaned or captured))
        return (canonical, "persona")

    # nombre de pila / título — use cleaned nombre_normalizado
    if "pila" in prefix.lower() or "honorífico" in prefix.lower() or "honorifico" in prefix.lower():
        cleaned = clean_name(nombre_norm)
        if not cleaned:
            return (captured, "ambiguo")
        canonical = CANONICAL_ALIASES.get(cleaned, cleaned)
        if canonical in CONCEPT_KEYS:
            return (canonical, "concepto")
        if is_religious(canonical):
            return (canonical, "religioso")
        return (canonical, "persona")

    return (captured, "ambiguo")


def main():
    with open(CSV_PATH, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    persona_counts = Counter()
    concepto_counts = Counter()
    religioso_counts = Counter()
    ambiguo_counts = Counter()
    persona_by_municipio = defaultdict(Counter)  # canonical -> Counter(municipio)
    municipio_by_canonical = defaultdict(set)
    rows_per_canonical = defaultdict(list)

    for r in rows:
        canonical, bucket = extract_canonical(r["criterio_clasificacion"], r["nombre_normalizado"])
        if not canonical:
            ambiguo_counts[r["nombre_normalizado"]] += 1
            continue
        if bucket == "persona":
            persona_counts[canonical] += 1
            persona_by_municipio[canonical][r["municipio"]] += 1
            municipio_by_canonical[canonical].add(r["municipio"])
            rows_per_canonical[canonical].append(r)
        elif bucket == "concepto":
            concepto_counts[canonical] += 1
        elif bucket == "religioso":
            religioso_counts[canonical] += 1
        else:
            ambiguo_counts[r["nombre_normalizado"]] += 1

    print(f"Total filas: {len(rows)}")
    print(f"Personas distintas: {len(persona_counts)}")
    print(f"Total atribuciones a personas: {sum(persona_counts.values())}")
    print(f"Total a conceptos colectivos: {sum(concepto_counts.values())}")
    print(f"Total a figuras religiosas: {sum(religioso_counts.values())}")
    print(f"Total ambiguos: {sum(ambiguo_counts.values())}")
    print()
    print("=== TOP 20 PERSONAS ===")
    for n, (k, v) in enumerate(persona_counts.most_common(20), 1):
        muns = len(municipio_by_canonical[k])
        print(f"{n:3d}. {v:4d} escuelas · {muns:2d} municipios · {k}")

    print("\n=== TOP 10 CONCEPTOS COLECTIVOS ===")
    for k, v in concepto_counts.most_common(10):
        print(f"  {v:4d}  {k}")

    print("\n=== TOP 10 RELIGIOSOS ===")
    for k, v in religioso_counts.most_common(10):
        print(f"  {v:4d}  {k}")

    print("\n=== TOP 10 AMBIGUOS / NO IDENTIFICADOS ===")
    for k, v in ambiguo_counts.most_common(10):
        print(f"  {v:4d}  {k[:80]}")

    # Dump CSVs
    with open(OUT_DIR / "ranking_personas.csv", "w", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "persona", "escuelas", "municipios"])
        for n, (k, v) in enumerate(persona_counts.most_common(), 1):
            w.writerow([n, k, v, len(municipio_by_canonical[k])])

    with open(OUT_DIR / "ranking_conceptos.csv", "w", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "concepto", "escuelas"])
        for n, (k, v) in enumerate(concepto_counts.most_common(), 1):
            w.writerow([n, k, v])

    with open(OUT_DIR / "ranking_religiosos.csv", "w", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "figura", "escuelas"])
        for n, (k, v) in enumerate(religioso_counts.most_common(), 1):
            w.writerow([n, k, v])


if __name__ == "__main__":
    main()
