"""
c16 — Property Chain Axioms: Composing Relations
=================================================
LESSON REFERENCE: Lesson 10 — Property Chains (owl:propertyChainAxiom)

TOPIC SUMMARY:
  A property chain axiom says: "if you can traverse a sequence of
  properties in order, you can conclude a direct relation holds."

  Formally:  ∀x,z: (∃y: P(x,y) ∧ Q(y,z)) → R(x,z)
  In OWL:    R owl:propertyChainAxiom (P Q)

  This is NOT the same as transitivity (one property closing over itself).
  A chain COMBINES different properties into a NEW one — like function
  composition: R = Q ∘ P, applied to individuals.

WHAT YOU WILL LEARN:
  - How to assert owl:propertyChainAxiom using rdflib + RDF Collections
  - How owlrl materialises chain inferences at runtime
  - Three real domains: biology genealogy, supply chain logistics, HR org charts
  - SPARQL patterns that distinguish asserted triples from inferred ones
  - Where chains are powerful and where they can be dangerous

REFERENCE:
  OWL2 Primer — property chains:
    https://www.w3.org/TR/owl2-primer/#Property_Chain_Inclusion
  owlrl semantics: https://owl-rl.readthedocs.io
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL
from rdflib.collection import Collection
import owlrl

EX = Namespace("http://example.org/")


def show_triples(g, prop, label):
    """Print every (subject, object) pair for a given property."""
    hits = sorted(
        (str(s).split("/")[-1], str(o).split("/")[-1])
        for s, p, o in g.triples((None, prop, None))
    )
    print(f"\n  [{label}] {prop.split('/')[-1]}:")
    if hits:
        for s, o in hits:
            print(f"    {s:25s} → {o}")
    else:
        print("    (none)")


def declare_chain(g, result_prop, chain_props):
    """
    Assert:  result_prop owl:propertyChainAxiom (chain_props[0] chain_props[1] ...)
    chain_props is a Python list of URIRefs.
    """
    g.add((result_prop, RDF.type, OWL.ObjectProperty))
    list_head = g.resource(result_prop).graph.skolemize() if False else None
    # Build the RDF List inline
    head_node = None
    # Collection requires a pre-created blank node anchor
    from rdflib import BNode
    head_bnode = BNode()
    Collection(g, head_bnode, chain_props)
    g.add((result_prop, OWL.propertyChainAxiom, head_bnode))


# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN 1: [Biology — Genealogy]
# Chain: hasParent o hasParent → hasGrandparent
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 65)
print("DOMAIN 1: [Biology — Genealogy]")
print("  hasParent ∘ hasParent → hasGrandparent")
print("=" * 65)

g1 = Graph()
g1.bind("ex", EX)

# Declare properties
g1.add((EX.hasParent,      RDF.type, OWL.ObjectProperty))
g1.add((EX.hasGrandparent, RDF.type, OWL.ObjectProperty))

# hasGrandparent owl:propertyChainAxiom (hasParent hasParent)
declare_chain(g1, EX.hasGrandparent, [EX.hasParent, EX.hasParent])

# Three-generation family tree:
#   Generation 0 (grandparents): Ada, Byron
#   Generation 1 (parents):      Grace, Charles
#   Generation 2 (grandchildren): Turing, Lovelace
g1.add((EX.Grace,    EX.hasParent, EX.Ada))
g1.add((EX.Grace,    EX.hasParent, EX.Byron))
g1.add((EX.Charles,  EX.hasParent, EX.Ada))   # Ada has two children
g1.add((EX.Turing,   EX.hasParent, EX.Grace))
g1.add((EX.Lovelace, EX.hasParent, EX.Charles))

print("\n  BEFORE reasoning (only explicit hasParent triples):")
show_triples(g1, EX.hasParent,      "gen-1 links")
show_triples(g1, EX.hasGrandparent, "inferred")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g1)

print("\n  AFTER reasoning (hasGrandparent inferred from chain):")
show_triples(g1, EX.hasGrandparent, "inferred")

# SPARQL: who are the grandchildren of Ada?
q_grandchildren = """
PREFIX ex: <http://example.org/>
SELECT ?grandchild WHERE {
    ?grandchild ex:hasGrandparent ex:Ada .
}
ORDER BY ?grandchild
"""
print("\n  SPARQL — grandchildren of Ada:")
for row in g1.query(q_grandchildren):
    print(f"    {str(row.grandchild).split('/')[-1]}")


# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN 2: [Supply Chain — Logistics]
# Chain: manufacturedBy o locatedIn → producedInCountry
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("DOMAIN 2: [Supply Chain — Logistics]")
print("  manufacturedBy ∘ locatedIn → producedInCountry")
print("=" * 65)

print("""
  Why this matters:
    Procurement teams need to know country-of-origin for tariff calculations,
    sanctions screening, and ESG reporting. The base data only says which
    manufacturer made each product and where each manufacturer is located.
    The chain derives the country link automatically.
