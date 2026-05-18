"""
c20 — OWL Profiles and Description Logic Expressivity
======================================================
INTUITION FIRST:
  OWL 2 is not one language — it is a family of languages with different
  power/performance trade-offs. Think of it like choosing a database:
    SQLite     → enough for a local app,  fast, no network needed
    PostgreSQL → full SQL, moderate scale, transactions, joins
    Cassandra  → sacrifices joins for massive write throughput

  OWL profiles make the same kind of trade-off for ontological reasoning:
    OWL 2 EL  → polynomial time, scales to millions of classes (biomedical)
    OWL 2 QL  → queries rewrite to SQL/SPARQL, ideal for large databases
    OWL 2 RL  → rule-based reasoning, scales to large ABoxes (instance data)
    OWL 2 DL  → full expressivity, decidable but expensive (ExpTime-complete)

  The alphabet soup — SROIQ — is the name of the DL behind full OWL 2 DL:
    S  — ALC + Transitivity (ALC = Attribute Language with Complement)
    R  — Role chains (property chains)
    O  — Nominals (owl:oneOf / owl:hasValue with named individuals)
    I  — Inverse properties
    Q  — Qualified cardinality restrictions (exactly N, at most N, at least N)

  Adding each letter increases expressivity and reasoning cost.
  EL = {existential restrictions + conjunction + TBox GCIs}.
  It omits complement (¬), universal restrictions (∀), inverse, nominals.
  That deliberate restriction is why EL stays in polynomial time.

REFERENCE:
  OWL 2 Profiles:    https://www.w3.org/TR/owl2-profiles/
  OWL 2 Primer:      https://www.w3.org/TR/owl2-primer/
  EL complexity:     Baader et al., "The Description Logic Handbook" §4
  SROIQ:             Horrocks et al., "The Even More Irresistible SROIQ" (KR 2006)
"""

from rdflib import Graph, Namespace, Literal, BNode
from rdflib.namespace import RDF, RDFS, OWL, XSD
import owlrl

EX = Namespace("http://example.org/")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — OWL 2 EL profile
#   Features: subClassOf, subPropertyOf, existential restrictions (owl:someValuesFrom),
#             conjunction, TBox GCIs.
#   Missing:  owl:complementOf, owl:allValuesFrom, owl:hasValue, nominals, inverse.
#   Domain:   [Medical] — simplified disease classification inspired by ICD-10
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("[Medical] OWL 2 EL — disease classification with existential restrictions")
print("=" * 60)

g_el = Graph()
g_el.bind("ex", EX)

# ── TBox: class hierarchy ─────────────────────────────────────────────────────
# Top-level clinical concepts
for cls in [EX.Disease, EX.Symptom, EX.Pathogen, EX.InfectiousDisease,
            EX.RespiratoryDisease, EX.CardiovascularDisease,
            EX.ViralInfection, EX.BacterialInfection,
            EX.InflammatoryCondition, EX.ChronicCondition]:
    g_el.add((cls, RDF.type, OWL.Class))

g_el.add((EX.InfectiousDisease,     RDFS.subClassOf, EX.Disease))
g_el.add((EX.RespiratoryDisease,    RDFS.subClassOf, EX.Disease))
g_el.add((EX.CardiovascularDisease, RDFS.subClassOf, EX.Disease))
g_el.add((EX.ViralInfection,        RDFS.subClassOf, EX.InfectiousDisease))
g_el.add((EX.BacterialInfection,    RDFS.subClassOf, EX.InfectiousDisease))
g_el.add((EX.InflammatoryCondition, RDFS.subClassOf, EX.Disease))
g_el.add((EX.ChronicCondition,      RDFS.subClassOf, EX.Disease))

# ── Existential restrictions — the core EL constructor ────────────────────────
# An existential restriction: "every X has-causedBy some Pathogen"
# In Manchester syntax: hasCausedBy some Pathogen
# In RDF:   _:r  owl:onProperty hasCausedBy ;  owl:someValuesFrom Pathogen .
#           ViralInfection  rdfs:subClassOf  _:r .

g_el.add((EX.hasCausedBy, RDF.type, OWL.ObjectProperty))
g_el.add((EX.hasSymptom,  RDF.type, OWL.ObjectProperty))
g_el.add((EX.affectsOrgan, RDF.type, OWL.ObjectProperty))

