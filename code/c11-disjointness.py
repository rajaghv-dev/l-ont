"""
c11 — Disjointness: Catching Contradictions
============================================
INTUITION FIRST:
  Disjointness says: "these two classes can NEVER share a member."
  Once you declare it, the reasoner watches for violations.

  Without disjointness, OWL's Open World Assumption means:
  "nothing is impossible unless you say so."
  Silently wrong data is invisible.

  With disjointness:
  "This thing is typed as BOTH Employer AND Employee in the same relation."
  → reasoner fires → contradiction detected → you fix the data.

  Disjointness is the cheapest, most underused form of data quality
  checking in knowledge graphs. Most ontology bugs are caught here.

REFERENCE:
  OWL disjoint classes: https://www.w3.org/TR/owl2-primer/#Disjoint_Classes
  Consistency checking: https://www.w3.org/TR/owl2-primer/#Ontology_Consistency
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL
import owlrl

EX = Namespace("http://example.org/")

def check_consistency(g, label):
    """
    Run the reasoner and look for owl:Nothing instances.
    owl:Nothing is the empty class — if something is typed as Nothing,
    the ontology is inconsistent.
    """
    g2 = Graph()
    for t in g:
        g2.add(t)
    try:
        owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g2)
        nothing_members = list(g2.triples((None, RDF.type, OWL.Nothing)))
        if nothing_members:
            for s, _, _ in nothing_members:
                print(f"  *** INCONSISTENCY: {str(s).split('/')[-1]} is typed as owl:Nothing ***")
        else:
            print(f"  {label}: consistent (no owl:Nothing instances)")
        return g2
    except Exception as e:
        print(f"  {label}: reasoner error — {e}")
        return g2

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [HR/Workplace] — Employment roles must be disjoint
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("[HR/Workplace] Disjoint employment roles")
print("=" * 60)

g1 = Graph()
g1.bind("ex", EX)

# Declare role classes
for cls in [EX.FullTimeEmployee, EX.Contractor, EX.Intern]:
    g1.add((cls, RDF.type, OWL.Class))

# Declare them mutually disjoint
disjoint_node1 = EX._disj1
g1.add((disjoint_node1, RDF.type,       OWL.AllDisjointClasses))
g1.add((disjoint_node1, OWL.members,    EX.FullTimeEmployee))
# Note: AllDisjointClasses requires rdf:List — use pairwise disjointWith for owlrl
g1.add((EX.FullTimeEmployee, OWL.disjointWith, EX.Contractor))
g1.add((EX.FullTimeEmployee, OWL.disjointWith, EX.Intern))
g1.add((EX.Contractor,       OWL.disjointWith, EX.Intern))

# VALID: Alice is a FullTimeEmployee
g1.add((EX.Alice, RDF.type, EX.FullTimeEmployee))
check_consistency(g1, "Alice as FullTimeEmployee only")

# INVALID: Bob is BOTH FullTimeEmployee AND Contractor
g1.add((EX.Bob, RDF.type, EX.FullTimeEmployee))
g1.add((EX.Bob, RDF.type, EX.Contractor))
check_consistency(g1, "Bob as both FullTime AND Contractor (should flag)")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [OS/Linux] — Process states are disjoint
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[OS/Linux] Process states are mutually exclusive")
print("=" * 60)

g2 = Graph()
g2.bind("ex", EX)

for state in [EX.RunningProcess, EX.SleepingProcess, EX.ZombieProcess, EX.StoppedProcess]:
    g2.add((state, RDF.type, OWL.Class))

# States are pairwise disjoint — a process is in exactly one state
states = [EX.RunningProcess, EX.SleepingProcess, EX.ZombieProcess, EX.StoppedProcess]
for i, s1 in enumerate(states):
    for s2 in states[i+1:]:
        g2.add((s1, OWL.disjointWith, s2))

g2.add((EX.bash_pid_1024, RDF.type, EX.RunningProcess))
check_consistency(g2, "bash as RunningProcess only")

# Data error: process marked as both Running and Zombie (common in buggy monitoring data)
g2.add((EX.sshd_pid_2048, RDF.type, EX.RunningProcess))
g2.add((EX.sshd_pid_2048, RDF.type, EX.ZombieProcess))
check_consistency(g2, "sshd as Running AND Zombie (data error)")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [Chemistry] — Matter state phases are disjoint
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[Chemistry] Matter phases are disjoint at a given temperature/pressure")
print("=" * 60)

g3 = Graph()
g3.bind("ex", EX)

for phase in [EX.Solid, EX.Liquid, EX.Gas, EX.Plasma]:
    g3.add((phase, RDF.type, OWL.Class))
for a, b in [(EX.Solid, EX.Liquid), (EX.Solid, EX.Gas), (EX.Solid, EX.Plasma),
             (EX.Liquid, EX.Gas), (EX.Liquid, EX.Plasma), (EX.Gas, EX.Plasma)]:
    g3.add((a, OWL.disjointWith, b))

g3.add((EX.Water_at_25C, RDF.type, EX.Liquid))
check_consistency(g3, "Water at 25°C as Liquid")

g3.add((EX.IceWater_bug, RDF.type, EX.Solid))
g3.add((EX.IceWater_bug, RDF.type, EX.Liquid))  # bug: same sample can't be both
check_consistency(g3, "IceWater as both Solid AND Liquid (flags boundary condition)")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [Legal] — Legal entity types
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[Legal] Entity types: NaturalPerson vs LegalPerson are disjoint")
print("=" * 60)

g4 = Graph()
g4.bind("ex", EX)
g4.add((EX.NaturalPerson, RDF.type,       OWL.Class))
g4.add((EX.LegalPerson,   RDF.type,       OWL.Class))
g4.add((EX.NaturalPerson, OWL.disjointWith, EX.LegalPerson))
# (in law: a corporation is a LegalPerson but NOT a NaturalPerson)

g4.add((EX.Alice,    RDF.type, EX.NaturalPerson))
g4.add((EX.AcmeCorp, RDF.type, EX.LegalPerson))
check_consistency(g4, "Alice (natural) + Acme (legal) — no overlap")

# Data error from a bad import that types a company as a natural person too
g4.add((EX.AcmeCorp, RDF.type, EX.NaturalPerson))
check_consistency(g4, "Acme typed as both LegalPerson AND NaturalPerson (import error)")

print("""
KEY INSIGHT:
  Disjointness is a FREE consistency oracle.
  Every owl:disjointWith axiom you add is a data-quality rule
  that fires automatically — forever — on every new triple.

  Real-world payoff by domain:
  [HR]      Catches employees classified in two mutually-exclusive payroll buckets.
  [Finance] Catches securities double-classified as equity AND debt in a portfolio.
  [Medical] Catches patients typed with two contradictory diagnoses (e.g., alive AND deceased).
  [OS]      Catches processes in impossible state combinations.
  [Legal]   Catches entities with incompatible legal personhood.
  [HW/Chip] Catches signals annotated as both analog AND digital.

  The cost: you must declare the disjointness explicitly.
  OWL never assumes classes are disjoint — you earn the check.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: [Physics] Particle types: Fermion and Boson are disjoint
        (no particle can be both). Add the Higgs boson (a Boson)
        and an Electron (a Fermion). Verify consistency.
        Then add a 'Higgstron' typed as both — confirm the inconsistency.

