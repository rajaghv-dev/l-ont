"""
c01 — Your First Triple
=======================
INTUITION FIRST:
  Every fact in the world can be expressed as three parts:
    THING  ---has/is/does--->  OTHER THING OR VALUE
  This is called a triple: (subject, predicate, object)

  It's the same structure as a sentence:
    "Alice  works-for  Acme"
    "Water  has-formula  H2O"
    "Penalty clause  applies-to  Contract-7"

  ONE triple = ONE fact. A graph = many facts.
  This simplicity is the power: any domain, same structure.

WHAT YOU WILL BUILD:
  The same triple expressed in 9 domains.
  Then load it into rdflib and inspect it.

REFERENCE:
  RDF Concepts: https://www.w3.org/TR/rdf11-concepts/
  rdflib basics: https://rdflib.readthedocs.io/en/stable/gettingstarted.html
"""

from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS, XSD

# ── The atom: one triple ──────────────────────────────────────────────────────
# A triple is (subject, predicate, object). In rdflib these are Python objects.

# [OS/Linux] A kernel module depends on another module
EX = Namespace("http://example.org/")

subject   = EX.e1000           # the Intel e1000 network driver
predicate = EX.dependsOn       # relationship
obj       = EX.pci_bus         # the PCI bus module it needs

print("=== One triple ===")
print(f"  subject  : {subject}")
print(f"  predicate: {predicate}")
print(f"  object   : {obj}")
print()

# ── Load it into a graph ──────────────────────────────────────────────────────
g = Graph()
g.add((subject, predicate, obj))

print(f"Graph has {len(g)} triple(s).\n")

# Iterate over triples — the most basic operation
for s, p, o in g:
    print(f"  {s.split('/')[-1]}  →[{p.split('/')[-1]}]→  {o.split('/')[-1]}")

# ── The same idea across 9 domains ───────────────────────────────────────────
print("\n=== Same structure, 9 domains ===\n")

domains = {
    "[OS/Linux]":
        (EX.e1000, EX.dependsOn, EX.pci_bus),

    "[HW/Chip]":
        # An ARM Cortex-A78 core is part of the Mali GPU SoC cluster
        (EX.CortexA78, EX.partOf, EX.MaliSoC),

    "[Legal]":
        # GDPR Article 17 grants the right to erasure
        (EX.GDPR_Article17, EX.grants, EX.RightToErasure),

    "[Math]":
        # The integer set is a subset of the rational numbers
        (EX.Integers, EX.subsetOf, EX.Rationals),

    "[Physics]":
        # An electron has charge -1e
        (EX.Electron, EX.hasCharge, Literal("-1", datatype=XSD.integer)),

    "[Chemistry]":
        # Water has molecular formula H2O
        (EX.Water, EX.hasMolecularFormula, Literal("H2O")),

    "[Medical]":
        # Metformin treats Type 2 Diabetes
        (EX.Metformin, EX.treats, EX.Type2Diabetes),

    "[Finance]":
        # A bond is a type of fixed-income instrument
        (EX.Bond, RDF.type, EX.FixedIncomeInstrument),

    "[HR/Workplace]":
        # Alice reports to Bob in the org chart
        (EX.Alice, EX.reportsTo, EX.Bob),
}

g2 = Graph()
for domain, triple in domains.items():
    g2.add(triple)
    s, p, o = triple
    s_label = str(s).split('/')[-1] if isinstance(s, URIRef) else str(s)
    p_label = str(p).split('/')[-1] if isinstance(p, URIRef) else str(p)
    o_label = str(o).split('/')[-1] if isinstance(o, URIRef) else str(o)
    print(f"  {domain:20s}  {s_label:20s} --[{p_label}]--> {o_label}")

print(f"\nTotal triples in graph: {len(g2)}")

# ── Serialise to Turtle so you can read it ───────────────────────────────────
print("\n=== Graph as Turtle ===\n")
print(g2.serialize(format="turtle"))

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: Add two more triples to g2 from a domain of your choice.
        Print the updated triple count.

TODO 2: In the [Chemistry] triple, the object is a string Literal "H2O".
        What would you need to change to make it link to a REAL molecule
        resource (a URIRef) instead of a plain string? Why does that matter?

TODO 3: Look at the Turtle output. Which lines are triples?
        Which line is a namespace declaration?
        Can you spot which triple uses a Literal vs. a URIRef as its object?
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
# Add two more triples to g2 from a domain of your choice, then print updated count.

# [Biology] domain: a virus infects a host cell; a bacterium produces a toxin
g2.add((EX.InfluenzaVirus, EX.infects, EX.HostCell))
g2.add((EX.EColi,          EX.produces, EX.Endotoxin))

print(f"\nUpdated triple count after adding 2 biology triples: {len(g2)}")
# Expected: 9 original domain triples + 2 new = 11

# TODO 2:
# Answer: To link to a REAL molecule resource instead of a plain string Literal,
# replace:
#   Literal("H2O")
# with a URIRef pointing to a known identifier, e.g. the ChEBI URI for water:
#   URIRef("http://purl.obolibrary.org/obo/CHEBI_15377")
#
# Why it matters:
#   A Literal "H2O" is just a string — no machine-readable identity.
#   Two databases could both store "H2O" but with no way to confirm they mean
#   the SAME water molecule. A URIRef is a globally unique identifier; any
#   system that knows about CHEBI_15377 can merge its facts with yours
#   automatically. This is the difference between a label and an identity.

# TODO 3:
# In the Turtle output:
#
#   Namespace declaration (prefix line):
#     @prefix ex: <http://example.org/> .
#     These lines start with @prefix and map a short name to a base URI.
#
#   Triple lines (statements):
#     ex:Electron ex:hasCharge "-1"^^xsd:integer .
#     ex:Water ex:hasMolecularFormula "H2O" .
#     etc.
#     Every line that ends with ' .' and contains a subject–predicate–object
#     is a triple (Turtle allows semicolon and comma abbreviations too).
#
#   Literal vs URIRef as object:
#     Literal  → appears as a quoted string, e.g. "H2O" or "-1"^^xsd:integer
#     URIRef   → appears as ex:SomeName or a full <http://...> angle-bracket URI
#
#   Example from the output:
#     ex:Electron  ex:hasCharge  "-1"^^xsd:integer .   ← Literal (typed integer)
#     ex:Alice     ex:reportsTo  ex:Bob .               ← URIRef object