""")

g2 = Graph()
g2.bind("ex", EX)

# Declare properties
for prop in [EX.manufacturedBy, EX.locatedIn, EX.producedInCountry]:
    g2.add((prop, RDF.type, OWL.ObjectProperty))

# producedInCountry owl:propertyChainAxiom (manufacturedBy locatedIn)
declare_chain(g2, EX.producedInCountry, [EX.manufacturedBy, EX.locatedIn])

# Manufacturers and their countries
g2.add((EX.Toyota_Plant_Nagoya,  EX.locatedIn, EX.Japan))
g2.add((EX.TSMC_Hsinchu,         EX.locatedIn, EX.Taiwan))
g2.add((EX.Foxconn_Shenzhen,     EX.locatedIn, EX.China))

# Products and who made them
g2.add((EX.Camry_2024,     EX.manufacturedBy, EX.Toyota_Plant_Nagoya))
g2.add((EX.A17_Chip,       EX.manufacturedBy, EX.TSMC_Hsinchu))
g2.add((EX.iPhone15_Pro,   EX.manufacturedBy, EX.Foxconn_Shenzhen))
# TSMC also makes chips for other companies
g2.add((EX.M3_Chip,        EX.manufacturedBy, EX.TSMC_Hsinchu))

print("  BEFORE reasoning:")
show_triples(g2, EX.producedInCountry, "supply-chain (none yet)")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g2)

print("  AFTER reasoning:")
show_triples(g2, EX.producedInCountry, "supply-chain (inferred)")

# SPARQL: what products were produced in Taiwan?
q_taiwan = """
PREFIX ex: <http://example.org/>
SELECT ?product WHERE {
    ?product ex:producedInCountry ex:Taiwan .
}
ORDER BY ?product
"""
print("\n  SPARQL — products produced in Taiwan:")
for row in g2.query(q_taiwan):
    print(f"    {str(row.product).split('/')[-1]}")


# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN 3: [HR / Org Chart]
# Chain: reportsTo o reportsTo → indirectReportOf
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("DOMAIN 3: [HR — Org Chart]")
print("  reportsTo ∘ reportsTo → indirectReportOf")
print("=" * 65)

print("""
  Skip-level relationships matter for:
    - 360-degree performance reviews (manager's manager sees indirect reports)
    - Access control (VPs approve spend for all below them)
    - Org analytics (span-of-indirect-control metrics)
  The chain derives them without storing each pair explicitly.
""")

g3 = Graph()
g3.bind("ex", EX)

for prop in [EX.reportsTo, EX.indirectReportOf]:
    g3.add((prop, RDF.type, OWL.ObjectProperty))

# indirectReportOf owl:propertyChainAxiom (reportsTo reportsTo)
declare_chain(g3, EX.indirectReportOf, [EX.reportsTo, EX.reportsTo])

# Three-level org chart:
#   L3 (IC):      Alice, Bob
#   L2 (manager): Carol
#   L1 (director): Diana
g3.add((EX.Alice, EX.reportsTo, EX.Carol))
g3.add((EX.Bob,   EX.reportsTo, EX.Carol))
g3.add((EX.Carol, EX.reportsTo, EX.Diana))

print("  Org chart: Alice → Carol → Diana, Bob → Carol → Diana")
print("\n  BEFORE reasoning:")
show_triples(g3, EX.reportsTo,        "direct reports")
show_triples(g3, EX.indirectReportOf, "skip-level (none yet)")

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g3)

print("\n  AFTER reasoning (skip-level inferred):")
show_triples(g3, EX.indirectReportOf, "skip-level (inferred)")

# SPARQL: who are Diana's indirect reports?
q_skip = """
PREFIX ex: <http://example.org/>
SELECT ?person WHERE {
    ?person ex:indirectReportOf ex:Diana .
}
ORDER BY ?person
"""
print("\n  SPARQL — Diana's indirect reports (skip-level):")
for row in g3.query(q_skip):
    print(f"    {str(row.person).split('/')[-1]}")

# SPARQL: combined — everyone under Diana (direct + indirect)
q_all_under = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?person ?rel WHERE {
    {
        ?person ex:reportsTo ex:Diana .
        BIND("direct" AS ?rel)
    }
    UNION
    {
        ?person ex:indirectReportOf ex:Diana .
        BIND("skip-level" AS ?rel)
    }
}
ORDER BY ?rel ?person
"""
print("\n  SPARQL — everyone below Diana (direct UNION skip-level):")
for row in g3.query(q_all_under):
    name = str(row.person).split("/")[-1]
    print(f"    {name:10s}  ({row.rel})")


# ═══════════════════════════════════════════════════════════════════════════════
# KEY INSIGHT
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("KEY INSIGHT: Chains vs. Transitivity")
print("=" * 65)
print("""
  Transitivity:    P ∘ P → P          (same property closing over itself)
  Property chain:  P ∘ Q → R          (two different props → a third new prop)

  Chains let you cross semantic boundaries:
    manufacturedBy (product→company) + locatedIn (company→place)
    → producedInCountry (product→place)

  Neither input property is transitive; neither is the output.
  The chain is purely a rule about composition across heterogeneous relations.

  Danger: chains can be chained again.
    If you also declare:  producedInCountry ∘ hasTariffZone → subjectToTariff
    you build a multi-hop inference network. This is powerful but hard to debug.
    Always document each chain with a comment explaining its real-world semantics.

  OWL RL reasoners (like owlrl) support property chains natively.
  RDFS reasoners do NOT — chains are an OWL 2 feature.
""")


# ── TODO exercises ─────────────────────────────────────────────────────────────
"""
TODO 1: [Biology — Extended Genealogy]
  Add a fourth generation to the biology graph: add individual "Ada_Jr" who has
  hasParent Ada. Then also declare:
      hasGreatGrandparent  owl:propertyChainAxiom (hasParent hasParent hasParent)
  Run the reasoner and verify that Turing and Lovelace get a hasGreatGrandparent
  triple pointing to Ada's parents (you may add Ada's parents to make the chain
  complete). Which combinations fire? Which don't and why?

TODO 2: [Company Ontology — New Chain]
  Build a new graph with these properties and individuals:
      worksFor:  Alice worksFor Acme, Bob worksFor Initech
      hasHQ:     Acme hasHQ London,  Initech hasHQ Austin
  Declare the chain:
      basedAtCity  owl:propertyChainAxiom (worksFor hasHQ)
  Run the reasoner and write a SPARQL query that returns each person alongside
  their inferred city. Then add a third property:
      basedAtCity ∘ hasTimezone → worksInTimezone
  and extend the data to infer timezones.

TODO 3: [Conceptual — Cycles in Chains]
  Consider:  A owl:propertyChainAxiom (B C)  and  B owl:propertyChainAxiom (A D).
  This means: to derive A you need B, and to derive B you need A — a cycle.
  (a) What would a naive forward-chaining reasoner do when it encounters this?
  (b) OWL 2 Full allows this, but OWL 2 DL does not. Why?
  (c) How does owlrl avoid non-termination in practice?
      (Hint: look at how DeductiveClosure iterates until a fixed point.)
"""

# ── SOLUTIONS ──────────────────────────────────────────────────────────────────

# TODO 1 solution
print("=" * 65)
print("TODO 1: Extended genealogy — three-hop chain (hasGreatGrandparent)")
print("=" * 65)

from rdflib import BNode

g_ext = Graph()
g_ext.bind("ex", EX)

g_ext.add((EX.hasParent,           RDF.type, OWL.ObjectProperty))
g_ext.add((EX.hasGrandparent,      RDF.type, OWL.ObjectProperty))
g_ext.add((EX.hasGreatGrandparent, RDF.type, OWL.ObjectProperty))

# Two-hop chain (same as before)
declare_chain(g_ext, EX.hasGrandparent, [EX.hasParent, EX.hasParent])
# Three-hop chain: hasGreatGrandparent = hasParent ∘ hasParent ∘ hasParent
# owlrl supports chains of length > 2 via the RDF list mechanism
hggp_head = BNode()
Collection(g_ext, hggp_head, [EX.hasParent, EX.hasParent, EX.hasParent])
g_ext.add((EX.hasGreatGrandparent, OWL.propertyChainAxiom, hggp_head))

# Generation 0 (great-grandparents): AncestorA, AncestorB
# Generation 1 (grandparents):       Ada
# Generation 2 (parents):            Grace
# Generation 3 (children):           Turing
g_ext.add((EX.Ada,    EX.hasParent, EX.AncestorA))
g_ext.add((EX.Ada,    EX.hasParent, EX.AncestorB))
g_ext.add((EX.Grace,  EX.hasParent, EX.Ada))
g_ext.add((EX.Turing, EX.hasParent, EX.Grace))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_ext)