def existential(g, prop, filler):
    """Return a blank-node restriction: owl:someValuesFrom filler on prop."""
    r = BNode()
    g.add((r, RDF.type,              OWL.Restriction))
    g.add((r, OWL.onProperty,        prop))
    g.add((r, OWL.someValuesFrom,    filler))
    return r

# ViralInfection subClassOf (hasCausedBy some Virus)
g_el.add((EX.Virus, RDF.type, OWL.Class))
g_el.add((EX.Virus, RDFS.subClassOf, EX.Pathogen))
r_viral = existential(g_el, EX.hasCausedBy, EX.Virus)
g_el.add((EX.ViralInfection, RDFS.subClassOf, r_viral))

# RespiratoryDisease subClassOf (affectsOrgan some Lung)
g_el.add((EX.Lung, RDF.type, OWL.Class))
r_resp = existential(g_el, EX.affectsOrgan, EX.Lung)
g_el.add((EX.RespiratoryDisease, RDFS.subClassOf, r_resp))

# ── ABox: instances ───────────────────────────────────────────────────────────
g_el.add((EX.Influenza, RDF.type, EX.ViralInfection))
g_el.add((EX.Influenza, RDF.type, EX.RespiratoryDisease))
g_el.add((EX.COVID19,   RDF.type, EX.ViralInfection))
g_el.add((EX.COVID19,   RDF.type, EX.RespiratoryDisease))
g_el.add((EX.Pneumonia, RDF.type, EX.BacterialInfection))
g_el.add((EX.Pneumonia, RDF.type, EX.RespiratoryDisease))

print(f"  EL ontology triples (before inference): {len(g_el)}")
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_el)
print(f"  EL ontology triples (after  inference): {len(g_el)}")

# What did the reasoner derive?
print("\n  Inferred class memberships for Influenza:")
q_inferred = """
PREFIX ex:   <http://example.org/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
SELECT ?type WHERE { ex:Influenza rdf:type ?type . FILTER(STRSTARTS(STR(?type), STR(ex:))) }
ORDER BY ?type
"""
for row in g_el.query(q_inferred):
    print(f"    Influenza rdf:type {str(row.type).split('/')[-1]}")

print("\n  EL profile is valid for all axioms above:")
print("  ✓ subClassOf hierarchy")
print("  ✓ owl:someValuesFrom (existential restrictions)")
print("  ✓ subPropertyOf")
print("  ✗ owl:allValuesFrom    → breaks EL (see TODO 1)")
print("  ✗ owl:complementOf     → breaks EL")
print("  ✗ owl:hasValue         → breaks EL (see SECTION 3 below)")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — OWL 2 QL profile
#   Features: subClassOf (with superclass only existential), inverse, subPropertyOf.
#   Key property: queries over QL ontologies rewrite to relational queries.
#                 The TBox becomes a set of "views" over relational tables.
#   Domain: [HR/Workplace] — company org chart (database-style ontology)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[HR/Workplace] OWL 2 QL — org chart as a 'database view' ontology")
print("=" * 60)

g_ql = Graph()
g_ql.bind("ex", EX)

# QL allows: subClassOf, subPropertyOf, inverse, (limited) existentials on right side only.
# This mirrors the ER-model of a relational database.

for cls in [EX.Person, EX.Manager, EX.Engineer, EX.Team, EX.Project]:
    g_ql.add((cls, RDF.type, OWL.Class))

g_ql.add((EX.Manager,  RDFS.subClassOf, EX.Person))
g_ql.add((EX.Engineer, RDFS.subClassOf, EX.Person))

for prop in [EX.manages, EX.memberOf, EX.worksOn]:
    g_ql.add((prop, RDF.type, OWL.ObjectProperty))

g_ql.add((EX.manages,  RDFS.domain, EX.Manager))
g_ql.add((EX.manages,  RDFS.range,  EX.Team))
g_ql.add((EX.memberOf, RDFS.domain, EX.Person))
g_ql.add((EX.memberOf, RDFS.range,  EX.Team))
g_ql.add((EX.worksOn,  RDFS.domain, EX.Person))
g_ql.add((EX.worksOn,  RDFS.range,  EX.Project))

