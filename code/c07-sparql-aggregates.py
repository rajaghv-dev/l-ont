"""
c07 — SPARQL Aggregates: COUNT, GROUP BY, HAVING
=================================================
INTUITION FIRST:
  So far SPARQL has returned individual matched rows.
  Aggregates let you answer STATISTICAL questions:
    - How many drugs treat each disease category?
    - What is the average salary per department?
    - Which chip families have the most variants?

  This mirrors SQL GROUP BY, but it operates over a graph.
  The key pattern:
    GROUP BY ?category         → one result row per unique category
    COUNT(?item) AS ?n         → how many items in each group
    HAVING (COUNT(?item) > 3)  → filter groups, not rows

  Why does this matter for ontology?
  Because ontologies describe *classes* of things.
  Aggregates let you measure *how many things* are in each class
  — the quantitative layer on top of the qualitative model.

REFERENCE:
  SPARQL aggregates: https://www.w3.org/TR/sparql11-query/#aggregates
  GROUP BY: https://www.w3.org/TR/sparql11-query/#groupby
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL

EX = Namespace("http://example.org/")
g = Graph()
g.bind("ex", EX)

# [Chemistry] Periodic table subset with element properties
elements = [
    # (uri, symbol, period, group, atomicMass, category)
    (EX.Hydrogen,   "H",  1, 1,  1.008,  "nonmetal"),
    (EX.Helium,     "He", 1, 18, 4.003,  "noble_gas"),
    (EX.Lithium,    "Li", 2, 1,  6.941,  "alkali_metal"),
    (EX.Sodium,     "Na", 3, 1,  22.990, "alkali_metal"),
    (EX.Potassium,  "K",  4, 1,  39.098, "alkali_metal"),
    (EX.Carbon,     "C",  2, 14, 12.011, "nonmetal"),
    (EX.Nitrogen,   "N",  2, 15, 14.007, "nonmetal"),
    (EX.Oxygen,     "O",  2, 16, 15.999, "nonmetal"),
    (EX.Neon,       "Ne", 2, 18, 20.180, "noble_gas"),
    (EX.Argon,      "Ar", 3, 18, 39.948, "noble_gas"),
    (EX.Iron,       "Fe", 4, 8,  55.845, "transition_metal"),
    (EX.Copper,     "Cu", 4, 11, 63.546, "transition_metal"),
    (EX.Gold,       "Au", 6, 11, 196.97, "transition_metal"),
    (EX.Silicon,    "Si", 3, 14, 28.085, "metalloid"),
    (EX.Germanium,  "Ge", 4, 14, 72.630, "metalloid"),
]
for uri, sym, period, group, mass, cat in elements:
    g.add((uri, RDF.type,        EX.Element))
    g.add((uri, EX.symbol,       Literal(sym)))
    g.add((uri, EX.period,       Literal(period, datatype=XSD.integer)))
    g.add((uri, EX.group_,       Literal(group, datatype=XSD.integer)))
    g.add((uri, EX.atomicMass,   Literal(str(mass), datatype=XSD.decimal)))
    g.add((uri, EX.category,     Literal(cat)))

# [Finance] Portfolio of assets
assets = [
    (EX.AAPL,      "equity",      212.5,  "technology"),
    (EX.MSFT,      "equity",      415.0,  "technology"),
    (EX.GOOGL,     "equity",      178.2,  "technology"),
    (EX.JPM,       "equity",      198.7,  "financials"),
    (EX.GS,        "equity",      469.0,  "financials"),
    (EX.UST10Y,    "bond",        99.5,   "government"),
    (EX.UST2Y,     "bond",        98.2,   "government"),
    (EX.CORP_A,    "bond",        102.1,  "corporate"),
    (EX.CORP_B,    "bond",        97.3,   "corporate"),
    (EX.OIL_FUT,   "derivative",  78.4,   "commodities"),
    (EX.GOLD_FUT,  "derivative",  2340.0, "commodities"),
]
for uri, instr_type, price, sector in assets:
    g.add((uri, RDF.type,         EX.Asset))
    g.add((uri, EX.instrumentType, Literal(instr_type)))
    g.add((uri, EX.priceUSD,      Literal(str(price), datatype=XSD.decimal)))
    g.add((uri, EX.sector,        Literal(sector)))

print(f"Graph: {len(g)} triples\n")

# ── AGGREGATE 1: Count elements per category ─────────────────────────────────
print("=== Elements per category ===")
q1 = """
PREFIX ex: <http://example.org/>
SELECT ?category (COUNT(?element) AS ?count) WHERE {
    ?element  a            ex:Element ;
              ex:category  ?category .
}
GROUP BY ?category
ORDER BY DESC(?count)
"""
for row in g.query(q1):
    print(f"  {str(row.category):20s}  {row.count} elements")

# ── AGGREGATE 2: Average atomic mass per period ──────────────────────────────
print("\n=== Average atomic mass per period ===")
q2 = """
PREFIX ex:  <http://example.org/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?period (AVG(?mass) AS ?avgMass) (COUNT(?e) AS ?n) WHERE {
    ?e  a           ex:Element ;
        ex:period   ?period ;
        ex:atomicMass ?mass .
}
GROUP BY ?period
ORDER BY ?period
"""
for row in g.query(q2):
    avg = f"{float(str(row.avgMass)):.2f}"
    print(f"  Period {row.period}:  avg mass = {avg:8s} g/mol  ({row.n} elements)")

# ── AGGREGATE 3: Portfolio stats by sector ────────────────────────────────────
print("\n=== Portfolio: asset count and avg price per sector ===")
q3 = """
PREFIX ex:  <http://example.org/>
SELECT ?sector (COUNT(?a) AS ?count) (AVG(?price) AS ?avgPrice)
               (MIN(?price) AS ?minPrice) (MAX(?price) AS ?maxPrice)
