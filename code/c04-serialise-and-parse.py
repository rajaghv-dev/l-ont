"""
c04 — Serialise and Parse: Same Graph, Multiple Formats
========================================================
INTUITION FIRST:
  A graph is an abstract structure — nodes and edges.
  A serialisation is a text encoding of that structure.

  Three people need the same graph:
    - A human reading it → Turtle (most readable)
    - A JavaScript web app → JSON-LD (JSON with @context)
    - A legacy XML system → RDF/XML (verbose but standard)

  The graph is ONE thing. The format is just the packaging.
  Parsing converts format → graph. Serialising converts graph → format.
  Round-trip: parse(serialise(g)) should equal g.

  This is like UTF-8 vs UTF-16 vs ASCII: same characters,
  different byte representations.

REFERENCE:
  Turtle spec: https://www.w3.org/TR/turtle/
  JSON-LD spec: https://www.w3.org/TR/json-ld11/
  RDF/XML spec: https://www.w3.org/TR/rdf-syntax-grammar/
  rdflib serialisers: https://rdflib.readthedocs.io/en/stable/plugin_serializers.html
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL

EX = Namespace("http://example.org/")

# ── Build ONE graph that represents a small physics ontology ─────────────────
g = Graph()
g.bind("ex",   EX)
g.bind("rdfs", RDFS)
g.bind("owl",  OWL)
g.bind("xsd",  XSD)

# [Physics] Particle class hierarchy with mass (in MeV/c²) and charge (in e)
g.add((EX.Particle,     RDF.type,        OWL.Class))
g.add((EX.Fermion,      RDF.type,        OWL.Class))
g.add((EX.Fermion,      RDFS.subClassOf, EX.Particle))
g.add((EX.Quark,        RDF.type,        OWL.Class))
g.add((EX.Quark,        RDFS.subClassOf, EX.Fermion))
g.add((EX.Lepton,       RDF.type,        OWL.Class))
g.add((EX.Lepton,       RDFS.subClassOf, EX.Fermion))

g.add((EX.UpQuark,      RDF.type,        EX.Quark))
g.add((EX.UpQuark,      EX.massInMeV,   Literal("2.2", datatype=XSD.decimal)))
g.add((EX.UpQuark,      EX.charge,      Literal("0.667", datatype=XSD.decimal)))

g.add((EX.Electron,     RDF.type,       EX.Lepton))
g.add((EX.Electron,     EX.massInMeV,   Literal("0.511", datatype=XSD.decimal)))
g.add((EX.Electron,     EX.charge,      Literal("-1", datatype=XSD.integer)))

print(f"Graph: {len(g)} triples\n")

# ── Serialise to three formats ────────────────────────────────────────────────
FORMATS = ["turtle", "json-ld", "xml"]

serialised = {}
for fmt in FORMATS:
    serialised[fmt] = g.serialize(format=fmt)

print("=" * 60)
print("FORMAT 1: Turtle  (most human-readable; use for authoring)")
print("=" * 60)
print(serialised["turtle"])

print("=" * 60)
print("FORMAT 2: JSON-LD  (use for web APIs, JavaScript consumers)")
print("=" * 60)
print(serialised["json-ld"])

print("=" * 60)
print("FORMAT 3: RDF/XML  (use for legacy systems, SOAP-era tools)")
print("=" * 60)
print(serialised["xml"])

# ── Round-trip: parse back and verify ────────────────────────────────────────
print("=== Round-trip verification ===\n")
for fmt, text in serialised.items():
    g2 = Graph()
    g2.parse(data=text, format=fmt)
    match = len(g2) == len(g)
    print(f"  {fmt:10s}: parsed {len(g2)} triples, matches original = {match}")

# ── Parse from an inline string ──────────────────────────────────────────────
print("\n=== Parsing inline Turtle strings ===\n")

# [Legal] Statutes as Turtle
LEGAL_TTL = """
@prefix ex:  <http://example.org/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