# Inverse: if p manages T, then T is managedBy p
g_ql.add((EX.managedBy, RDF.type, OWL.ObjectProperty))
g_ql.add((EX.managedBy, OWL.inverseOf, EX.manages))

# ABox
g_ql.add((EX.Diana,    RDF.type, EX.Manager))
g_ql.add((EX.Eric,     RDF.type, EX.Engineer))
g_ql.add((EX.Farida,   RDF.type, EX.Engineer))
g_ql.add((EX.TeamAlpha, RDF.type, EX.Team))
g_ql.add((EX.ProjectX,  RDF.type, EX.Project))
g_ql.add((EX.Diana,    EX.manages,  EX.TeamAlpha))
g_ql.add((EX.Eric,     EX.memberOf, EX.TeamAlpha))
g_ql.add((EX.Farida,   EX.memberOf, EX.TeamAlpha))
g_ql.add((EX.Eric,     EX.worksOn,  EX.ProjectX))
g_ql.add((EX.Farida,   EX.worksOn,  EX.ProjectX))

print(f"  QL ontology triples: {len(g_ql)}")
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_ql)

print("\n  QL-style query: who works on ProjectX?  (mirrors a SQL JOIN)")
q_project = """
PREFIX ex: <http://example.org/>
SELECT ?person ?team WHERE {
    ?person ex:worksOn ex:ProjectX .
    ?person ex:memberOf ?team .
}
ORDER BY ?person
"""
for row in g_ql.query(q_project):
    print(f"    {str(row.person).split('/')[-1]} in {str(row.team).split('/')[-1]}")

print("""
  QL → SQL mapping analogy:
    subClassOf  ↔  CREATE VIEW Engineers AS SELECT * FROM Persons WHERE role='Engineer'
    domain/range↔  CHECK CONSTRAINT / FOREIGN KEY
    inverseOf   ↔  JOIN in both directions
    QL query    ↔  SELECT ... FROM ... JOIN ... WHERE ...

  QL's guarantee: any SPARQL query over a QL ontology can be rewritten
  into a first-order query (executable as SQL or relational algebra).
  This is the "perfect rewriting" property. No materialisation needed.
""")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — Full OWL DL: adding owl:hasValue — breaks EL profile
#   owl:hasValue = "has at least one value equal to this specific individual"
#   This is a nominal (O in SROIQ). EL has no nominals.
#   Domain: [Legal] — jurisdiction-specific compliance rules
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("[Legal] owl:hasValue — the axiom that breaks the EL profile")
print("=" * 60)

g_dl = Graph()
g_dl.bind("ex", EX)

g_dl.add((EX.Regulation,   RDF.type, OWL.Class))
g_dl.add((EX.GDPRRegulation, RDF.type, OWL.Class))
g_dl.add((EX.GDPRRegulation, RDFS.subClassOf, EX.Regulation))
g_dl.add((EX.governedBy,   RDF.type, OWL.ObjectProperty))

# owl:hasValue restriction:
# "GDPRSubject" ≡ things whose governedBy value IS the specific individual EX.GDPR_Law
# This uses a NOMINAL (a specific named individual as the value) — not allowed in EL.
r_hasval = BNode()
g_dl.add((r_hasval, RDF.type,        OWL.Restriction))
g_dl.add((r_hasval, OWL.onProperty,  EX.governedBy))
g_dl.add((r_hasval, OWL.hasValue,    EX.GDPR_Law))   # ← the nominal that breaks EL

g_dl.add((EX.GDPRSubject, RDF.type,        OWL.Class))
g_dl.add((EX.GDPRSubject, RDFS.subClassOf, r_hasval))

g_dl.add((EX.GDPR_Law,    RDF.type, EX.GDPRRegulation))
g_dl.add((EX.AcmeCorp,    RDF.type, EX.GDPRSubject))
g_dl.add((EX.AcmeCorp,    EX.governedBy, EX.GDPR_Law))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_dl)

