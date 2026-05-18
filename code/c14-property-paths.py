"""
c14 — Property Paths: Following Chains and Transitive Links
============================================================
INTUITION FIRST:
  Standard SPARQL matches ONE hop: A --p--> B.
  Property paths match SEQUENCES of hops.

  Think of it like a filesystem path:
    /usr/local/bin   is a sequence of directory steps.
    wdt:P279*        is a sequence of subclassOf steps (zero or more).

  Four operators that change how you traverse:
    p1/p2     sequence: follow p1 then p2
    p*        zero or more hops (Kleene star — full transitive closure)
    p+        one or more hops
    p?        zero or one hop (optional step)
    ^p        inverse: walk backwards along p
    p1|p2     alternation: either p1 or p2

  These let you answer questions that would require recursive SQL
  or application-level loops — in a single query.

REFERENCE:
  SPARQL property paths: https://www.w3.org/TR/sparql11-query/#propertypaths
  Property path examples: https://www.w3.org/TR/sparql11-query/#pp-examples
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL
from rdflib.plugins.sparql import prepareQuery

EX = Namespace("http://example.org/")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [OS/Linux] Package dependency chain
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("[OS/Linux] Package dependency chain — transitive closure")
print("=" * 60)

g1 = Graph()
g1.bind("ex", EX)
# apt package dependencies (simplified)
deps = [
    ("python3",        "python3-minimal"),
    ("python3-minimal","libpython3-12"),
    ("libpython3-12",  "libexpat1"),
    ("libexpat1",      "libc6"),
    ("libc6",          "libgcc-s1"),
    ("numpy",          "python3"),
    ("scipy",          "numpy"),
    ("matplotlib",     "scipy"),
    ("matplotlib",     "numpy"),
]
for a, b in deps:
    g1.add((EX[a], EX.dependsOn, EX[b]))
    g1.add((EX[a], RDF.type, EX.Package))
    g1.add((EX[b], RDF.type, EX.Package))

# Direct deps of matplotlib
print("\nDirect dependencies of matplotlib:")
q_direct = """
PREFIX ex: <http://example.org/>
SELECT ?dep WHERE { ex:matplotlib ex:dependsOn ?dep . }
"""
for row in g1.query(q_direct):
    print(f"  → {str(row.dep).split('/')[-1]}")

# ALL transitive deps (one or more hops) using +
print("\nAll transitive dependencies of matplotlib (property path: dependsOn+):")
q_transitive = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?dep WHERE { ex:matplotlib ex:dependsOn+ ?dep . }
ORDER BY ?dep
"""
for row in g1.query(q_transitive):
    print(f"  → {str(row.dep).split('/')[-1]}")

# REVERSE: what depends ON libc6 (transitively)?
print("\nEverything that transitively depends on libc6 (^dependsOn+):")
q_reverse = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?pkg WHERE { ?pkg ex:dependsOn+ ex:libc6 . }
ORDER BY ?pkg
"""
for row in g1.query(q_reverse):
    print(f"  → {str(row.pkg).split('/')[-1]}")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [HR/Workplace] Org chart — full reporting chain
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[HR/Workplace] Org chart — who ultimately reports to the CEO?")
print("=" * 60)

g2 = Graph()
g2.bind("ex", EX)
reporting = [
    ("Alice",   "CEO"),
    ("Bob",     "Alice"),
    ("Carol",   "Alice"),
    ("David",   "Bob"),
    ("Eve",     "Bob"),
    ("Frank",   "Carol"),
    ("Grace",   "David"),   # 3 levels below CEO
]
for employee, manager in reporting:
    g2.add((EX[employee], EX.reportsTo, EX[manager]))

# Direct reports to Alice
print("\nDirect reports to Alice:")
q_direct_reports = """
PREFIX ex: <http://example.org/>
SELECT ?person WHERE { ?person ex:reportsTo ex:Alice . }
"""
for row in g2.query(q_direct_reports):
    print(f"  {str(row.person).split('/')[-1]}")

# Everyone in Alice's org (all levels, using reportsTo+)
print("\nEveryone who transitively reports to Alice:")
q_all_reports = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?person WHERE { ?person ex:reportsTo+ ex:Alice . }
ORDER BY ?person
"""
for row in g2.query(q_all_reports):
    print(f"  {str(row.person).split('/')[-1]}")

# Grace's full chain to CEO using sequence path
print("\nGrace's full reporting chain (reportsTo+, walked one-by-one):")
current = EX.Grace
visited = []
q_one_hop = """
PREFIX ex: <http://example.org/>
SELECT ?manager WHERE { <%s> ex:reportsTo ?manager . }
"""
while True:
    results = list(g2.query(q_one_hop % str(current)))
    if not results:
        break
    manager = results[0][0]
    visited.append(str(manager).split('/')[-1])
    current = manager
print("  Grace → " + " → ".join(visited))

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [Legal] Statute hierarchy — find all parent laws
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[Legal] Statute hierarchy — ancestors of a specific article")
print("=" * 60)

