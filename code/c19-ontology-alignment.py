"""
c19 — Ontology Alignment: Mapping Between Independently-Built Ontologies
=========================================================================
INTUITION FIRST:
  Two teams independently model "employees" for their HR systems.
  OrgA calls them Employee; OrgB calls them StaffMember.
  OrgA has a Department; OrgB has a Division.
  The data is about the same world — but the vocabulary is incompatible.

  Ontology alignment is the art of building a *bridge* between two
  independently-built ontologies so that queries and reasoning can work
  across both vocabularies at once.

  Three levels of alignment:
    Class level:    owl:equivalentClass   — OrgA:Employee ≡ OrgB:StaffMember
    Property level: owl:equivalentProperty — OrgA:manages ≡ OrgB:headsTeam
    Instance level: owl:sameAs            — :Alice_OrgA ≡ :AliceSmith_OrgB

  SKOS vs OWL:
    skos:exactMatch   — "these concepts are close enough for browsing"
                        No logical entailment. Safe for loose federation.
    owl:equivalentClass — "these classes share exactly the same extension."
                        The reasoner will merge them. Entailment kicks in.
    Rule of thumb: use SKOS when you want human-readable links but fear
    the performance or correctness cost of OWL merging.

REFERENCE:
  OWL 2 Primer — equivalent classes: https://www.w3.org/TR/owl2-primer/#Equivalent_Classes
  owl:sameAs:          https://www.w3.org/TR/owl-ref/#sameAs-def
  SKOS exactMatch:     https://www.w3.org/TR/skos-reference/#mapping
  OWL sameAs harmful:  https://doi.org/10.1145/1989323.1989406
"""

from rdflib import Graph, Namespace, Literal, URIRef, BNode
from rdflib.namespace import RDF, RDFS, OWL, XSD, SKOS
import owlrl

ORGA  = Namespace("http://orga.example.org/")
ORGB  = Namespace("http://orgb.example.org/")
ALIGN = Namespace("http://alignment.example.org/")

# ═══════════════════════════════════════════════════════════════════════════════
# PART 1 — Build OrgA ontology + data
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("OrgA ontology (Employee / Department / manages / employedIn)")
print("=" * 60)

g_orga = Graph()
g_orga.bind("orga", ORGA)

# TBox (schema)
g_orga.add((ORGA.Employee,   RDF.type,          OWL.Class))
g_orga.add((ORGA.Department, RDF.type,          OWL.Class))
g_orga.add((ORGA.manages,    RDF.type,          OWL.ObjectProperty))
g_orga.add((ORGA.manages,    RDFS.domain,       ORGA.Employee))
g_orga.add((ORGA.manages,    RDFS.range,        ORGA.Department))
g_orga.add((ORGA.employedIn, RDF.type,          OWL.ObjectProperty))
g_orga.add((ORGA.employedIn, RDFS.domain,       ORGA.Employee))
g_orga.add((ORGA.employedIn, RDFS.range,        ORGA.Department))

# ABox (data)
g_orga.add((ORGA.Alice,       RDF.type,          ORGA.Employee))
g_orga.add((ORGA.Alice,       ORGA.manages,      ORGA.Engineering))
g_orga.add((ORGA.Alice,       ORGA.employedIn,   ORGA.Engineering))
g_orga.add((ORGA.Engineering, RDF.type,          ORGA.Department))
g_orga.add((ORGA.Bob,         RDF.type,          ORGA.Employee))
g_orga.add((ORGA.Bob,         ORGA.employedIn,   ORGA.Marketing))
g_orga.add((ORGA.Marketing,   RDF.type,          ORGA.Department))

print(f"  OrgA triples: {len(g_orga)}")

# ═══════════════════════════════════════════════════════════════════════════════
# PART 2 — Build OrgB ontology + data (independent vocabulary)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("OrgB ontology (StaffMember / Division / headsTeam / assignedTo)")
print("=" * 60)

g_orgb = Graph()
g_orgb.bind("orgb", ORGB)

# TBox
g_orgb.add((ORGB.StaffMember, RDF.type,          OWL.Class))
g_orgb.add((ORGB.Division,    RDF.type,          OWL.Class))
g_orgb.add((ORGB.headsTeam,   RDF.type,          OWL.ObjectProperty))
g_orgb.add((ORGB.headsTeam,   RDFS.domain,       ORGB.StaffMember))
g_orgb.add((ORGB.headsTeam,   RDFS.range,        ORGB.Division))
g_orgb.add((ORGB.assignedTo,  RDF.type,          OWL.ObjectProperty))
g_orgb.add((ORGB.assignedTo,  RDFS.domain,       ORGB.StaffMember))
g_orgb.add((ORGB.assignedTo,  RDFS.range,        ORGB.Division))