print("""
  owl:hasValue example:
    GDPRSubject ⊑ (governedBy hasValue GDPR_Law)

  This says: every GDPRSubject must be governed by the SPECIFIC individual
  GDPR_Law — not just *some* regulation, but *that particular one*.

  Why this breaks EL
  ──────────────────
  EL reasoning is polynomial because it avoids nominals (O in SROIQ).
  Nominals let you talk about specific individuals inside class definitions,
  which requires the reasoner to "enumerate" those individuals during
  classification. That enumeration can cause exponential blowup.

  owl:hasValue is syntactic sugar for:
    owl:oneOf { the_individual }  restricted to a property.
  owl:oneOf is the nominal constructor. The moment you add it, you leave EL.

  Comparison of broken vs safe patterns:
    EL  ✓:  Disease ⊑ (hasCausedBy some Pathogen)   ← any pathogen
    DL  ✗:  Flu ⊑ (hasCausedBy hasValue InfluenzaVirusA)  ← specific individual
""")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — SROIQ expressivity ladder
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("SROIQ — the expressivity ladder")
print("=" * 60)

print("""
  Start with ALC (Attributive Language with Complement):
    A, B         — atomic concepts
    ¬A           — complement  (NOT A)
    A ⊓ B        — conjunction (A AND B)
    A ⊔ B        — disjunction (A OR B)  [derived: ¬(¬A ⊓ ¬B)]
    ∃r.A         — existential restriction (someValuesFrom)
    ∀r.A         — universal restriction  (allValuesFrom)   ← note: EL drops this
    ⊤, ⊥         — top (owl:Thing) and bottom (owl:Nothing)

  OWL 2 DL = SROIQ:
  ┌──────────┬─────────────────────────────────┬──────────────────────────┐
  │ Letter   │ What it adds                    │ Typical axiom            │
  ├──────────┼─────────────────────────────────┼──────────────────────────┤
  │ S        │ ALC + transitive roles          │ owl:TransitiveProperty   │
  │ R        │ role chains (property chains)   │ owl:propertyChainAxiom   │
  │ O        │ nominals (individuals in TBox)  │ owl:oneOf / owl:hasValue │
  │ I        │ inverse roles                   │ owl:inverseOf            │
  │ Q        │ qualified cardinality (≥n r.C)  │ owl:minQualifiedCard...  │
  └──────────┴─────────────────────────────────┴──────────────────────────┘

  Profile restrictions:
  ┌──────────┬───────────────┬────────────────┬──────────────────────────┐
  │ Profile  │ DL fragment   │ Complexity     │ Key restriction          │
  ├──────────┼───────────────┼────────────────┼──────────────────────────┤
  │ OWL 2 EL│ EL++          │ P (polynomial) │ No ∀, ¬, O, Q, I        │
  │ OWL 2 QL│ DL-Lite_R     │ NLogSpace       │ Existential on right only│
  │ OWL 2 RL│ pD*           │ P (data-dep.)  │ No existential on left   │
  │ OWL 2 DL│ SROIQ         │ N2ExpTime       │ Full expressivity        │
  └──────────┴───────────────┴────────────────┴──────────────────────────┘
""")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — EL profile checker utility
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("EL profile checker — scan a graph for EL-breaking constructs")
print("=" * 60)

def check_el_profile(g, label="graph"):
    """
    Scan an rdflib Graph for OWL axiom patterns that break the EL profile.
    Returns a list of (issue, subject_node) pairs.
    EL-breaking constructs: owl:complementOf, owl:allValuesFrom, owl:hasValue,
                            owl:oneOf, owl:inverseOf, owl:maxCardinality,
                            owl:minCardinality, owl:cardinality.
    """
    breaking = {
        OWL.complementOf:   "owl:complementOf (negation — not in EL)",
        OWL.allValuesFrom:  "owl:allValuesFrom (universal restriction — not in EL)",
        OWL.hasValue:       "owl:hasValue (nominal — not in EL)",
        OWL.oneOf:          "owl:oneOf (nominal enumeration — not in EL)",
        OWL.inverseOf:      "owl:inverseOf (inverse role — not in EL)",
        OWL.maxCardinality: "owl:maxCardinality (cardinality — not in EL)",
        OWL.minCardinality: "owl:minCardinality (cardinality — not in EL)",
        OWL.cardinality:    "owl:cardinality (cardinality — not in EL)",
    }
    issues = []
    for pred, desc in breaking.items():
        for s, _, o in g.triples((None, pred, None)):
            issues.append((desc, s))
    return issues

