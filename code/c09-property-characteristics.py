"""
c09 — Property Characteristics: Properties That Reason
=======================================================
INTUITION FIRST:
  Not all relations behave the same way.
    - "is ancestor of" transfers along chains: if A → B → C, then A → C.
      (transitive)
    - "is married to" goes both ways: if A married B, then B married A.
      (symmetric)
    - "has social security number" — each person has exactly one.
      (functional)
    - "is parent of" never loops back: you can't be your own parent.
      (irreflexive + asymmetric)

  Declaring these characteristics is not just documentation.
  A reasoner will USE them to derive new triples automatically,
  and to detect contradictions when data violates them.

  This is where ontology beats a relational schema:
  you encode the SEMANTICS of a relation, not just its name.

REFERENCE:
  OWL property characteristics: https://www.w3.org/TR/owl2-primer/#Property_Characteristics
  owlrl property support: https://owl-rl.readthedocs.io
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL
import owlrl

EX = Namespace("http://example.org/")

def edges(g, prop, label):
    """Print all triples for a given property."""
    print(f"\n  [{label}] All {prop.split('/')[-1]} triples:")
    for s, p, o in g.triples((None, prop, None)):
        s_l = str(s).split('/')[-1]
        o_l = str(o).split('/')[-1]
        print(f"    {s_l:20s} → {o_l}")

# ═══════════════════════════════════════════════════════════════════════════════
# CHARACTERISTIC 1: TRANSITIVE
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("TRANSITIVE: if A→B and B→C then A→C")
print("=" * 60)

# [HW/Chip] containedIn: transistor in core, core in die, die in package
g1 = Graph()
g1.bind("ex", EX)
g1.add((EX.containedIn, RDF.type, OWL.ObjectProperty))
g1.add((EX.containedIn, RDF.type, OWL.TransitiveProperty))

g1.add((EX.Transistor_Q1, EX.containedIn, EX.ComputeCore0))
g1.add((EX.ComputeCore0,  EX.containedIn, EX.ProcessorDie))
g1.add((EX.ProcessorDie,  EX.containedIn, EX.CPUPackage))

print("  BEFORE reasoning:")
edges(g1, EX.containedIn, "HW/Chip")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g1)
print("  AFTER reasoning (transitive closure derived):")
edges(g1, EX.containedIn, "HW/Chip")

# [Legal] jurisdictionWithin: city ⊂ county ⊂ state ⊂ country
g1b = Graph()
g1b.bind("ex", EX)
g1b.add((EX.jurisdictionWithin, RDF.type, OWL.ObjectProperty))
g1b.add((EX.jurisdictionWithin, RDF.type, OWL.TransitiveProperty))
g1b.add((EX.Austin,  EX.jurisdictionWithin, EX.Travis_County))
g1b.add((EX.Travis_County, EX.jurisdictionWithin, EX.Texas))
g1b.add((EX.Texas,   EX.jurisdictionWithin, EX.USA))
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g1b)
edges(g1b, EX.jurisdictionWithin, "Legal")

# ═══════════════════════════════════════════════════════════════════════════════
# CHARACTERISTIC 2: SYMMETRIC
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("SYMMETRIC: if A→B then B→A")
print("=" * 60)

# [Chemistry] hasBond: if atom A bonds to B, then B bonds to A
g2 = Graph()
g2.bind("ex", EX)
g2.add((EX.hasBond, RDF.type, OWL.ObjectProperty))
g2.add((EX.hasBond, RDF.type, OWL.SymmetricProperty))

g2.add((EX.Carbon1,   EX.hasBond, EX.Carbon2))
g2.add((EX.Carbon1,   EX.hasBond, EX.Hydrogen1))
g2.add((EX.Carbon2,   EX.hasBond, EX.Hydrogen2))

print("  BEFORE reasoning:")
edges(g2, EX.hasBond, "Chemistry")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g2)
print("  AFTER reasoning (reverse bonds inferred):")
edges(g2, EX.hasBond, "Chemistry")

# [HR/Workplace] colleague: symmetric by definition
g2b = Graph()
g2b.bind("ex", EX)
g2b.add((EX.isColleagueOf, RDF.type, OWL.SymmetricProperty))
g2b.add((EX.Alice, EX.isColleagueOf, EX.Bob))
g2b.add((EX.Alice, EX.isColleagueOf, EX.Carol))
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g2b)
edges(g2b, EX.isColleagueOf, "HR/Workplace")

# ═══════════════════════════════════════════════════════════════════════════════
# CHARACTERISTIC 3: FUNCTIONAL (at most one value per subject)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("FUNCTIONAL: each subject has at most one value")
print("            → two different objects inferred to be the same (sameAs)")
print("=" * 60)

# [OS/Linux] hasPID — each process has exactly one PID
g3 = Graph()
g3.bind("ex", EX)
g3.add((EX.hasPID, RDF.type, OWL.DatatypeProperty))
g3.add((EX.hasPID, RDF.type, OWL.FunctionalProperty))
g3.add((EX.Process_systemd, EX.hasPID, Literal(1, datatype=XSD.integer)))

# [Finance] hasCUSIP — each US security has exactly one CUSIP
g3.add((EX.hasCUSIP, RDF.type, OWL.DatatypeProperty))
g3.add((EX.hasCUSIP, RDF.type, OWL.FunctionalProperty))
g3.add((EX.AAPL_share, EX.hasCUSIP, Literal("037833100")))

print("  FunctionalProperty declared for: hasPID, hasCUSIP")
print("  If two values are found for the same subject,")
print("  the reasoner infers both values are owl:sameAs each other.")
print("  (or raises inconsistency in strict DL mode)")

# ═══════════════════════════════════════════════════════════════════════════════
# CHARACTERISTIC 4: INVERSE
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("INVERSE: if A --p--> B then B --q--> A")
print("=" * 60)

# [HR/Workplace] manages ↔ reportsTo
g4 = Graph()
g4.bind("ex", EX)
g4.add((EX.manages,   RDF.type,         OWL.ObjectProperty))
g4.add((EX.reportsTo, RDF.type,         OWL.ObjectProperty))
g4.add((EX.manages,   OWL.inverseOf,    EX.reportsTo))

g4.add((EX.Alice, EX.manages, EX.Bob))
g4.add((EX.Alice, EX.manages, EX.Carol))
# We only asserted manages — reportsTo is inferred

print("  BEFORE reasoning (only 'manages' triples):")
edges(g4, EX.manages,   "HR")
edges(g4, EX.reportsTo, "HR")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g4)
print("  AFTER reasoning (reportsTo inferred from manages + inverseOf):")
edges(g4, EX.reportsTo, "HR")

# [Math] subsetOf ↔ isSupersetOf
g4b = Graph()
g4b.bind("ex", EX)
g4b.add((EX.subsetOf,    OWL.inverseOf, EX.isSupersetOf))
g4b.add((EX.Integers,    EX.subsetOf,   EX.Reals))
g4b.add((EX.Naturals,    EX.subsetOf,   EX.Integers))
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g4b)
edges(g4b, EX.isSupersetOf, "Math — supersetOf (inferred)")

# ═══════════════════════════════════════════════════════════════════════════════
# CHARACTERISTIC 5: ASYMMETRIC + IRREFLEXIVE
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("ASYMMETRIC: if A→B then NOT B→A")
print("IRREFLEXIVE: A cannot relate to itself")
print("=" * 60)
print("""
  [HR/Workplace] isDirectReportOf is asymmetric:
    if Alice isDirectReportOf Bob, then Bob is NOT a direct report of Alice.
    A manager cannot also be their subordinate's subordinate.
    Declaring asymmetric lets the reasoner detect org chart cycles.

  [OS/Linux] spawns (process creation) is asymmetric:
    if init spawned systemd, systemd did not spawn init.
    AND irreflexive: a process cannot spawn itself (no PID 1 spawning PID 1).

  [Math] strictlyLessThan (<) is asymmetric and irreflexive:
    if 3 < 5 then NOT 5 < 3.  AND NOT 3 < 3.

  [Physics] isCausedBy: causation is asymmetric and irreflexive —
    if event A caused event B, then B did not cause A.
    (This encodes the arrow of time in the ontology.)