TODO 2: [Finance] Equity and Debt are NOT always disjoint (convertible bonds
        exist). Design an ontology that represents this nuance:
        - Declare Equity and Debt as disjoint in standard cases
        - Define a ConvertibleBond class that is a subclass of Debt but
          has a 'conversionRight' property
        - How do you avoid the disjointness contradiction?

TODO 3: [KDE/Desktop] KDE Plasma widgets can be either a Plasmoid or an
        AppletContainer, but not both. Declare disjointness and verify
        with 3 test cases: one valid Plasmoid, one valid AppletContainer,
        one invalid entity typed as both.
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1: [Physics] Fermion/Boson disjointness
print("\n" + "=" * 60)
print("[Physics] Fermion / Boson — particles are disjoint by spin")
print("=" * 60)

g5 = Graph()
g5.bind("ex", EX)

g5.add((EX.Fermion, RDF.type, OWL.Class))
g5.add((EX.Boson,   RDF.type, OWL.Class))
g5.add((EX.Fermion, OWL.disjointWith, EX.Boson))

# Valid particles
g5.add((EX.HiggsBoson, RDF.type, EX.Boson))
g5.add((EX.Electron,   RDF.type, EX.Fermion))
check_consistency(g5, "HiggsBoson (Boson) + Electron (Fermion) — valid")