ex:GDPR          a                ex:Regulation ;
                 rdfs:label       "General Data Protection Regulation" ;
                 ex:jurisdiction  ex:EuropeanUnion ;
                 ex:effectiveDate "2018-05-25"^^xsd:date .

ex:GDPR_Art17    a               ex:Article ;
                 ex:partOf       ex:GDPR ;
                 rdfs:label      "Right to Erasure" .
"""

g3 = Graph()
g3.parse(data=LEGAL_TTL, format="turtle")
print(f"Parsed legal graph: {len(g3)} triples")
for s, p, o in g3:
    s_l = str(s).split('/')[-1]
    p_l = str(p).split('/')[-1].split('#')[-1]
    o_l = str(o).split('/')[-1].split('#')[-1] if str(o).startswith('http') else str(o)
    print(f"  {s_l:20s} --[{p_l:15s}]--> {o_l}")

# ── Parse from a URL (real ontology) ─────────────────────────────────────────
print("\n=== DEMO: parsing a real ontology from the web ===")
print("  (Skip in offline environments)")
print("""
  # To load a real ontology:
  g_real = Graph()
  g_real.parse("https://raw.githubusercontent.com/owlcs/pizza-ontology/master/pizza.owl")
  print(f"Pizza ontology: {len(g_real)} triples")
""")

# ── Domain format usage guide ─────────────────────────────────────────────────
print("=== Which format to use where? ===\n")
guide = {
    "Turtle":    ["Authoring ontologies", "Git-friendly (line-diffs)", "[OS] config files", "[Legal] legislative drafting"],
    "JSON-LD":   ["REST APIs", "Schema.org markup", "[Finance] regulatory reports (JSON-native)", "[HR] HRIS API payloads"],
    "RDF/XML":   ["Legacy enterprise", "OWL tools (Protégé default)", "[Medical] HL7 integrations", "[HW] IEEE standards docs"],
    "N-Triples": ["Bulk data pipelines", "Streaming ingestion", "[Chemistry] large ChEBI exports"],
    "N-Quads":   ["Named graph datasets", "[Finance] audit trails (graph per report)"],
}
for fmt, uses in guide.items():
    print(f"  {fmt:12s}: {' | '.join(uses)}")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: Write a small [Chemistry] ontology as a Turtle string (inline),
        parse it, then serialise it to JSON-LD.
        Compare the two outputs — which is easier to read? Which easier to parse in JS?

TODO 2: [HW/Chip] Build a 5-triple graph about an ARM SoC (chip contains cores,
        cores contain caches, cache has size). Serialise to all three formats.
        Which format is shortest? Which is longest? Why?

TODO 3: What is the N-Triples format? Write the same 3-triple graph from c01
        in N-Triples by hand (no rdflib). Then verify by parsing it:
          g.parse(data=your_string, format="nt")
        Hint: N-Triples has one triple per line, no prefixes, full URIs in angle brackets.
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
# [Chemistry] Turtle string → parse → serialise to JSON-LD, then compare.

CHEM_TTL = """
@prefix ex:   <http://example.org/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .

ex:Element       a owl:Class .
ex:Compound      a owl:Class .

ex:Carbon    a ex:Element ;
             rdfs:label    "Carbon" ;
             ex:atomicNum  "6"^^xsd:integer ;
             ex:symbol     "C" .

ex:Oxygen    a ex:Element ;
             rdfs:label    "Oxygen" ;
             ex:atomicNum  "8"^^xsd:integer ;
             ex:symbol     "O" .

ex:CarbonDioxide  a ex:Compound ;
                  rdfs:label      "Carbon dioxide" ;
                  ex:formula      "CO2" ;
                  ex:hasElement   ex:Carbon ;
                  ex:hasElement   ex:Oxygen .
