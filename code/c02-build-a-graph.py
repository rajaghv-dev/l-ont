"""
c02 — Building a Graph
======================
INTUITION FIRST:
  A single triple is one fact. A graph is a *model* — a set of facts
  that collectively describe a slice of reality.

  The power emerges when triples SHARE nodes:
    Alice → worksFor → Acme
    Alice → hasSkill  → Python
    Acme  → locatedIn → Berlin

  Now "Alice" connects to "Acme" connects to "Berlin".
  You can follow the chain. This is what makes a graph different
  from a table: navigation, not just lookup.

  In this exercise you build a small graph for one domain,
  then inspect it by traversing node connections.

REFERENCE:
  rdflib Graph: https://rdflib.readthedocs.io/en/stable/apidocs/rdflib.html#rdflib.Graph
  RDF graph model: https://www.w3.org/TR/rdf11-concepts/#section-rdf-graph
"""

from rdflib import Graph, URIRef, Literal, Namespace, BNode
from rdflib.namespace import RDF, RDFS, XSD, OWL

EX = Namespace("http://example.org/")
g = Graph()
g.bind("ex", EX)      # prettier Turtle output

# ── [HR/Workplace] Org chart as a graph ──────────────────────────────────────
# Classes
g.add((EX.Person,       RDF.type,       OWL.Class))
g.add((EX.Employee,     RDF.type,       OWL.Class))
g.add((EX.Employee,     RDFS.subClassOf, EX.Person))
g.add((EX.Manager,      RDF.type,       OWL.Class))
g.add((EX.Manager,      RDFS.subClassOf, EX.Employee))
g.add((EX.Department,   RDF.type,       OWL.Class))

# Individuals — note: each is a shared node that multiple triples connect to
g.add((EX.Alice,        RDF.type,       EX.Manager))
g.add((EX.Alice,        EX.name,        Literal("Alice Chen")))
g.add((EX.Alice,        EX.manages,     EX.Engineering))
g.add((EX.Alice,        EX.salary,      Literal(120000, datatype=XSD.integer)))

g.add((EX.Bob,          RDF.type,       EX.Employee))
g.add((EX.Bob,          EX.name,        Literal("Bob Kumar")))
g.add((EX.Bob,          EX.reportsTo,   EX.Alice))
g.add((EX.Bob,          EX.worksIn,     EX.Engineering))

g.add((EX.Engineering,  RDF.type,       EX.Department))
g.add((EX.Engineering,  EX.headCount,   Literal(12, datatype=XSD.integer)))

print(f"Graph built: {len(g)} triples\n")

# ── Inspect: what do we know about a single node? ────────────────────────────
def describe_node(graph, node, label):
    """Print all triples where node is the subject."""
    print(f"=== Facts about {label} ===")
    for s, p, o in graph.triples((node, None, None)):
        p_short = str(p).split('/')[-1].split('#')[-1]
        o_short = str(o).split('/')[-1].split('#')[-1] if isinstance(o, URIRef) else str(o)
        print(f"  --[{p_short}]--> {o_short}")
    print()

describe_node(g, EX.Alice, "Alice")
describe_node(g, EX.Bob,   "Bob")
describe_node(g, EX.Engineering, "Engineering dept")

# ── Traversal: follow a chain of connections ─────────────────────────────────
print("=== Chain traversal: Bob → reportsTo → ? → manages → ? ===")
for _, _, manager in g.triples((EX.Bob, EX.reportsTo, None)):
    print(f"  Bob reports to: {str(manager).split('/')[-1]}")
    for _, _, dept in g.triples((manager, EX.manages, None)):
        print(f"  That manager manages: {str(dept).split('/')[-1]}")

# ── Same idea across other domains ───────────────────────────────────────────
print("\n=== Domain mini-graphs (how shared nodes create networks) ===\n")

g2 = Graph()
g2.bind("ex", EX)

# [OS/Linux] Process tree: init → spawns → systemd → spawns → sshd
g2.add((EX.init,        EX.spawns, EX.systemd))
g2.add((EX.systemd,     EX.spawns, EX.sshd))
g2.add((EX.systemd,     EX.spawns, EX.NetworkManager))
g2.add((EX.sshd,        EX.pid,    Literal(1042, datatype=XSD.integer)))

# [HW/Chip] CPU die → contains → core0 → contains → L1cache
g2.add((EX.AppleM4,     EX.contains, EX.PerformanceCore0))
g2.add((EX.AppleM4,     EX.contains, EX.NeuralEngine))
g2.add((EX.PerformanceCore0, EX.contains, EX.L1Cache_P0))
g2.add((EX.L1Cache_P0,  EX.sizeKB, Literal(192, datatype=XSD.integer)))

# [Chemistry] Molecule → hasBond → atom chain
g2.add((EX.Ethanol,     EX.hasCarbonAtoms, Literal(2, datatype=XSD.integer)))
g2.add((EX.Ethanol,     EX.hasFunctionalGroup, EX.HydroxylGroup))
g2.add((EX.HydroxylGroup, EX.formula, Literal("OH")))

for s, p, o in g2:
    s_l = str(s).split('/')[-1]
    p_l = str(p).split('/')[-1]
    o_l = str(o).split('/')[-1] if isinstance(o, URIRef) else str(o)
    print(f"  {s_l:25s} --[{p_l:20s}]--> {o_l}")

