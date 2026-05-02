"""
c05 — SPARQL SELECT: Pattern Matching Over a Graph
===================================================
INTUITION FIRST:
  SQL asks: "in which ROW does column X equal value Y?"
  SPARQL asks: "which NODES fit this SHAPE in the graph?"

  The difference is fundamental:
    SQL thinks in tables and cells.
    SPARQL thinks in shapes and connections.

  A SPARQL query is a graph *pattern* with some nodes replaced by
  variables (prefixed ?). The engine finds all sub-graphs that
  match the pattern and returns the variable bindings.

  Analogy: you're looking for a specific piece in a jigsaw puzzle.
  You describe its shape and what it connects to.
  SPARQL finds every piece that fits that description.

REFERENCE:
  SPARQL 1.1 SELECT: https://www.w3.org/TR/sparql11-query/#select
  rdflib SPARQL: https://rdflib.readthedocs.io/en/stable/intro_to_sparql.html
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL

EX = Namespace("http://example.org/")

# ── Build a rich multi-domain graph ──────────────────────────────────────────
g = Graph()
g.bind("ex",   EX)
g.bind("rdfs", RDFS)
g.bind("rdf",  RDF)

# [Finance] — Instruments
g.add((EX.FinancialInstrument, RDF.type,        OWL.Class))
g.add((EX.Equity,              RDFS.subClassOf, EX.FinancialInstrument))
g.add((EX.Bond,                RDFS.subClassOf, EX.FinancialInstrument))
g.add((EX.Derivative,          RDFS.subClassOf, EX.FinancialInstrument))

g.add((EX.AAPL,  RDF.type,       EX.Equity))
g.add((EX.AAPL,  EX.ticker,     Literal("AAPL")))
g.add((EX.AAPL,  EX.priceUSD,   Literal("212.5", datatype=XSD.decimal)))
g.add((EX.AAPL,  EX.issuedBy,   EX.Apple_Inc))

g.add((EX.MSFT,  RDF.type,       EX.Equity))
g.add((EX.MSFT,  EX.ticker,     Literal("MSFT")))
g.add((EX.MSFT,  EX.priceUSD,   Literal("415.0", datatype=XSD.decimal)))
g.add((EX.MSFT,  EX.issuedBy,   EX.Microsoft_Corp))

g.add((EX.USTreasury10Y, RDF.type,     EX.Bond))
g.add((EX.USTreasury10Y, EX.yieldPct, Literal("4.5", datatype=XSD.decimal)))
g.add((EX.USTreasury10Y, EX.issuedBy, EX.USDeptTreasury))

# [Medical] — Drugs
g.add((EX.Drug,         RDF.type,        OWL.Class))
g.add((EX.Antibiotic,   RDFS.subClassOf, EX.Drug))
g.add((EX.Analgesic,    RDFS.subClassOf, EX.Drug))

g.add((EX.Amoxicillin,  RDF.type,          EX.Antibiotic))
g.add((EX.Amoxicillin,  EX.treats,         EX.BacterialInfection))
g.add((EX.Amoxicillin,  EX.halfLifeHours,  Literal("1.5", datatype=XSD.decimal)))

g.add((EX.Ibuprofen,    RDF.type,          EX.Analgesic))
g.add((EX.Ibuprofen,    EX.treats,         EX.Inflammation))
g.add((EX.Ibuprofen,    EX.halfLifeHours,  Literal("2.0", datatype=XSD.decimal)))

g.add((EX.Aspirin,      RDF.type,          EX.Analgesic))
g.add((EX.Aspirin,      EX.treats,         EX.Pain))
g.add((EX.Aspirin,      EX.halfLifeHours,  Literal("0.33", datatype=XSD.decimal)))

# [HR/Workplace] — People
g.add((EX.Person,    RDF.type, OWL.Class))
g.add((EX.Engineer,  RDFS.subClassOf, EX.Person))
g.add((EX.Alice,     RDF.type,        EX.Engineer))
g.add((EX.Alice,     EX.name,         Literal("Alice Chen")))
g.add((EX.Alice,     EX.yearsExp,     Literal(8, datatype=XSD.integer)))
g.add((EX.Bob,       RDF.type,        EX.Engineer))
g.add((EX.Bob,       EX.name,         Literal("Bob Kumar")))
g.add((EX.Bob,       EX.yearsExp,     Literal(3, datatype=XSD.integer)))

print(f"Graph: {len(g)} triples\n")

# ── QUERY 1: All equity instruments ──────────────────────────────────────────
print("=== Q1: All equities ===")
q1 = """
PREFIX ex: <http://example.org/>
SELECT ?instrument ?ticker ?price WHERE {
    ?instrument  a         ex:Equity ;
                 ex:ticker  ?ticker ;
                 ex:priceUSD ?price .
}
"""
for row in g.query(q1):
    print(f"  {str(row.ticker):8s}  ${row.price}")

# ── QUERY 2: All drugs and what they treat ────────────────────────────────────
print("\n=== Q2: All drugs and their targets ===")
q2 = """
PREFIX ex:   <http://example.org/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?drug ?condition WHERE {
    ?drug  a        ex:Drug ;
           ex:treats ?condition .
}
"""
for row in g.query(q2):
    d = str(row.drug).split('/')[-1]
    c = str(row.condition).split('/')[-1]
    print(f"  {d:15s} treats → {c}")

# NOTE: Q2 returns nothing! Why? Because ex:Antibiotic and ex:Analgesic are
# SUBCLASSES of ex:Drug, but SPARQL `a ex:Drug` only matches DIRECT types
# without a reasoner. This is a critical lesson: SPARQL is not inference-aware
# by default. You need either a reasoner (see c08) or a UNION query.

print("  (empty? — yes! subclass inference needs a reasoner. See c08.)")

# Fix: explicit type list
print("\n=== Q2-fixed: using UNION to cover subclasses ===")
q2_fix = """
PREFIX ex:  <http://example.org/>
SELECT ?drug ?condition WHERE {
    { ?drug a ex:Antibiotic } UNION { ?drug a ex:Analgesic }
    ?drug ex:treats ?condition .
}
"""
for row in g.query(q2_fix):
    d = str(row.drug).split('/')[-1]
    c = str(row.condition).split('/')[-1]
    print(f"  {d:15s} treats → {c}")

# ── QUERY 3: Engineers with more than 5 years experience ─────────────────────
print("\n=== Q3: Senior engineers (>5 yrs exp) ===")
q3 = """
PREFIX ex:  <http://example.org/>
SELECT ?person ?name ?yrs WHERE {
    ?person  a           ex:Engineer ;
             ex:name     ?name ;
             ex:yearsExp ?yrs .
    FILTER (?yrs > 5)
}
ORDER BY DESC(?yrs)
"""
for row in g.query(q3):
    print(f"  {row.name}  — {row.yrs} years")

# ── QUERY 4: All subclasses of FinancialInstrument ──────────────────────────
print("\n=== Q4: All subclasses of FinancialInstrument ===")
q4 = """
PREFIX ex:   <http://example.org/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?subclass WHERE {
    ?subclass rdfs:subClassOf ex:FinancialInstrument .
}
"""
for row in g.query(q4):
    print(f"  {str(row.subclass).split('/')[-1]}")

# ── Key insight: SPARQL vs SQL ────────────────────────────────────────────────
print("""
KEY INSIGHT — SPARQL vs SQL:
  SQL: SELECT name FROM employees WHERE dept_id = 5
    → looks up rows in a fixed table schema

  SPARQL: SELECT ?name WHERE { ?person ex:worksIn ex:Engineering ; ex:name ?name }
    → matches a pattern in a graph — the "schema" is the pattern itself

  The graph doesn't need a fixed schema. You can query across
  data from 5 different databases merged into one RDF graph
  using the same SPARQL syntax — no JOIN syntax needed.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: Write a SPARQL query that returns all drugs with halfLifeHours < 1.0
        (short-acting drugs). Which clinical insight does this enable?

TODO 2: [OS/Linux] Add 5 Linux kernel modules to the graph (with dependsOn
        and memoryKB properties). Write a SPARQL query that finds all modules
        using more than 512KB of memory.

TODO 3: [Legal] Add 3 EU regulations with effectiveDate and jurisdiction.
        Write a SPARQL query that returns all regulations effective after
        2015-01-01 in the European Union.
        Hint: use FILTER with xsd:date comparison:
          FILTER (?date > "2015-01-01"^^xsd:date)
"""