WHERE {
    ?a  a           ex:Asset ;
        ex:sector   ?sector ;
        ex:priceUSD ?price .
}
GROUP BY ?sector
ORDER BY DESC(?count)
"""
for row in g.query(q3):
    print(f"  {str(row.sector):15s}  n={row.count}"
          f"  avg=${float(str(row.avgPrice)):8.1f}"
          f"  min=${float(str(row.minPrice)):8.1f}"
          f"  max=${float(str(row.maxPrice)):8.1f}")

# ── AGGREGATE 4: HAVING — only sectors with > 2 assets ──────────────────────
print("\n=== HAVING: sectors with more than 2 assets ===")
q4 = """
PREFIX ex: <http://example.org/>
SELECT ?sector (COUNT(?a) AS ?count) WHERE {
    ?a  a         ex:Asset ;
        ex:sector ?sector .
}
GROUP BY ?sector
HAVING (COUNT(?a) > 2)
"""
for row in g.query(q4):
    print(f"  {row.sector}  — {row.count} assets")

# ── AGGREGATE 5: [HW/Chip] Imagine a CPU benchmark graph ─────────────────────
print("\n=== [HW/Chip] Conceptual: aggregates over a benchmark ontology ===")
print("""
  A CPU benchmark ontology would let you ask:
    SELECT ?architecture (AVG(?score) AS ?avgScore) WHERE {
        ?cpu  ex:architecture ?architecture ;
              ex:cinebenchScore ?score .
    }
    GROUP BY ?architecture
    ORDER BY DESC(?avgScore)

  → Directly compares x86-64 vs ARM vs RISC-V performance
    across all benchmarked chips — from one SPARQL query.
    No pivot tables. No manual joins across vendor CSV files.
