"""
c10 — Equivalent Class: Auto-Classification
============================================
INTUITION FIRST:
  A subClassOf says: "if you're in class A, you're guaranteed to be in B."
  An equivalentClass says: "you're in class A if AND ONLY IF you meet these conditions."

  This is the difference between:
    NECESSARY: "all birds have wings" (being a bird requires wings)
    NECESSARY AND SUFFICIENT: "you're a bird if and only if you have wings,
                                are warm-blooded, and lay eggs"

  The N+S form enables AUTO-CLASSIFICATION:
  You add an individual. You state its properties.
  The reasoner figures out which classes it belongs to — without you
  explicitly typing it. The ontology classifies for you.

  This is the most powerful OWL feature for building intelligent systems.

REFERENCE:
  OWL equivalent class: https://www.w3.org/TR/owl2-primer/#Equivalent_Classes
  Defined classes in Protégé: https://protegewiki.stanford.edu/wiki/Defined_Classes
"""

from rdflib import Graph, Namespace, Literal, BNode
from rdflib.namespace import RDF, RDFS, XSD, OWL
import owlrl

EX = Namespace("http://example.org/")

def inferred_classes(g, individual):
    """Return list of class types (short names) inferred for an individual."""
    types = [
        str(o).split('/')[-1].split('#')[-1]
        for _, _, o in g.triples((individual, RDF.type, None))
        if str(o) not in (
            "http://www.w3.org/2002/07/owl#NamedIndividual",
            "http://www.w3.org/2002/07/owl#Thing",
        ) and not str(o).startswith("http://www.w3.org/1999/02/22-rdf-syntax-ns")
    ]
    return sorted(types)

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [Finance] — Auto-classify financial instruments
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("[Finance] Auto-classify instruments by their properties")
print("=" * 60)

g = Graph()
g.bind("ex",  EX)
g.bind("owl", OWL)

# Base class
g.add((EX.FinancialInstrument, RDF.type, OWL.Class))

# Subclasses defined by necessary conditions only (open: some instruments are both)
g.add((EX.EquityInstrument, RDF.type,        OWL.Class))
g.add((EX.EquityInstrument, RDFS.subClassOf, EX.FinancialInstrument))
g.add((EX.DebtInstrument,   RDF.type,        OWL.Class))
g.add((EX.DebtInstrument,   RDFS.subClassOf, EX.FinancialInstrument))

# EquityInstrument ≡ FinancialInstrument ∧ hasEquityFlag = true
# We model this via a property restriction
# Note: owlrl supports basic hasValue and someValuesFrom restrictions
g.add((EX.hasEquityFlag,  RDF.type, OWL.DatatypeProperty))
g.add((EX.hasDebtFlag,    RDF.type, OWL.DatatypeProperty))
g.add((EX.maturityYears,  RDF.type, OWL.DatatypeProperty))
g.add((EX.dividendPaying, RDF.type, OWL.DatatypeProperty))

# Equivalent class using hasValue restriction
equiv_equity = BNode()
g.add((EX.EquityInstrument, OWL.equivalentClass, equiv_equity))
g.add((equiv_equity, RDF.type, OWL.Restriction))
g.add((equiv_equity, OWL.onProperty, EX.hasEquityFlag))
g.add((equiv_equity, OWL.hasValue, Literal(True, datatype=XSD.boolean)))

equiv_debt = BNode()
g.add((EX.DebtInstrument, OWL.equivalentClass, equiv_debt))
g.add((equiv_debt, RDF.type, OWL.Restriction))
g.add((equiv_debt, OWL.onProperty, EX.hasDebtFlag))
g.add((equiv_debt, OWL.hasValue, Literal(True, datatype=XSD.boolean)))

# Individuals — typed only as FinancialInstrument, properties do the rest
for name, eq, debt, maturity in [
    ("AAPL_share",   True,  False, None),
    ("UST_10Y",      False, True,  10),
    ("Corp_Bond_GE", False, True,  5),
    ("Pref_Stock",   True,  True,  None),   # hybrid: both flags!
]:
    uri = EX[name]
    g.add((uri, RDF.type,         EX.FinancialInstrument))
    g.add((uri, EX.hasEquityFlag, Literal(eq, datatype=XSD.boolean)))
    g.add((uri, EX.hasDebtFlag,   Literal(debt, datatype=XSD.boolean)))
    if maturity:
        g.add((uri, EX.maturityYears, Literal(maturity, datatype=XSD.integer)))

print("BEFORE reasoning:")
for name in ["AAPL_share", "UST_10Y", "Corp_Bond_GE", "Pref_Stock"]:
    t = inferred_classes(g, EX[name])
    print(f"  {name:20s}: {t}")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)