""")

print("""
KEY INSIGHT:
  Property characteristics are compressed ontological knowledge.
  "transitiveProperty" is shorthand for:
    ∀x,y,z: hasPart(x,y) ∧ hasPart(y,z) → hasPart(x,z)
  One declaration replaces infinite axioms.
  The reasoner handles all instantiations automatically.

  In chip design: transitivity of containedIn means you can ask
  "what does CPU package X contain?" and get transistors, gates,
  cells, cores — the full containment chain — from one query.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: [Physics] Model a food chain: Wolf eats Deer, Deer eats Grass.
        Is 'eats' transitive? Add it as transitive and reason.
        Does "Wolf eats Grass" get inferred? Is that biologically correct?
        What does this tell you about when NOT to use transitivity?

TODO 2: [OS/Linux] Model Linux package dependencies (A dependsOn B).
        Is 'dependsOn' transitive? Add 3 packages with a 3-step chain.
        Run the reasoner and verify the transitive closure.
        Now: what would happen if you created a circular dependency (A→B→A)?

TODO 3: [Math] Define a 'divides' property (e.g., 2 divides 4, 4 divides 8).
        Is it transitive? Symmetric? Functional? Asymmetric?
        Add the correct characteristics and verify with at least one inference.
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
print("\n" + "=" * 60)
print("TODO 1: [Ecology] 'eats' as transitive — food chain experiment")
print("=" * 60)