# ABox — "AliceSmith" is the same real person as OrgA's "Alice"
g_orgb.add((ORGB.AliceSmith,  RDF.type,          ORGB.StaffMember))
g_orgb.add((ORGB.AliceSmith,  ORGB.headsTeam,    ORGB.EngineeringDiv))
g_orgb.add((ORGB.AliceSmith,  ORGB.assignedTo,   ORGB.EngineeringDiv))
g_orgb.add((ORGB.EngineeringDiv, RDF.type,       ORGB.Division))
g_orgb.add((ORGB.Carol,       RDF.type,          ORGB.StaffMember))
g_orgb.add((ORGB.Carol,       ORGB.assignedTo,   ORGB.SalesDiv))
g_orgb.add((ORGB.SalesDiv,    RDF.type,          ORGB.Division))

print(f"  OrgB triples: {len(g_orgb)}")

# ═══════════════════════════════════════════════════════════════════════════════
# PART 3 — Build the alignment (bridge) graph
#   Level 1: owl:equivalentClass  (class-level mapping)
#   Level 2: owl:equivalentProperty (property-level mapping)
#   Level 3: owl:sameAs  (individual-level mapping)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("Bridge graph — three levels of alignment")
print("=" * 60)

g_bridge = Graph()
g_bridge.bind("orga",  ORGA)
g_bridge.bind("orgb",  ORGB)
g_bridge.bind("align", ALIGN)
g_bridge.bind("owl",   OWL)
g_bridge.bind("skos",  SKOS)

# ── Level 1: Class equivalences ───────────────────────────────────────────────
g_bridge.add((ORGA.Employee,   OWL.equivalentClass,    ORGB.StaffMember))
g_bridge.add((ORGA.Department, OWL.equivalentClass,    ORGB.Division))
print("  [class]    OrgA:Employee ≡ OrgB:StaffMember")
print("  [class]    OrgA:Department ≡ OrgB:Division")

# ── Level 2: Property equivalences ───────────────────────────────────────────
g_bridge.add((ORGA.manages,    OWL.equivalentProperty, ORGB.headsTeam))
g_bridge.add((ORGA.employedIn, OWL.equivalentProperty, ORGB.assignedTo))
print("  [property] OrgA:manages ≡ OrgB:headsTeam")
print("  [property] OrgA:employedIn ≡ OrgB:assignedTo")

# ── Level 3: Individual identity (owl:sameAs) ─────────────────────────────────
g_bridge.add((ORGA.Alice, OWL.sameAs, ORGB.AliceSmith))
print("  [instance] OrgA:Alice owl:sameAs OrgB:AliceSmith")

# ── SKOS loose mapping (for comparison) ──────────────────────────────────────
# skos:exactMatch says "these are very similar" — no OWL entailment follows
g_bridge.add((ORGA.Employee, SKOS.exactMatch, ORGB.StaffMember))
print("  [skos]     OrgA:Employee skos:exactMatch OrgB:StaffMember (no entailment)")

print(f"\n  Bridge triples: {len(g_bridge)}")

# ═══════════════════════════════════════════════════════════════════════════════
# PART 4 — Merge all three graphs and run OWL RL reasoner
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("Merged graph + OWL RL inference")
print("=" * 60)

g_merged = Graph()
g_merged.bind("orga",  ORGA)
g_merged.bind("orgb",  ORGB)
g_merged.bind("align", ALIGN)

for triple in g_orga:
    g_merged.add(triple)
for triple in g_orgb:
    g_merged.add(triple)
for triple in g_bridge:
    g_merged.add(triple)

print(f"  Before inference: {len(g_merged)} triples")
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_merged)
print(f"  After  inference: {len(g_merged)} triples")

# ═══════════════════════════════════════════════════════════════════════════════
# PART 5 — Cross-vocabulary SPARQL queries after alignment
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("Cross-vocabulary SPARQL — queries that work across both ontologies")
print("=" * 60)

