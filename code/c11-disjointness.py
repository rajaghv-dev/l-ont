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