# ── Blank nodes: anonymous intermediate nodes ─────────────────────────────────
print("\n=== Blank node example (anonymous intermediate) ===")
# [Legal] A contract has an unnamed clause with a penalty
contract = EX.Contract42
penalty_clause = BNode()   # no URI — an anonymous node
g.add((contract,       EX.hasClause,     penalty_clause))
g.add((penalty_clause, EX.clauseType,    EX.PenaltyClause))
g.add((penalty_clause, EX.penaltyAmount, Literal(5000, datatype=XSD.decimal)))
print("  Contract42 → hasClause → _:b0 (blank node, no URI)")
print("  _:b0 → clauseType → PenaltyClause")
print("  _:b0 → penaltyAmount → 5000")
print("  Blank nodes: useful for reification; avoid for things that need global identity.")

# ── Key insight ───────────────────────────────────────────────────────────────
print("""
KEY INSIGHT:
  Tables store facts IN CELLS. Graphs store facts AS CONNECTIONS.
  When two tables share a foreign key, a DBA joins them.
  When two RDF nodes share a URI, they're already the same node —
  no join needed. This is why ontologies integrate across databases naturally.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: Add a Carol to the org graph (Employee, reportsTo Bob, worksIn Engineering).
        Then write a traversal that prints ALL employees in Engineering.

TODO 2: [Physics] Build a mini-graph: 3 particles (Proton, Neutron, Electron)
        each with mass and charge as datatype properties, and composition
        triples (Proton hasQuark Up, Proton hasQuark Down).
        How many triples does it take?

TODO 3: Count how many triples in g have Alice as the SUBJECT,
        vs. how many have Alice as the OBJECT.
        Hint: g.triples((EX.Alice, None, None))  and  g.triples((None, None, EX.Alice))
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
# Add Carol (Employee, reportsTo Bob, worksIn Engineering), then print all
# Engineering employees.

g.add((EX.Carol,  RDF.type,      EX.Employee))
g.add((EX.Carol,  EX.name,       Literal("Carol Diaz")))
g.add((EX.Carol,  EX.reportsTo,  EX.Bob))
g.add((EX.Carol,  EX.worksIn,    EX.Engineering))

print("\n=== TODO 1: All employees in Engineering ===")
for s, _, _ in g.triples((None, EX.worksIn, EX.Engineering)):
    name_triples = list(g.triples((s, EX.name, None)))
    label = str(name_triples[0][2]) if name_triples else str(s).split('/')[-1]
    print(f"  {label}")

# TODO 2:
# [Physics] Mini-graph: Proton, Neutron, Electron with mass, charge, composition.

g_physics = Graph()
g_physics.bind("ex", EX)

# Proton: mass ≈ 938.3 MeV/c², charge = +1
g_physics.add((EX.Proton,   EX.massInMeV, Literal("938.3",  datatype=XSD.decimal)))
g_physics.add((EX.Proton,   EX.charge,    Literal("1",      datatype=XSD.integer)))
g_physics.add((EX.Proton,   EX.hasQuark,  EX.UpQuark))
g_physics.add((EX.Proton,   EX.hasQuark,  EX.DownQuark))

# Neutron: mass ≈ 939.6 MeV/c², charge = 0
g_physics.add((EX.Neutron,  EX.massInMeV, Literal("939.6",  datatype=XSD.decimal)))
g_physics.add((EX.Neutron,  EX.charge,    Literal("0",      datatype=XSD.integer)))
g_physics.add((EX.Neutron,  EX.hasQuark,  EX.UpQuark))
g_physics.add((EX.Neutron,  EX.hasQuark,  EX.DownQuark))

# Electron: mass ≈ 0.511 MeV/c², charge = -1
g_physics.add((EX.Electron, EX.massInMeV, Literal("0.511",  datatype=XSD.decimal)))
g_physics.add((EX.Electron, EX.charge,    Literal("-1",     datatype=XSD.integer)))

# Quark mass properties
g_physics.add((EX.UpQuark,   EX.massInMeV, Literal("2.2",  datatype=XSD.decimal)))
g_physics.add((EX.DownQuark, EX.massInMeV, Literal("4.7",  datatype=XSD.decimal)))

print(f"\n=== TODO 2: Physics mini-graph — {len(g_physics)} triples ===")
# 3 particles × 2 data props = 6 data triples
# Proton: 2 quark triples, Neutron: 2 quark triples = 4 composition triples
# 2 quark mass triples = 2
# Total: 12 triples
for s, p, o in g_physics:
    s_l = str(s).split('/')[-1]
    p_l = str(p).split('/')[-1]
    o_l = str(o).split('/')[-1] if isinstance(o, URIRef) else str(o)
    print(f"  {s_l:12s} --[{p_l:12s}]--> {o_l}")

# TODO 3:
alice_as_subject = list(g.triples((EX.Alice, None, None)))
alice_as_object  = list(g.triples((None, None, EX.Alice)))

print(f"\n=== TODO 3: Alice in the graph ===")
print(f"  Triples where Alice is SUBJECT: {len(alice_as_subject)}")
for _, p, o in alice_as_subject:
    p_l = str(p).split('/')[-1].split('#')[-1]
    o_l = str(o).split('/')[-1].split('#')[-1] if isinstance(o, URIRef) else str(o)
    print(f"    Alice --[{p_l}]--> {o_l}")

print(f"  Triples where Alice is OBJECT:  {len(alice_as_object)}")
for s, p, _ in alice_as_object:
    s_l = str(s).split('/')[-1]
    p_l = str(p).split('/')[-1].split('#')[-1]
    print(f"    {s_l} --[{p_l}]--> Alice")
# Alice has many outgoing edges (facts ABOUT Alice) and at least one incoming
# (Bob reportsTo Alice), showing she is a well-connected hub node.