# Query A: Find all Employees — should return OrgB StaffMembers too (via equivalentClass)
print("\n[Query A] All instances of OrgA:Employee (includes OrgB staff via equivalentClass):")
q_employees = """
PREFIX orga: <http://orga.example.org/>
SELECT DISTINCT ?person WHERE {
    ?person a orga:Employee .
}
ORDER BY ?person
"""
for row in g_merged.query(q_employees):
    label = str(row.person).split('/')[-1]
    source = "OrgA" if str(row.person).startswith("http://orga") else "OrgB"
    print(f"  {label}  [{source}]")

# Query B: Find everyone who 'manages' or 'headsTeam' (via equivalentProperty)
print("\n[Query B] All (person, unit) pairs via OrgA:manages (includes OrgB:headsTeam):")
q_manages = """
PREFIX orga: <http://orga.example.org/>
SELECT DISTINCT ?person ?unit WHERE {
    ?person orga:manages ?unit .
}
ORDER BY ?person
"""
for row in g_merged.query(q_manages):
    person = str(row.person).split('/')[-1]
    unit   = str(row.unit).split('/')[-1]
    print(f"  {person} manages {unit}")

# Query C: Confirm owl:sameAs — AliceSmith should be found via Alice's OrgA URI
print("\n[Query C] What does OrgA:Alice manage? (resolves via owl:sameAs to AliceSmith's data):")
q_same_as = """
PREFIX orga: <http://orga.example.org/>
PREFIX orgb: <http://orgb.example.org/>
SELECT DISTINCT ?unit WHERE {
    orga:Alice orga:manages ?unit .
}
"""
for row in g_merged.query(q_same_as):
    print(f"  OrgA:Alice manages: {str(row.unit).split('/')[-1]}")

# ═══════════════════════════════════════════════════════════════════════════════
# PART 6 — SKOS vs OWL: the alignment trade-off
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("SKOS vs OWL alignment trade-off")
print("=" * 60)

print("""
  skos:exactMatch
  ───────────────
  Meaning : "These concepts are sufficiently similar for most purposes."
  Effect  : Purely informational. Browsers / search tools use it for
            navigation. No logical entailment — the reasoner ignores it.
  Use when: Federating controlled vocabularies (e.g., two library
            thesauri) where you want browsability, not full merging.
            Safe for large-scale LOD (Linked Open Data) graphs where
            owl:sameAs explosion would be impractical.

  owl:equivalentClass / owl:equivalentProperty
  ─────────────────────────────────────────────
  Meaning : "These classes/properties have IDENTICAL extensions."
  Effect  : The reasoner infers that every instance of one is also an
            instance of the other. Property facts are shared across both.
  Use when: You need full interoperability — queries against either
            vocabulary must return the same answers.
  Risk    : If the two ontologies are inconsistent (e.g., disjointness
            axioms that contradict each other), equivalentClass can
            trigger an unsatisfiable class.

  owl:sameAs
  ──────────
  Meaning : "These two URIs name the SAME individual."
  Effect  : Every property of one URI is inherited by the other.
            A reasoner will unify all their triples.
  Use when: You know two databases recorded the same entity with
            different identifiers (record linkage / entity resolution).
  Risk    : See TODO 3 — the "owl:sameAs considered harmful" problem.
            In large KGs (DBpedia, Wikidata), millions of sameAs links
            cause the reasoner to build enormous equivalence classes,
            making query answering prohibitively expensive.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1 — Instance alignment
    Add a owl:sameAs link between OrgA:Engineering (a Department) and
    OrgB:EngineeringDiv (a Division). Then write a SPARQL query over
    g_merged that, starting from OrgA:Engineering, finds all StaffMembers
    assigned to the corresponding OrgB division. Verify you get results
    without referencing OrgB URIs in the query directly.

TODO 2 — Cross-vocabulary completeness query
    Write a single SPARQL SELECT over g_merged that returns every person
    (regardless of which ontology typed them) together with the unit they
    belong to — using only OrgA vocabulary in the SELECT/WHERE clause.
    Hint: use UNION or rely on owl:equivalentProperty inference already
    materialised by owlrl.

TODO 3 — Conceptual: owl:sameAs at scale
    Explain in your own words why unrestricted use of owl:sameAs in a
    large knowledge graph (millions of nodes) is problematic. Your answer
    should cover: (a) the "merged super-node" effect on reasoning, (b)
    why contradictions propagate across sameAs chains, and (c) one
    practical mitigation strategy used in production KGs (e.g., Wikidata's
    approach of using its own P31/P279 hierarchy rather than owl:sameAs for
    cross-KG links, or the "trusty URI" / "sameAs lite" proposals).
"""