g3 = Graph()
g3.bind("ex", EX)
# EU legal hierarchy: Treaty → Regulation → Article → Paragraph
legal_chain = [
    ("GDPR_Art17_Para1", RDFS.subClassOf, "GDPR_Art17"),
    ("GDPR_Art17",       RDFS.subClassOf, "GDPR"),
    ("GDPR",             RDFS.subClassOf, "EURegulation"),
    ("EURegulation",     RDFS.subClassOf, "EULegislation"),
    ("EULegislation",    RDFS.subClassOf, "LegalInstrument"),
]
for child, pred, parent in legal_chain:
    g3.add((EX[child], pred, EX[parent]))

print("\nAll legal ancestors of GDPR_Art17_Para1 (subClassOf*):")
q_ancestors = """
PREFIX ex:   <http://example.org/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?ancestor WHERE { ex:GDPR_Art17_Para1 rdfs:subClassOf+ ?ancestor . }
"""
for row in g3.query(q_ancestors):
    print(f"  → {str(row.ancestor).split('/')[-1]}")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [HW/Chip] SoC containment — find all sub-components
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[HW/Chip] SoC containment hierarchy")
print("=" * 60)

g4 = Graph()
g4.bind("ex", EX)
containment = [
    ("M4_SoC",        "CPUCluster"),
    ("M4_SoC",        "GPUCluster"),
    ("M4_SoC",        "NeuralEngine"),
    ("CPUCluster",    "PCore0"),
    ("CPUCluster",    "PCore1"),
    ("CPUCluster",    "ECore0"),
    ("PCore0",        "L1_ICache_P0"),
    ("PCore0",        "L1_DCache_P0"),
    ("PCore0",        "L2_Cache_P0"),
    ("L1_ICache_P0",  "Tag_Array"),
    ("L1_ICache_P0",  "Data_Array"),
]
for parent, child in containment:
    g4.add((EX[parent], EX.contains, EX[child]))

print("\nAll components inside M4_SoC (transitively):")
q_soc = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?component WHERE { ex:M4_SoC ex:contains+ ?component . }
ORDER BY ?component
"""
for row in g4.query(q_soc):
    print(f"  {str(row.component).split('/')[-1]}")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [Math] Number set hierarchy — sequence path
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[Math] Sequence path: find what something IS through its chain")
print("=" * 60)

g5 = Graph()
g5.bind("ex", EX)
for child, parent in [
    ("NaturalNumber", "Integer"),
    ("Integer",       "Rational"),
    ("Rational",      "Real"),
    ("Real",          "Complex"),
    ("Complex",       "MathObject"),
]:
    g5.add((EX[child], RDFS.subClassOf, EX[parent]))

g5.add((EX.Num_42, RDF.type, EX.NaturalNumber))

# Using subClassOf* to find all types of 42 (class + ancestors)
print("\nAll number-set memberships of 42 (rdf:type/rdfs:subClassOf*):")
q_num = """
PREFIX ex:   <http://example.org/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?type WHERE {
    ex:Num_42 rdf:type/rdfs:subClassOf* ?type .
}
"""
for row in g5.query(q_num):
    print(f"  42 ∈ {str(row.type).split('/')[-1]}")

print("""
KEY INSIGHT — Property paths vs recursive SQL:

  SQL (recursive CTE):
    WITH RECURSIVE reports_to(emp, mgr) AS (
      SELECT employee_id, manager_id FROM employees WHERE employee_id = X
      UNION ALL
      SELECT e.employee_id, e.manager_id
      FROM employees e JOIN reports_to r ON e.employee_id = r.mgr
    )

  SPARQL property path:
    ?emp ex:reportsTo+ ex:Alice .

  Same query. SPARQL version is 3 tokens. SQL version is 8 lines.
  Property paths are first-class in SPARQL; recursion is bolted-on in SQL.
  This is why graph data models win for highly-connected, hierarchical domains.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: [Chemistry] Build a reaction chain: A → produces → B → produces → C.
        Use property paths to find all products reachable from A in 1, 2, or 3 steps.
        Hint: ex:produces / ex:produces   (2-step sequence path)
              ex:produces{1,3}             (1 to 3 hops)

TODO 2: [OS/Linux] Extend the package dependency graph with a 'recommends'
        property (weaker than 'depends'). Write a path query using alternation
        (dependsOn | recommends)+ to find everything reachable from pip
        via either kind of relationship.

TODO 3: [HR/Workplace] Add a 'mentors' property (Alice mentors David, Bob mentors Grace).
        Write a query using the alternation path (reportsTo | ^mentors)+
        to find everyone connected to the CEO via either hierarchy or mentorship.
        What does this tell you about informal vs formal org structure?
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1: [Chemistry] Reaction chain with sequence and range paths
print("\n" + "=" * 60)
print("[Chemistry] Reaction chain — sequence and range property paths")
print("=" * 60)

g6 = Graph()
g6.bind("ex", EX)