print("\nAFTER reasoning (equivalent class conditions evaluated):")
for name in ["AAPL_share", "UST_10Y", "Corp_Bond_GE", "Pref_Stock"]:
    t = inferred_classes(g, EX[name])
    print(f"  {name:20s}: {t}")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [Medical] — Auto-classify patients by symptoms/diagnoses
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[Medical] Auto-classify patients by clinical criteria")
print("=" * 60)

g2 = Graph()
g2.bind("ex", EX)

# DiabetesType2 ≡ Patient ∧ hasHbA1c ≥ 6.5% ∧ hasFastingGlucose ≥ 126 mg/dL
# We simplify to a flag-based model for owlrl compatibility
g2.add((EX.Patient,           RDF.type, OWL.Class))
g2.add((EX.DiabetesType2,     RDF.type, OWL.Class))
g2.add((EX.Hypertension,      RDF.type, OWL.Class))
g2.add((EX.MetabolicSyndrome, RDF.type, OWL.Class))

for prop in [EX.highBloodSugar, EX.highBP, EX.obesity, EX.dyslipidemia]:
    g2.add((prop, RDF.type, OWL.DatatypeProperty))

# DiabetesType2 ≡ Patient with highBloodSugar
diab_equiv = BNode()
g2.add((EX.DiabetesType2, OWL.equivalentClass, diab_equiv))
g2.add((diab_equiv, RDF.type, OWL.Restriction))
g2.add((diab_equiv, OWL.onProperty, EX.highBloodSugar))
g2.add((diab_equiv, OWL.hasValue, Literal(True, datatype=XSD.boolean)))

# Add patients with clinical measurements
patients = [
    ("P1", True,  True,  True,  True),   # all criteria
    ("P2", True,  False, False, False),  # only high sugar → Diabetes
    ("P3", False, True,  False, False),  # only high BP   → Hypertension
    ("P4", False, False, False, False),  # healthy
]
for pid, sugar, bp, obese, dyslip in patients:
    uri = EX[pid]
    g2.add((uri, RDF.type,           EX.Patient))
    g2.add((uri, EX.highBloodSugar,  Literal(sugar,  datatype=XSD.boolean)))
    g2.add((uri, EX.highBP,          Literal(bp,     datatype=XSD.boolean)))
    g2.add((uri, EX.obesity,         Literal(obese,  datatype=XSD.boolean)))
    g2.add((uri, EX.dyslipidemia,    Literal(dyslip, datatype=XSD.boolean)))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g2)

print("Patient classifications (DiabetesType2 auto-classified):")
for pid in ["P1", "P2", "P3", "P4"]:
    t = inferred_classes(g2, EX[pid])
    print(f"  {pid}: {t}")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [OS/Linux] — Auto-classify processes
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[OS/Linux] Auto-classify processes by characteristics")
print("=" * 60)
print("""
  Concept (for manual implementation as TODO):

  DaemonProcess ≡ Process ∧ hasParentPID(1) ∧ hasTerminal(false)
  ZombieProcess ≡ Process ∧ hasState("Z") ∧ hasParentAlive(false)
  KernelThread  ≡ Process ∧ hasUID(0) ∧ hasVirtualMemory(0)

  If you add a process with PID=1234, ppid=1, terminal=false,
  the reasoner automatically classifies it as a DaemonProcess.
  This is how a monitoring system could auto-tag processes
  without hand-coding classification rules.
""")

print("""
KEY INSIGHT — The classification inversion:
  Without equivalentClass: YOU tell the system what each thing IS.
  With equivalentClass:    YOU tell the system what each thing HAS.
                           The system figures out what it IS.

  This is declarative knowledge engineering:
  define the conditions, not the labels.
  Add new instances → classification is automatic.
  Change the condition → all instances reclassify automatically.
""")

# ── TODO exercises ────────────────────────────────────────════════════════────
"""
TODO 1: [HR/Workplace] Define SeniorEmployee ≡ Employee ∧ yearsExperience ≥ 10.
        Use the hasValue restriction with a boolean flag 'isSenior'.
        Add 5 employees with varying seniority flags.
        After reasoning, query for all SeniorEmployee instances.

TODO 2: [Chemistry] Define Acid ≡ Substance ∧ hasPH_flag = "acidic".
        Define Base ≡ Substance ∧ hasPH_flag = "basic".
        Add HCl, NaOH, H2O, Ethanol with their pH flags.
        After reasoning, verify the auto-classification.

TODO 3: [KDE/Desktop] Define a WidgetDaemon ≡ KDEProcess ∧ providesWidget = true
                      ∧ runsInBackground = true.
        Add 3 KDE Plasma processes. After reasoning, find all WidgetDaemons.
"""