g_food = Graph()
g_food.bind("ex", EX)
g_food.add((EX.eats, RDF.type, OWL.ObjectProperty))
g_food.add((EX.eats, RDF.type, OWL.TransitiveProperty))

g_food.add((EX.Wolf, EX.eats, EX.Deer))
g_food.add((EX.Deer, EX.eats, EX.Grass))

print("  BEFORE reasoning:")
edges(g_food, EX.eats, "Ecology")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_food)
print("  AFTER reasoning:")
edges(g_food, EX.eats, "Ecology")

# Answer: Yes, "Wolf eats Grass" IS inferred — but it's biologically WRONG.
# Wolves don't eat grass. This shows the ontology model is technically valid
# but ecologically misleading. The problem: "eats" in a food chain describes
# a DIRECT predation relation, not a chain of energy transfer.
# The correct model would be "hasPrey" (not transitive) + a separate property
# "isPartOfFoodChainWith" (transitive). Lesson: transitivity must match the
# real-world semantics of the relation, not just its graph structure.
print("""
  Answer: "Wolf eats Grass" IS inferred — but it's biologically wrong.
  Wolves don't eat grass. Transitivity here models energy-chain reachability,
  not direct predation. This is a domain mismatch:
  use a separate 'energyFlowsTo' (transitive) vs 'directlyPreys' (not transitive).
  Rule of thumb: only declare transitive if "A→B→C implies A→C" is ALWAYS true.
""")

# TODO 2:
print("=" * 60)
print("TODO 2: [OS/Linux] Package dependencies — transitive closure")
print("=" * 60)

g_pkg = Graph()
g_pkg.bind("ex", EX)
g_pkg.add((EX.dependsOn, RDF.type, OWL.ObjectProperty))
g_pkg.add((EX.dependsOn, RDF.type, OWL.TransitiveProperty))

# 3-step chain: vim → python3 → libpython → libc
g_pkg.add((EX.vim,       EX.dependsOn, EX.python3))
g_pkg.add((EX.python3,   EX.dependsOn, EX.libpython))
g_pkg.add((EX.libpython, EX.dependsOn, EX.libc))

print("  BEFORE reasoning (explicit deps only):")
edges(g_pkg, EX.dependsOn, "pkg")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_pkg)
print("  AFTER reasoning (transitive closure = all indirect deps visible):")
edges(g_pkg, EX.dependsOn, "pkg")

# What happens with a circular dependency (A→B→A)?
# In OWL RL, transitivity + a cycle causes the reasoner to infer:
# A dependsOn A (A depends on itself) — which is technically "correct" under
# the axioms but signals a broken dependency graph. A strict checker would
# flag this as an inconsistency if dependsOn were also declared Irreflexive.
print("""
  Circular dependency (A→B→A): the reasoner would infer A dependsOn A.
  If 'dependsOn' were also IrreflexiveProperty, this is a contradiction —
  the reasoner detects the cycle as an inconsistency. Without Irreflexive,
  it silently accepts the loop. Real package managers (apt, dnf) use
  separate cycle-detection outside the ontology layer.
""")

# TODO 3:
print("=" * 60)
print("TODO 3: [Math] 'divides' — choosing the right characteristics")
print("=" * 60)

# Analysis:
#   Transitive?  YES — if 2|4 and 4|8, then 2|8. ✓
#   Symmetric?   NO  — 2|4 but 4 does not divide 2. ✗
#   Functional?  NO  — 2 divides 4 AND 6 AND 8 (multiple values). ✗
#   Asymmetric?  NO  — 4|4 (every number divides itself), so it's not asymmetric.
#                      It IS antisymmetric (if a|b and b|a then a=b),
#                      but OWL doesn't have antisymmetric directly.
# Verdict: declare TRANSITIVE only.

g_div = Graph()
g_div.bind("ex", EX)
g_div.add((EX.divides, RDF.type, OWL.ObjectProperty))
g_div.add((EX.divides, RDF.type, OWL.TransitiveProperty))
# NOT symmetric (2|4 ≠ 4|2), NOT functional (2 divides many), NOT asymmetric (a|a)

g_div.add((EX.n2, EX.divides, EX.n4))
g_div.add((EX.n4, EX.divides, EX.n8))
g_div.add((EX.n2, EX.divides, EX.n6))   # 2 also divides 6

print("  BEFORE reasoning:")
edges(g_div, EX.divides, "Math")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_div)
print("  AFTER reasoning (transitive: 2 divides 8 inferred):")
edges(g_div, EX.divides, "Math")

print("""
  Summary:
    divides IS transitive:   2|4, 4|8 → 2|8  ✓  (inferred above)
    divides NOT symmetric:   2|4 but 4 does not divide 2
    divides NOT functional:  2 divides 4 AND 6 AND 8 (multiple objects)
    divides NOT asymmetric:  n|n for any n (every number divides itself)
  The only declared characteristic should be TransitiveProperty.
""")