print("  hasGrandparent triples (inferred):")
show_triples(g_ext, EX.hasGrandparent, "2-hop")

print("  hasGreatGrandparent triples (inferred):")
show_triples(g_ext, EX.hasGreatGrandparent, "3-hop")

print("""
  Result: Turing → hasGreatGrandparent → AncestorA / AncestorB (3 hops).
  owlrl handles multi-element chains because the RDF list encoding is
  generic — the reasoner iterates until the fixed point is reached.

  Note: OWL 2 RL (the profile owlrl implements) supports property chains
  of any length, provided they appear only on the left side of the
  SubObjectPropertyOf axiom and the chain does not include the property
  itself (no direct self-inclusion).
""")

# TODO 2 solution
print("=" * 65)
print("TODO 2: Company ontology — worksFor ∘ hasHQ → basedAtCity")
print("=" * 65)

g_co = Graph()
g_co.bind("ex", EX)

for prop in [EX.worksFor, EX.hasHQ, EX.basedAtCity, EX.hasTimezone, EX.worksInTimezone]:
    g_co.add((prop, RDF.type, OWL.ObjectProperty))

declare_chain(g_co, EX.basedAtCity,      [EX.worksFor, EX.hasHQ])
declare_chain(g_co, EX.worksInTimezone,  [EX.basedAtCity, EX.hasTimezone])