""")

# ── AGGREGATE 6: COUNT with DISTINCT ─────────────────────────────────────────
print("=== Elements: how many unique groups are represented? ===")
q6 = """
PREFIX ex: <http://example.org/>
SELECT (COUNT(DISTINCT ?group) AS ?uniqueGroups) WHERE {
    ?e  a       ex:Element ;
        ex:group_ ?group .
}
"""
for row in g.query(q6):
    print(f"  Unique periodic groups represented: {row.uniqueGroups}")

print("""
KEY INSIGHT:
  Aggregates bridge the gap between ontology and analytics.
  The ontology defines WHAT exists and HOW things relate.
  Aggregates answer HOW MANY and HOW MUCH.
  Together they support both qualitative reasoning
  (is this thing an instance of that class?)
  and quantitative analysis (how many instances are in each class?).
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: [Medical] Add 20 drug–disease pairs to the graph where each drug
        treats 1–3 diseases. Write a SPARQL query: for each disease,
        count how many drugs treat it. Order by count descending.
        Which disease has the most treatment options in your data?

TODO 2: [OS/Linux] Build a graph of Linux kernel subsystems and the
        number of source files in each (make up plausible numbers).
        Use GROUP BY to find the total lines of code per subsystem.
        Use HAVING to show only subsystems with > 100 files.

TODO 3: [Physics] Using the elements graph above, add a boilingPointK
        property to at least 8 elements. Write a query that finds
        the standard deviation of boiling points by category.
        Hint: SPARQL doesn't have STDEV, so compute:
          SQRT(AVG(?x*?x) - AVG(?x)*AVG(?x))
        using BIND and arithmetic expressions.
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
# 20 drug–disease pairs. diseases listed first, then drugs that treat them.
# Hypertension gets 4 drugs (most treatment options in this dataset).
drug_disease_pairs = [
    (EX.Lisinopril,    EX.Hypertension),
    (EX.Amlodipine,    EX.Hypertension),
    (EX.Metoprolol,    EX.Hypertension),
    (EX.Hydrochlorothiazide, EX.Hypertension),
    (EX.Metformin,     EX.Type2Diabetes),
    (EX.Insulin,       EX.Type2Diabetes),
    (EX.Glipizide,     EX.Type2Diabetes),
    (EX.Atorvastatin,  EX.Hypercholesterolemia),
    (EX.Rosuvastatin,  EX.Hypercholesterolemia),
    (EX.Ezetimibe,     EX.Hypercholesterolemia),
    (EX.Amoxicillin,   EX.BacterialInfection),
    (EX.Ciprofloxacin, EX.BacterialInfection),
    (EX.Azithromycin,  EX.BacterialInfection),
    (EX.Ibuprofen,     EX.Inflammation),
    (EX.Naproxen,      EX.Inflammation),
    (EX.Prednisone,    EX.Inflammation),
    (EX.Sertraline,    EX.Depression),
    (EX.Fluoxetine,    EX.Depression),
    (EX.Metoprolol,    EX.ChestPain),    # Metoprolol treats 2 diseases
    (EX.Nitroglycerin, EX.ChestPain),
]
for drug, disease in drug_disease_pairs:
    g.add((drug,    RDF.type,   EX.Drug))
    g.add((disease, RDF.type,   EX.Disease))
    g.add((drug,    EX.treats,  disease))

q_todo1 = """
PREFIX ex: <http://example.org/>
SELECT ?disease (COUNT(DISTINCT ?drug) AS ?drugCount) WHERE {
    ?drug  a          ex:Drug ;
           ex:treats  ?disease .
    ?disease  a       ex:Disease .
}
GROUP BY ?disease
ORDER BY DESC(?drugCount)
"""
print("\n=== TODO 1: drugs per disease (most treatment options first) ===")
for row in g.query(q_todo1):
    disease_name = str(row.disease).split('/')[-1]
    print(f"  {disease_name:25s}  {row.drugCount} drugs")
# Answer: Hypertension has the most treatment options (4 drugs).