# A 'Higgstron' typed as both — should flag inconsistency
g5.add((EX.Higgstron, RDF.type, EX.Boson))
g5.add((EX.Higgstron, RDF.type, EX.Fermion))
check_consistency(g5, "Higgstron as both Boson AND Fermion (impossible)")

# TODO 2: [Finance] Equity/Debt nuance with ConvertibleBond
print("\n" + "=" * 60)
print("[Finance] Equity vs Debt — handling convertible bonds")
print("=" * 60)

# Answer: The key is NOT to subclass ConvertibleBond under Equity.
# A ConvertibleBond IS a Debt instrument that grants a future conversion RIGHT,
# but it does not simultaneously become an Equity instrument until conversion
# actually occurs.  We represent the right as a property, not a type.
#
# Pattern: keep the disjointness on Equity/Debt; model the conversion as
# a datatype property (conversionRight: boolean).  This way:
#   - ConvertibleBond is a Debt (satisfies financial reporting rules)
#   - ConvertibleBond is NOT an Equity (no OWL contradiction)
#   - The conversion right is captured without violating disjointness

g6 = Graph()
g6.bind("ex", EX)

g6.add((EX.Equity,           RDF.type, OWL.Class))
g6.add((EX.Debt,             RDF.type, OWL.Class))
g6.add((EX.Equity,           OWL.disjointWith, EX.Debt))

# ConvertibleBond is a subclass of Debt, not Equity
g6.add((EX.ConvertibleBond,  RDF.type,         OWL.Class))
g6.add((EX.ConvertibleBond,  RDFS.subClassOf,  EX.Debt))
# The 'conversion right' is a DatatypeProperty, not a type
g6.add((EX.conversionRight,  RDF.type,         OWL.DatatypeProperty))

g6.add((EX.CB_001,   RDF.type, EX.ConvertibleBond))
g6.add((EX.CB_001,   EX.conversionRight, Literal(True, datatype=XSD.boolean)))
check_consistency(g6, "ConvertibleBond as Debt with conversionRight property — valid")

# What would break: do NOT add (EX.CB_001, RDF.type, EX.Equity)
# That would trigger the disjointness violation.
print("  [Finance] Key point: model 'has conversion right' as a property,")
print("  not as a second type assignment.  Disjointness is preserved.")

# TODO 3: [KDE/Desktop] Plasmoid vs AppletContainer disjointness
print("\n" + "=" * 60)
print("[KDE/Desktop] Plasmoid vs AppletContainer — disjoint widget types")
print("=" * 60)

g7 = Graph()
g7.bind("ex", EX)

g7.add((EX.Plasmoid,          RDF.type, OWL.Class))
g7.add((EX.AppletContainer,   RDF.type, OWL.Class))
g7.add((EX.Plasmoid,          OWL.disjointWith, EX.AppletContainer))

# Case 1: valid Plasmoid
g7.add((EX.ClockWidget,       RDF.type, EX.Plasmoid))
check_consistency(g7, "ClockWidget as Plasmoid — valid")

# Case 2: valid AppletContainer
g7.add((EX.SystemTrayContainer, RDF.type, EX.AppletContainer))
check_consistency(g7, "SystemTrayContainer as AppletContainer — valid")

# Case 3: invalid — typed as both
g7.add((EX.BrokenWidget,      RDF.type, EX.Plasmoid))
g7.add((EX.BrokenWidget,      RDF.type, EX.AppletContainer))
check_consistency(g7, "BrokenWidget as both Plasmoid AND AppletContainer (invalid)")