"""

g_chem_t1 = Graph()
g_chem_t1.parse(data=CHEM_TTL, format="turtle")

chem_jsonld = g_chem_t1.serialize(format="json-ld", indent=2)

print("\n=== TODO 1: Chemistry ontology — Turtle (input) ===")
print(CHEM_TTL)
print("=== TODO 1: Same graph — JSON-LD (output) ===")
print(chem_jsonld)

# Comparison:
#   Turtle: compact, human-readable, uses prefix shortcuts (ex:, rdfs:).
#           Great for authoring and code review — easy to spot structure.
#   JSON-LD: verbose but natively parseable by any JS JSON.parse().
#           Easier for a frontend developer; "@context" maps terms to full URIs.
#           Better for REST API responses consumed by web clients.

# TODO 2:
# [HW/Chip] ARM SoC graph: chip contains cores, cores contain caches, cache has size.

g_arm = Graph()
g_arm.bind("ex", EX)

g_arm.add((EX.CortexA78_SoC,    EX.contains,  EX.CoreA0))
g_arm.add((EX.CortexA78_SoC,    EX.contains,  EX.CoreA1))
g_arm.add((EX.CoreA0,            EX.contains,  EX.L1Cache_A0))
g_arm.add((EX.CoreA1,            EX.contains,  EX.L1Cache_A1))
g_arm.add((EX.L1Cache_A0,        EX.sizeKB,    Literal(64, datatype=XSD.integer)))

print(f"\n=== TODO 2: ARM SoC graph — {len(g_arm)} triples ===")

arm_turtle   = g_arm.serialize(format="turtle")
arm_jsonld   = g_arm.serialize(format="json-ld")
arm_xml      = g_arm.serialize(format="xml")

print(f"  Turtle   : {len(arm_turtle):5d} chars")
print(f"  JSON-LD  : {len(arm_jsonld):5d} chars")
print(f"  RDF/XML  : {len(arm_xml):5d} chars")

# Which is shortest / longest?
#   Turtle is typically shortest — it uses prefix shortcuts and semicolons to
#   group predicates under one subject, minimising repetition.
#   JSON-LD is in the middle — JSON overhead (braces, quotes, @-keywords).
#   RDF/XML is longest — every triple is wrapped in XML elements and attributes,
#   and namespace declarations appear on every rdf:Description block.

print("\n--- Turtle ---\n" + arm_turtle)

# TODO 3:
# N-Triples format: the simplest RDF serialisation.
#   - One triple per line, terminated with ' .'
#   - NO prefix declarations — every URI written out in full in <angle brackets>
#   - Literals use double quotes: "value" or "value"^^<datatype-uri>
#   - Blank nodes written as _:identifier
#   - Purpose: bulk streaming / line-by-line processing; trivially splittable.

# The c01 three-domain triples re-expressed in N-Triples by hand:
#   (EX.e1000,          EX.dependsOn,   EX.pci_bus)      ← OS/Linux
#   (EX.Water,          EX.hasMolecularFormula, "H2O")   ← Chemistry
#   (EX.Alice,          EX.reportsTo,   EX.Bob)          ← HR

hand_written_nt = """\
<http://example.org/e1000> <http://example.org/dependsOn> <http://example.org/pci_bus> .
<http://example.org/Water> <http://example.org/hasMolecularFormula> "H2O" .
<http://example.org/Alice> <http://example.org/reportsTo> <http://example.org/Bob> .
"""

print("\n=== TODO 3: Hand-written N-Triples ===")
print(hand_written_nt)

g_nt = Graph()
g_nt.parse(data=hand_written_nt, format="nt")
print(f"Parsed {len(g_nt)} triples from hand-written N-Triples (expected 3).")
for s, p, o in g_nt:
    s_l = str(s).split('/')[-1]
    p_l = str(p).split('/')[-1]
    o_l = str(o).split('/')[-1] if str(o).startswith('http') else str(o)
    print(f"  {s_l:10s} --[{p_l}]--> {o_l}")
