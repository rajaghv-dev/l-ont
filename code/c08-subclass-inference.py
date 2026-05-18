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

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
print("\n=== TODO 1: [Math] Number hierarchy ===")
g_math = Graph()
g_math.bind("ex", EX)

math_hierarchy = [
    (EX.MathObject,    None),
    (EX.Number,        EX.MathObject),
    (EX.Real,          EX.Number),
    (EX.Rational,      EX.Real),
    (EX.Integer,       EX.Rational),
    (EX.NaturalNumber, EX.Integer),
]
for cls, parent in math_hierarchy:
    g_math.add((cls, RDF.type, OWL.Class))
    if parent:
        g_math.add((cls, RDFS.subClassOf, parent))

# Individuals typed at their most specific class
g_math.add((EX.Pi,       RDF.type, EX.Real))          # π is irrational → Real only
g_math.add((EX.Num_3_14, RDF.type, EX.Rational))      # 3.14 = 314/100 → Rational
g_math.add((EX.Num_42,   RDF.type, EX.NaturalNumber)) # 42 → bottom of chain

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_math)

print("  After reasoning — inferred types per individual:")
for ind, label in [(EX.Pi, "Pi"), (EX.Num_3_14, "3.14"), (EX.Num_42, "42")]:
    print_types(g_math, ind, label)
# Answer: 42 inherits NaturalNumber, Integer, Rational, Real, Number, MathObject
# — the full ancestor chain up to the root.

# TODO 2:
print("\n=== TODO 2: [Finance] Instrument hierarchy ===")
g_fin = Graph()
g_fin.bind("ex", EX)

fin_hierarchy = [
    (EX.FinancialInstrument, None),
    (EX.Security,            EX.FinancialInstrument),
    (EX.Equity,              EX.Security),
    (EX.CommonStock,         EX.Equity),
    (EX.Debt,                EX.Security),
    (EX.CorporateBond,       EX.Debt),
]
for cls, parent in fin_hierarchy:
    g_fin.add((cls, RDF.type, OWL.Class))
    if parent:
        g_fin.add((cls, RDFS.subClassOf, parent))

g_fin.add((EX.AAPL_CommonStock, RDF.type, EX.CommonStock))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_fin)

print("  AAPL_CommonStock inferred types:")
print_types(g_fin, EX.AAPL_CommonStock, "AAPL_CommonStock")
# Verified: CommonStock → Equity → Security → FinancialInstrument all appear.

# TODO 3:
print("\n=== TODO 3: class-vs-individual confusion ===")
g_pitfall = Graph()
g_pitfall.bind("ex", EX)

# Rebuild the drug hierarchy
for cls, parent in [
    (EX.Substance,  None),
    (EX.Drug,       EX.Substance),
    (EX.Antibiotic, EX.Drug),
    (EX.BetaLactam, EX.Antibiotic),
    (EX.Penicillin, EX.BetaLactam),
]:
    g_pitfall.add((cls, RDF.type, OWL.Class))
    if parent:
        g_pitfall.add((cls, RDFS.subClassOf, parent))

# WRONG: treat Amoxicillin as a CLASS, not an individual
g_pitfall.add((EX.Amoxicillin, RDFS.subClassOf, EX.Drug))  # class axiom, not rdf:type

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_pitfall)

print("  With rdfs:subClassOf instead of rdf:type:")
print_types(g_pitfall, EX.Amoxicillin, "Amoxicillin")
# Answer: Amoxicillin gets NO rdf:type triples at all (it has no types — it IS a class).
# The reasoner treats it as a class expression: Amoxicillin subClassOf Drug subClassOf
# Substance. Nothing is inferred about what TYPE Amoxicillin is, because you never
# said "Amoxicillin is a thing" — you said "Amoxicillin is a category of things."
# This is the OWL pitfall: confusing a class (a set) with an individual (a member).
# Consequence: SPARQL queries like "?x a ex:Drug" will NEVER return Amoxicillin,
# because it's not an instance — it's treated as a class in the ontology.
