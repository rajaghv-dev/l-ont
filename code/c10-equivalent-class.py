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

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
print("\n" + "=" * 60)
print("TODO 1: [HR] SeniorEmployee auto-classification")
print("=" * 60)

g_hr = Graph()
g_hr.bind("ex", EX)

g_hr.add((EX.Employee,       RDF.type, OWL.Class))
g_hr.add((EX.SeniorEmployee, RDF.type, OWL.Class))
g_hr.add((EX.SeniorEmployee, RDFS.subClassOf, EX.Employee))
g_hr.add((EX.isSenior,       RDF.type, OWL.DatatypeProperty))

# SeniorEmployee ≡ Employee ∧ isSenior = true
senior_equiv = BNode()
g_hr.add((EX.SeniorEmployee, OWL.equivalentClass, senior_equiv))
g_hr.add((senior_equiv, RDF.type,        OWL.Restriction))
g_hr.add((senior_equiv, OWL.onProperty,  EX.isSenior))
g_hr.add((senior_equiv, OWL.hasValue,    Literal(True, datatype=XSD.boolean)))

# 5 employees with varying seniority
staff = [
    ("Alice",   True,   12),
    ("Bob",     False,  3),
    ("Carol",   True,   15),
    ("David",   False,  7),
    ("Eve",     True,   11),
]
for name, senior, years in staff:
    uri = EX[name]
    g_hr.add((uri, RDF.type,      EX.Employee))
    g_hr.add((uri, EX.isSenior,   Literal(senior, datatype=XSD.boolean)))
    g_hr.add((uri, EX.yearsExp,   Literal(years,  datatype=XSD.integer)))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_hr)

q_senior = """
PREFIX ex: <http://example.org/>
SELECT ?emp WHERE {
    ?emp a ex:SeniorEmployee .
}
ORDER BY ?emp
"""
print("  Auto-classified SeniorEmployee instances:")
for row in g_hr.query(q_senior):
    name = str(row.emp).split('/')[-1]
    print(f"    {name}")

# TODO 2:
print("\n" + "=" * 60)
print("TODO 2: [Chemistry] Acid/Base auto-classification")
print("=" * 60)

g_chem = Graph()
g_chem.bind("ex", EX)

g_chem.add((EX.Substance, RDF.type, OWL.Class))
g_chem.add((EX.Acid,      RDF.type, OWL.Class))
g_chem.add((EX.Base,      RDF.type, OWL.Class))
g_chem.add((EX.Acid, RDFS.subClassOf, EX.Substance))
g_chem.add((EX.Base, RDFS.subClassOf, EX.Substance))
g_chem.add((EX.hasPH_flag, RDF.type, OWL.DatatypeProperty))

# Acid ≡ Substance ∧ hasPH_flag = "acidic"
acid_equiv = BNode()
g_chem.add((EX.Acid, OWL.equivalentClass, acid_equiv))
g_chem.add((acid_equiv, RDF.type,       OWL.Restriction))
g_chem.add((acid_equiv, OWL.onProperty, EX.hasPH_flag))
g_chem.add((acid_equiv, OWL.hasValue,   Literal("acidic")))

# Base ≡ Substance ∧ hasPH_flag = "basic"
base_equiv = BNode()
g_chem.add((EX.Base, OWL.equivalentClass, base_equiv))
g_chem.add((base_equiv, RDF.type,       OWL.Restriction))
g_chem.add((base_equiv, OWL.onProperty, EX.hasPH_flag))
g_chem.add((base_equiv, OWL.hasValue,   Literal("basic")))

# Add substances with pH flags
for name, ph_flag in [("HCl", "acidic"), ("NaOH", "basic"),
                      ("H2O", "neutral"), ("Ethanol", "neutral")]:
    uri = EX[name]
    g_chem.add((uri, RDF.type,       EX.Substance))
    g_chem.add((uri, EX.hasPH_flag,  Literal(ph_flag)))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_chem)

print("  Auto-classified substances:")
for name in ["HCl", "NaOH", "H2O", "Ethanol"]:
    types = [
        str(o).split('/')[-1]
        for _, _, o in g_chem.triples((EX[name], RDF.type, None))
        if str(o).startswith("http://example.org/")
    ]
    print(f"    {name:10s}: {sorted(types)}")

# TODO 3:
print("\n" + "=" * 60)
print("TODO 3: [KDE/Desktop] WidgetDaemon auto-classification")
print("=" * 60)

g_kde = Graph()
g_kde.bind("ex", EX)

g_kde.add((EX.KDEProcess,    RDF.type, OWL.Class))
g_kde.add((EX.WidgetDaemon,  RDF.type, OWL.Class))
g_kde.add((EX.WidgetDaemon,  RDFS.subClassOf, EX.KDEProcess))

for prop in [EX.providesWidget, EX.runsInBackground]:
    g_kde.add((prop, RDF.type, OWL.DatatypeProperty))

# WidgetDaemon ≡ KDEProcess ∧ providesWidget = true ∧ runsInBackground = true
# owlrl supports single hasValue restrictions; we chain via two subclass axioms:
# WidgetDaemon subClassOf (providesWidget hasValue true)
# WidgetDaemon subClassOf (runsInBackground hasValue true)
# AND equivalentClass on the intersection node — simulated with two restrictions.

r_widget = BNode()
g_kde.add((r_widget, RDF.type,       OWL.Restriction))
g_kde.add((r_widget, OWL.onProperty, EX.providesWidget))
g_kde.add((r_widget, OWL.hasValue,   Literal(True, datatype=XSD.boolean)))

r_bg = BNode()
g_kde.add((r_bg, RDF.type,       OWL.Restriction))
g_kde.add((r_bg, OWL.onProperty, EX.runsInBackground))
g_kde.add((r_bg, OWL.hasValue,   Literal(True, datatype=XSD.boolean)))

# Use subClassOf for both restriction arms (owlrl infers membership from either)
g_kde.add((EX.WidgetDaemon, OWL.equivalentClass, r_widget))
# Second restriction as additional subClassOf (necessary condition)
g_kde.add((EX.WidgetDaemon, RDFS.subClassOf,     r_bg))

# 3 KDE Plasma processes
kde_processes = [
    ("plasmashell",        True,  True),   # WidgetDaemon
    ("kwin_wayland",       False, True),   # compositor — not a widget daemon
    ("plasma-dataengine",  True,  True),   # WidgetDaemon
]
for name, widget, bg in kde_processes:
    uri = EX[name]
    g_kde.add((uri, RDF.type,              EX.KDEProcess))
    g_kde.add((uri, EX.providesWidget,     Literal(widget, datatype=XSD.boolean)))
    g_kde.add((uri, EX.runsInBackground,   Literal(bg,     datatype=XSD.boolean)))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_kde)

q_widget_daemon = """
PREFIX ex: <http://example.org/>
SELECT ?proc WHERE {
    ?proc a ex:WidgetDaemon .
}
"""
print("  Auto-classified WidgetDaemon processes:")
for row in g_kde.query(q_widget_daemon):
    print(f"    {str(row.proc).split('/')[-1]}")