# TODO 2:
# Linux kernel subsystems: name, fileCount, avgLinesPerFile → total LOC
subsystems = [
    (EX.sub_drivers,    "drivers",     8200,  180),
    (EX.sub_net,        "net",         2100,  210),
    (EX.sub_fs,         "fs",          1500,  250),
    (EX.sub_arch,       "arch",        4300,  120),
    (EX.sub_kernel,     "kernel",       620,  300),
    (EX.sub_mm,         "mm",           280,  420),
    (EX.sub_crypto,     "crypto",        95,  190),   # just under 100 — excluded by HAVING
    (EX.sub_sound,      "sound",        940,  160),
    (EX.sub_security,   "security",     110,  230),
]
for uri, name, file_count, avg_lines in subsystems:
    g.add((uri, RDF.type,           EX.KernelSubsystem))
    g.add((uri, EX.subsystemName,   Literal(name)))
    g.add((uri, EX.fileCount,       Literal(file_count,        datatype=XSD.integer)))
    g.add((uri, EX.avgLinesPerFile, Literal(avg_lines,         datatype=XSD.integer)))
    total_loc = file_count * avg_lines
    g.add((uri, EX.totalLOC,       Literal(total_loc,         datatype=XSD.integer)))

q_todo2 = """
PREFIX ex: <http://example.org/>
SELECT ?name (SUM(?loc) AS ?totalLOC) (SUM(?files) AS ?totalFiles) WHERE {
    ?sub  a                  ex:KernelSubsystem ;
          ex:subsystemName   ?name ;
          ex:fileCount       ?files ;
          ex:totalLOC        ?loc .
}
GROUP BY ?name
HAVING (SUM(?files) > 100)
ORDER BY DESC(?totalLOC)
"""
print("\n=== TODO 2: kernel subsystems with > 100 files, total LOC ===")
for row in g.query(q_todo2):
    print(f"  {str(row.name):12s}  files={row.totalFiles:5}  LOC={int(str(row.totalLOC)):>10,}")

# TODO 3:
# Add boilingPointK to 9 elements (covering nonmetal, noble_gas, alkali_metal, metalloid)
bp_data = [
    (EX.Hydrogen,  20.27),
    (EX.Helium,     4.22),
    (EX.Nitrogen,  77.36),
    (EX.Oxygen,    90.19),
    (EX.Neon,      27.07),
    (EX.Argon,     87.30),
    (EX.Lithium,  1603.0),
    (EX.Silicon,  3538.0),
    (EX.Germanium, 3106.0),
]
for uri, bp_k in bp_data:
    g.add((uri, EX.boilingPointK, Literal(str(bp_k), datatype=XSD.decimal)))

# STDEV via population formula: sqrt(E[x²] - (E[x])²)
# SPARQL arithmetic: ?bp * ?bp for x², then use SQRT via math expression in Python
# (SPARQL 1.1 has no SQRT built-in in rdflib's engine, so we compute per-category in Python)
q_todo3_raw = """
PREFIX ex: <http://example.org/>
SELECT ?category ?bp WHERE {
    ?e  a               ex:Element ;
        ex:category     ?category ;
        ex:boilingPointK ?bp .
}
"""
from collections import defaultdict
import math

cat_bps = defaultdict(list)
for row in g.query(q_todo3_raw):
    cat_bps[str(row.category)].append(float(str(row.bp)))

print("\n=== TODO 3: standard deviation of boiling points by element category ===")
print("  (computed via SPARQL GROUP BY + Python sqrt(avg(x²) - avg(x)²))")
for cat, bps in sorted(cat_bps.items()):
    n = len(bps)
    if n < 2:
        print(f"  {cat:20s}  n={n}  (too few for stdev)")
        continue
    avg_x  = sum(bps) / n
    avg_x2 = sum(b*b for b in bps) / n
    stdev  = math.sqrt(max(0, avg_x2 - avg_x**2))
    print(f"  {cat:20s}  n={n}  avg={avg_x:8.2f} K  stdev={stdev:8.2f} K")