# Check the EL ontology (should be clean)
issues_el = check_el_profile(g_el, "EL disease ontology")
print(f"\n  EL disease ontology — EL-breaking constructs found: {len(issues_el)}")
if not issues_el:
    print("  ✓ Ontology is within OWL 2 EL profile")

# Check the DL ontology (should flag owl:hasValue)
issues_dl = check_el_profile(g_dl, "DL legal ontology")
print(f"\n  DL legal ontology — EL-breaking constructs found: {len(issues_dl)}")
for desc, node in issues_dl:
    print(f"  ✗ {desc}  (on node: {node})")

# Demonstrate: adding allValuesFrom to EL ontology breaks profile
g_el_broken = Graph()
for t in g_el:
    g_el_broken.add(t)

# "Every ViralInfection has ALL its causedBy values being a Virus"
# (allValuesFrom = universal restriction — EL does NOT support this)
r_all = BNode()
g_el_broken.add((r_all, RDF.type,           OWL.Restriction))
g_el_broken.add((r_all, OWL.onProperty,     EX.hasCausedBy))
g_el_broken.add((r_all, OWL.allValuesFrom,  EX.Virus))       # ← breaks EL
g_el_broken.add((EX.ViralInfection, RDFS.subClassOf, r_all))

issues_broken = check_el_profile(g_el_broken, "EL with allValuesFrom added")
print(f"\n  EL ontology + owl:allValuesFrom — EL-breaking constructs: {len(issues_broken)}")
for desc, node in issues_broken:
    print(f"  ✗ {desc}")

print("""
KEY INSIGHT:
  Why do biomedical ontologies (GO, SNOMED CT, HP, MONDO) use EL?
  ──────────────────────────────────────────────────────────────────
  1. Scale: SNOMED CT has ~350,000 concepts. EL classifies this in seconds.
            Full OWL DL on the same ontology would take hours or be undecidable
            in practice (the reasoner may not terminate).

  2. The biology is naturally EL: "A Mitochondrion is an organelle that
     has-part some InnerMembrane" — existential facts about parts and
     processes. There is rarely a need to say "ALL values of a property
     must be X" (universal) in biology; you say "there exists at least one."

  3. Tooling: EL reasoners (ELK, Snorocket) are purpose-built for polynomial
     classification and run as streaming algorithms over huge TBoxes.
     They cannot handle nominals or cardinalities, but biomedical ontologies
     have learned to live without them.

  4. Decidability guarantee: EL++ (the formal profile under EL) has a
     P-time complexity PROOF. Ontology engineers can reason about worst-case
     performance bounds — a critical property for clinical production systems.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1 — Breaking EL with owl:allValuesFrom
    Add an owl:allValuesFrom restriction to the EL disease ontology in
    SECTION 1. Specifically, assert:
        BacterialInfection ⊑ ∀hasCausedBy.Bacterium
    (every causal agent of a bacterial infection must be a bacterium —
    a universal restriction on hasCausedBy).
    Run check_el_profile() on the modified graph and confirm it flags the
    violation. Explain in a comment why this axiom "leaves" EL: what
    additional computational burden does universal restriction introduce
    compared to existential restriction?

TODO 2 — Write an improved EL profile checker
    Extend check_el_profile() to also detect:
      - owl:propertyChainAxiom (role chains break EL++ only in certain positions)
      - owl:disjointWith (EL does not support general disjointness axioms)
      - owl:hasKey (not in EL)
    Return a structured report: a dict mapping construct name → list of
    subject nodes. Add a severity field ('warning' vs 'error') —
    disjointWith is an error; propertyChainAxiom may be a warning
    (EL++ allows some chain patterns).

TODO 3 — Conceptual: why EL for biomedical ontologies?
    Write a paragraph-length explanation (as a Python docstring or comment)
    covering:
    (a) What computational property of EL makes it tractable for ontologies
        with hundreds of thousands of classes?
    (b) Why is the "existential-only" restriction biologically appropriate?
        Give two concrete examples from genomics or clinical medicine where
        universal restrictions would be ontologically wrong.
    (c) Name one real EL-profile reasoner and describe one production
        biomedical system that relies on it.
"""
