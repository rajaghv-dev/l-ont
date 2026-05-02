"""
c08 — SubClassOf and the Inference Payoff
==========================================
INTUITION FIRST:
  When you declare:  Dog subClassOf Animal
  You are making a PROMISE: "every dog is guaranteed to be an animal."

  A reasoner uses this promise to DERIVE facts you never explicitly stated.
  You say: "Fido is a Dog."
  The reasoner infers: "therefore Fido is an Animal."
  You never wrote "Fido is an Animal" — the reasoner figured it out.

  This is the payoff of formal hierarchies. Without inference,
  you'd have to manually type every individual with every ancestor class.
  With inference, you type it once at the bottom, and everything above
  is derived automatically.

  This exercise uses owlrl — a pure-Python OWL RL reasoner
  that plugs directly into rdflib. No Java required.

REFERENCE:
  OWL subClassOf: https://www.w3.org/TR/owl2-primer/#Class_Hierarchies
  owlrl: https://github.com/RDFLib/OWL-RL
  OWL RL profile: https://www.w3.org/TR/owl2-profiles/#OWL_2_RL
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL
import owlrl

EX = Namespace("http://example.org/")

def print_types(g, individual, label):
    types = [str(o).split('/')[-1].split('#')[-1]
             for _, _, o in g.triples((individual, RDF.type, None))
             if str(o) not in ("http://www.w3.org/2002/07/owl#NamedIndividual",)]
    print(f"  {label:20s}: {', '.join(sorted(types))}")

# ── Build hierarchy ───────────────────────────────────────────────────────────
g = Graph()
g.bind("ex", EX)

# [Medical] Drug classification hierarchy
hierarchy = [
    (EX.Substance,      None),
    (EX.Drug,           EX.Substance),
    (EX.Antibiotic,     EX.Drug),
    (EX.Antiviral,      EX.Drug),
    (EX.Analgesic,      EX.Drug),
    (EX.BetaLactam,     EX.Antibiotic),      # subtype of antibiotic
    (EX.Penicillin,     EX.BetaLactam),      # subtype of beta-lactam
]
for cls, parent in hierarchy:
    g.add((cls, RDF.type, OWL.Class))
    if parent:
        g.add((cls, RDFS.subClassOf, parent))

# Individuals — typed only at their most specific class
g.add((EX.Amoxicillin,  RDF.type, EX.Penicillin))   # bottom of the chain
g.add((EX.Ibuprofen,    RDF.type, EX.Analgesic))
g.add((EX.Oseltamivir,  RDF.type, EX.Antiviral))

print("=== BEFORE reasoning ===")
for ind in [EX.Amoxicillin, EX.Ibuprofen, EX.Oseltamivir]:
    print_types(g, ind, str(ind).split('/')[-1])

# ── Apply OWL RL reasoner ─────────────────────────────────────────────────────
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)

print("\n=== AFTER reasoning (owlrl expanded the graph) ===")
for ind in [EX.Amoxicillin, EX.Ibuprofen, EX.Oseltamivir]:
    print_types(g, ind, str(ind).split('/')[-1])

print(f"\nTriples before: ~12  |  After: {len(g)}")
print("  (reasoner added ancestor-type triples automatically)\n")

# ── Now the SPARQL query works without UNION ──────────────────────────────────
print("=== SPARQL: find all drugs (using inferred types) ===")
q = """
PREFIX ex: <http://example.org/>
SELECT ?drug WHERE {
    ?drug a ex:Drug .
}
"""
results = list(g.query(q))
for row in results:
    print(f"  {str(row.drug).split('/')[-1]}")

# ── Same pattern — 4 more domains ─────────────────────────────────────────────
print("\n=== [OS/Linux] File-type hierarchy ===")
g2 = Graph()
g2.bind("ex", EX)

os_hierarchy = [
    (EX.FSObject,       None),
    (EX.File,           EX.FSObject),
    (EX.RegularFile,    EX.File),
    (EX.ExecutableFile, EX.RegularFile),
    (EX.SharedLibrary,  EX.ExecutableFile),   # .so file IS-A executable IS-A file
    (EX.Directory,      EX.FSObject),
    (EX.SymLink,        EX.FSObject),
]
for cls, parent in os_hierarchy:
    g2.add((cls, RDF.type, OWL.Class))
    if parent:
        g2.add((cls, RDFS.subClassOf, parent))

g2.add((EX.libc_so_6, RDF.type, EX.SharedLibrary))
g2.add((EX.bash,      RDF.type, EX.ExecutableFile))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g2)

for ind in [EX.libc_so_6, EX.bash]:
    print_types(g2, ind, str(ind).split('/')[-1])

# [HW/Chip] Cache hierarchy
print("\n=== [HW/Chip] Cache memory hierarchy ===")
g3 = Graph()
g3.bind("ex", EX)
for cls, parent in [
    (EX.MemoryUnit,   None),
    (EX.Cache,        EX.MemoryUnit),
    (EX.OnChipCache,  EX.Cache),
    (EX.L1Cache,      EX.OnChipCache),
    (EX.L1ICache,     EX.L1Cache),    # instruction cache
    (EX.L1DCache,     EX.L1Cache),    # data cache
]:
    g3.add((cls, RDF.type, OWL.Class))
    if parent:
        g3.add((cls, RDFS.subClassOf, parent))

g3.add((EX.Cortex_A78_L1I, RDF.type, EX.L1ICache))
g3.add((EX.Cortex_A78_L1I, EX.sizeKB, Literal(64, datatype=XSD.integer)))
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g3)
print_types(g3, EX.Cortex_A78_L1I, "Cortex_A78_L1I")

# [Legal] Statute type hierarchy
print("\n=== [Legal] Instrument hierarchy ===")
g4 = Graph()
g4.bind("ex", EX)
for cls, parent in [
    (EX.LegalInstrument,      None),
    (EX.Legislation,          EX.LegalInstrument),
    (EX.EULegislation,        EX.Legislation),
    (EX.EURegulation,         EX.EULegislation),
    (EX.EUDirective,          EX.EULegislation),
    (EX.DataProtectionLaw,    EX.EURegulation),
]:
    g4.add((cls, RDF.type, OWL.Class))
    if parent:
        g4.add((cls, RDFS.subClassOf, parent))

g4.add((EX.GDPR, RDF.type, EX.DataProtectionLaw))
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g4)
print_types(g4, EX.GDPR, "GDPR")

print("""
KEY INSIGHT:
  SubClassOf encodes a UNIVERSAL PROMISE about a class.
  Every axiom of the form "A subClassOf B" effectively says:
  "For all x, if x is A then x is B" — first-order logic.

  The reasoner applies this modus ponens chain up the entire hierarchy.
  You get all ancestor types for free.

  In real systems: SNOMED CT's 350,000-class hierarchy means
  a query for "fracture" automatically returns all 200+ specific
  fracture subtypes — because the reasoner resolved the chain.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: [Math] Build a number hierarchy:
          MathObject → Number → Real → Rational → Integer → NaturalNumber
        Add three individuals (Pi as Real, 3.14 as Rational, 42 as NaturalNumber).
        Run the reasoner. Which ancestors does 42 inherit?

TODO 2: [Finance] Create:
          FinancialInstrument → Security → Equity → CommonStock
                                        → Debt   → CorporateBond
        Add Apple's common stock as an individual.
        After reasoning, verify it is typed as Security, Equity, AND FinancialInstrument.

TODO 3: What would happen if you added:
          ex:Amoxicillin  rdfs:subClassOf  ex:Drug .   ← class axiom, not a:
        instead of:
          ex:Amoxicillin  rdf:type  ex:Penicillin .    ← instance declaration
        Try it. What types does Amoxicillin get? Why is the result different?
        (This is the class-vs-individual confusion — a fundamental OWL pitfall.)
"""