# Data
g_co.add((EX.Alice, EX.worksFor, EX.Acme))
g_co.add((EX.Bob,   EX.worksFor, EX.Initech))
g_co.add((EX.Acme,    EX.hasHQ, EX.London))
g_co.add((EX.Initech, EX.hasHQ, EX.Austin))
g_co.add((EX.London, EX.hasTimezone, EX.GMT))
g_co.add((EX.Austin, EX.hasTimezone, EX.CST))

owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g_co)

q_city = """
PREFIX ex: <http://example.org/>
SELECT ?person ?city ?tz WHERE {
    ?person ex:basedAtCity     ?city .
    ?person ex:worksInTimezone ?tz .
}
ORDER BY ?person
"""
print("  SPARQL — person → city → timezone (both chains inferred):")
for row in g_co.query(q_city):
    person = str(row.person).split("/")[-1]
    city   = str(row.city).split("/")[-1]
    tz     = str(row.tz).split("/")[-1]
    print(f"    {person:8s}  city={city:8s}  tz={tz}")

# TODO 3 solution — conceptual
print("\n" + "=" * 65)
print("TODO 3: Conceptual — cycles in property chains")
print("=" * 65)
print("""
  Scenario:
    A owl:propertyChainAxiom (B C)   — to derive A-link, need B then C
    B owl:propertyChainAxiom (A D)   — to derive B-link, need A then D

  (a) A naive forward-chaining reasoner would loop indefinitely:
      "Try to derive A → need B → need A → need B → ..."
      unless it checks whether the conclusion is already in the graph
      before re-attempting derivation (i.e., a 'no-new-facts' guard).

  (b) OWL 2 DL forbids this because DL reasoning relies on decidability.
      Cyclic dependencies in the role hierarchy can make reasoning
      undecidable (no guaranteed termination). OWL 2 Full lifts this
      restriction at the cost of losing decidability guarantees.

  (c) owlrl avoids non-termination by running forward-chaining in rounds
      until no new triples are added (the 'fixed point' of the closure).
      Because the graph is finite and each round can only ADD triples
      (never remove), the process is guaranteed to converge. A cycle
      between two chains cannot generate infinitely many new triples —
      it just means the two chains keep re-deriving the same triples,
      which stops adding news facts after the first round that closes
      the cycle. Hence owlrl terminates even on cyclic chains.
""")