# Simplified Krebs-cycle-style chain: Glucose → Pyruvate → AcetylCoA → Citrate → Oxaloacetate
reaction_steps = [
    ("Glucose",     "Pyruvate"),
    ("Pyruvate",    "AcetylCoA"),
    ("AcetylCoA",   "Citrate"),
    ("Citrate",     "Oxaloacetate"),
]
for reactant, product in reaction_steps:
    g6.add((EX[reactant], EX.produces, EX[product]))

# 1-hop products from Glucose (direct)
print("\nDirect product of Glucose (1 hop):")
q_1hop = """
PREFIX ex: <http://example.org/>
SELECT ?product WHERE { ex:Glucose ex:produces ?product . }
"""
for row in g6.query(q_1hop):
    print(f"  → {str(row.product).split('/')[-1]}")

# 2-hop sequence path
print("\nProducts reachable from Glucose in exactly 2 steps (produces/produces):")
q_2step = """
PREFIX ex: <http://example.org/>
SELECT ?product WHERE { ex:Glucose ex:produces/ex:produces ?product . }
"""
for row in g6.query(q_2step):
    print(f"  → {str(row.product).split('/')[-1]}")

# 1-to-3 hops using {1,3} — rdflib SPARQL supports this via path syntax
print("\nProducts reachable from Glucose in 1–3 steps (produces{1,3}):")
q_range = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?product WHERE {
    ex:Glucose (ex:produces|ex:produces/ex:produces|ex:produces/ex:produces/ex:produces) ?product .
}
"""
# Note: rdflib does not support the {n,m} repetition syntax in property paths.
# The equivalent is written with explicit alternation (p | p/p | p/p/p).
for row in g6.query(q_range):
    print(f"  → {str(row.product).split('/')[-1]}")

# TODO 2: [OS/Linux] Package graph with 'recommends' + alternation path
print("\n" + "=" * 60)
print("[OS/Linux] dependsOn | recommends alternation path from pip")
print("=" * 60)

g7 = Graph()
g7.bind("ex", EX)

# Re-use core deps from g1 and add pip-related nodes
pip_deps = [
    ("pip",            "dependsOn",  "setuptools"),
    ("pip",            "dependsOn",  "wheel"),
    ("pip",            "recommends", "virtualenv"),
    ("setuptools",     "dependsOn",  "python3-minimal"),
    ("python3-minimal","dependsOn",  "libpython3-12"),
    ("virtualenv",     "recommends", "venv"),
    ("venv",           "dependsOn",  "python3"),
]
for a, rel, b in pip_deps:
    g7.add((EX[a], EX[rel], EX[b]))
    g7.add((EX[a], RDF.type, EX.Package))
    g7.add((EX[b], RDF.type, EX.Package))

print("\nEverything reachable from pip via dependsOn OR recommends (transitively):")
q_alt = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?pkg WHERE {
    ex:pip (ex:dependsOn|ex:recommends)+ ?pkg .
}
ORDER BY ?pkg
"""
for row in g7.query(q_alt):
    print(f"  → {str(row.pkg).split('/')[-1]}")

# TODO 3: [HR/Workplace] reportsTo | ^mentors alternation — formal + informal structure
print("\n" + "=" * 60)
print("[HR/Workplace] reportsTo | ^mentors — connected to CEO via either chain")
print("=" * 60)

# Reuse g2 from above and add mentorship edges
g2_extended = Graph()
g2_extended.bind("ex", EX)
for employee, manager in reporting:
    g2_extended.add((EX[employee], EX.reportsTo, EX[manager]))

# Alice mentors David; Bob mentors Grace
g2_extended.add((EX.Alice, EX.mentors, EX.David))
g2_extended.add((EX.Bob,   EX.mentors, EX.Grace))

# Query: who is reachable from CEO via (reportsTo | ^mentors)+?
# reportsTo walks DOWN the formal hierarchy (employee → manager)
# ^mentors is the INVERSE of mentors: from mentee we walk TO mentor,
#   so ^mentors means "is mentored by" — we follow Alice←David and Bob←Grace
# Combined: anyone who either reports up to CEO, or is mentored by someone
# who reports up to CEO, is captured.
print("\nEveryone connected to CEO via (reportsTo | ^mentors)+:")
q_combined = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?person WHERE {
    ?person (ex:reportsTo | ^ex:mentors)+ ex:CEO .
}
ORDER BY ?person
"""
for row in g2_extended.query(q_combined):
    print(f"  {str(row.person).split('/')[-1]}")

# What this tells you:
# The formal org chart (reportsTo) shows the official accountability chain.
# The mentorship links (^mentors) expose an INFORMAL influence network.
# Combining them with alternation shows everyone within the CEO's sphere of
# influence — both those who report formally and those connected through
# mentorship.  People reachable ONLY via ^mentors but not via reportsTo+ are
# informal influencers: they get CEO-level visibility without formal authority.
print("""
  [HR insight] reportsTo captures formal authority.
  ^mentors captures informal influence.
  The union shows the CEO's true reach — formal + informal.
  Nodes only reachable through ^mentors are informal influencers:
  high-impact, low-title employees worth watching for leadership roles.
""")
