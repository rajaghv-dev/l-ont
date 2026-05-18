"""
c17 — N-ary Relations: Beyond Subject-Predicate-Object
=======================================================
LESSON REFERENCE: Lesson 11 — Modeling N-ary Facts

TOPIC SUMMARY:
  A binary relation (the RDF default) says: subject --predicate--> object.
  But real facts often have MORE than two participants, or need contextual
  annotations (time, confidence, role, source).

  Example: "Alice works at Acme as an Engineer from 2020 to 2024 for $80k/yr."
  This is a 6-ary fact: [Alice, Acme, Engineer, 2020, 2024, 80000].
  You cannot fit all of it into a single triple.

  Four standard patterns — each with different trade-offs:
    1. Intermediate node (reification class)  — most queryable; W3C recommended
    2. rdf:Statement reification              — built into RDF; adds provenance
    3. Named graph                            — graph-level context; SPARQL 1.1
    4. RDF-star (RDF 1.2 / <<s p o>>)        — cleanest syntax; rdflib 6+ support

  This file models the SAME employment fact across all four patterns so you
  can compare syntax, verbosity, and queryability side by side.

WHAT YOU WILL LEARN:
  - Turtle serialisation for each pattern
  - SPARQL query patterns for each
  - When to pick which pattern (write throughput, provenance, tooling)
  - The verbosity vs. queryability trade-off

REFERENCE:
  W3C n-ary relations note: https://www.w3.org/TR/swbp-n-aryRelations/
  RDF-star (RDF 1.2):       https://www.w3.org/2021/12/rdf-star.html
"""

from rdflib import Graph, Dataset, Namespace, Literal, URIRef, BNode
from rdflib.namespace import RDF, RDFS, XSD, OWL
import textwrap

EX = Namespace("http://example.org/")
HR  = Namespace("http://example.org/hr#")

# Shared fact being modelled:
#   Alice  works at  Acme  as  Engineer  from 2020  to 2024  salary 80000
ALICE    = EX.Alice
ACME     = EX.Acme
ENGINEER = HR.Engineer
START    = Literal("2020-01-01", datatype=XSD.date)
END      = Literal("2024-12-31", datatype=XSD.date)
SALARY   = Literal(80000, datatype=XSD.integer)


def sparql_results(g, query, heading):
    """Run a SPARQL SELECT and print results under a heading."""
    print(f"\n  SPARQL — {heading}:")
    rows = list(g.query(query))
    if not rows:
        print("    (no results)")
        return
    for row in rows:
        parts = [f"{k}={str(v).split('/')[-1].split('#')[-1]}"
                 for k, v in zip(row.labels, row) if v is not None]
        print("    " + "  ".join(parts))


# ═══════════════════════════════════════════════════════════════════════════════
# PATTERN 1: INTERMEDIATE NODE (Reification Class)
# W3C recommended pattern for n-ary relations
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 65)
print("PATTERN 1: Intermediate Node / Reification Class")
print("=" * 65)
print("""
  Create a new class (ex:Employment) and make the n-ary fact an
  instance of it. Each "participant" of the fact becomes a property
  pointing FROM that instance.

  Pro: fully queryable; each property is independently accessible.
  Con: triples proliferate; the original "Alice worksAt Acme" triple
       is not directly asserted — it's reconstructed from the node.
""")

g1 = Graph()
g1.bind("ex", EX)
g1.bind("hr", HR)

# Declare the reification class and its properties
g1.add((HR.Employment,    RDF.type,  OWL.Class))
g1.add((HR.employee,      RDF.type,  OWL.ObjectProperty))
g1.add((HR.employer,      RDF.type,  OWL.ObjectProperty))
g1.add((HR.role,          RDF.type,  OWL.ObjectProperty))
g1.add((HR.startDate,     RDF.type,  OWL.DatatypeProperty))
g1.add((HR.endDate,       RDF.type,  OWL.DatatypeProperty))
g1.add((HR.annualSalary,  RDF.type,  OWL.DatatypeProperty))

# The n-ary fact as a named instance
emp1 = EX.AliceAtAcme_2020_2024
g1.add((emp1, RDF.type,          HR.Employment))
g1.add((emp1, HR.employee,       ALICE))
g1.add((emp1, HR.employer,       ACME))
g1.add((emp1, HR.role,           ENGINEER))
g1.add((emp1, HR.startDate,      START))
g1.add((emp1, HR.endDate,        END))
g1.add((emp1, HR.annualSalary,   SALARY))

# Add a second employment fact for contrast
emp2 = EX.AliceAtBeta_2025
g1.add((emp2, RDF.type,          HR.Employment))
g1.add((emp2, HR.employee,       ALICE))
g1.add((emp2, HR.employer,       EX.BetaCorp))
g1.add((emp2, HR.role,           HR.SeniorEngineer))
g1.add((emp2, HR.startDate,      Literal("2025-01-01", datatype=XSD.date)))
g1.add((emp2, HR.annualSalary,   Literal(110000, datatype=XSD.integer)))

print("  Turtle serialisation of the intermediate node:")
ttl = g1.serialize(format="turtle")
# Print only the triples about the employment nodes (skip declarations)
for block in ttl.split("\n\n"):
    if "Employment" in block and "employee" in block:
        print(textwrap.indent(block, "    "))

sparql_results(g1, """
    PREFIX hr: <http://example.org/hr#>
    PREFIX ex: <http://example.org/>
    SELECT ?employer ?role ?start ?end ?salary WHERE {
        ?emp  a            hr:Employment ;
              hr:employee  ex:Alice ;
              hr:employer  ?employer ;
              hr:role      ?role ;
              hr:startDate ?start ;
              hr:annualSalary ?salary .
        OPTIONAL { ?emp hr:endDate ?end }
    }
    ORDER BY ?start
""", "Alice's employment history (Pattern 1 — intermediate node)")

# Active role at a point in time
sparql_results(g1, """
    PREFIX hr: <http://example.org/hr#>
    PREFIX ex: <http://example.org/>
    PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
    SELECT ?role ?employer WHERE {
        ?emp  a            hr:Employment ;
              hr:employee  ex:Alice ;
              hr:role      ?role ;
              hr:employer  ?employer ;
              hr:startDate ?start .
        OPTIONAL { ?emp hr:endDate ?end }
        FILTER(?start <= "2022-06-01"^^xsd:date)
        FILTER(!BOUND(?end) || ?end >= "2022-06-01"^^xsd:date)
    }
""", "Alice's role on 2022-06-01 (Pattern 1)")


# ═══════════════════════════════════════════════════════════════════════════════
# PATTERN 2: rdf:Statement REIFICATION
# Built-in RDF mechanism for annotating a single base triple
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PATTERN 2: rdf:Statement Reification")
print("=" * 65)
print("""
  RDF has four built-in reification predicates:
    rdf:Statement, rdf:subject, rdf:predicate, rdf:object.

  You create a "statement node" that points at an existing triple,
  then attach metadata (time, confidence, source) to that node.

  Pro: built into the RDF spec; good for provenance and versioning.
  Con: verbose (4 extra triples per annotation); the base triple must
       also exist separately — the statement node does NOT imply it.
       Querying requires joining on all four reification properties.
""")

g2 = Graph()
g2.bind("ex", EX)
g2.bind("hr", HR)

# The base triple (must exist independently)
g2.add((ALICE, HR.worksAt, ACME))

# rdf:Statement node annotates the base triple with temporal context
stmt_alice = EX.stmt_alice_acme
g2.add((stmt_alice, RDF.type,       RDF.Statement))
g2.add((stmt_alice, RDF.subject,    ALICE))
g2.add((stmt_alice, RDF.predicate,  HR.worksAt))
g2.add((stmt_alice, RDF.object,     ACME))
# Annotations on the statement node
g2.add((stmt_alice, HR.role,        ENGINEER))
g2.add((stmt_alice, HR.startDate,   START))
g2.add((stmt_alice, HR.endDate,     END))
g2.add((stmt_alice, HR.annualSalary, SALARY))
g2.add((stmt_alice, HR.source,      Literal("HRIS export 2024-01")))

print("  Turtle serialisation (rdf:Statement node):")
ttl2 = g2.serialize(format="turtle")
for block in ttl2.split("\n\n"):
    if "Statement" in block or "worksAt" in block:
        print(textwrap.indent(block.strip(), "    "))

sparql_results(g2, """
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX hr: <http://example.org/hr#>
    PREFIX ex: <http://example.org/>
    SELECT ?subj ?obj ?role ?start ?end ?source WHERE {
        ?stmt  a            rdf:Statement ;
               rdf:subject  ?subj ;
               rdf:object   ?obj ;
               hr:role      ?role ;
               hr:startDate ?start ;
               hr:source    ?source .
        OPTIONAL { ?stmt hr:endDate ?end }
    }
""", "Employment via rdf:Statement (Pattern 2)")


# ═══════════════════════════════════════════════════════════════════════════════
# PATTERN 3: NAMED GRAPH
# Each employment fact lives in its own named graph
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PATTERN 3: Named Graph")
print("=" * 65)
print("""
  A named graph wraps a SET of triples under a graph URI.
  You annotate the graph URI with metadata instead of annotating
  individual triples.

  Difference from rdf:Statement:
    - rdf:Statement annotates ONE triple via a node inside the default graph.
    - Named graph annotates ALL triples inside a graph via its URI.
    Use rdf:Statement when you need per-triple provenance.
    Use named graphs when all triples in a set share the same context
    (e.g., "everything asserted by this source at this time").

  Pro: natural boundary for batch data; great for SPARQL 1.1 GRAPH queries.
  Con: most triple stores treat the graph URI as opaque — querying the
       graph metadata requires an additional join on the metadata graph.
""")

ds = Dataset()
ds.bind("ex", EX)
ds.bind("hr", HR)

# Graph URI encodes identity of this employment claim
emp_graph_uri = EX.employment_alice_acme_2020
emp_graph = ds.graph(emp_graph_uri)
emp_graph.add((ALICE, HR.worksAt,     ACME))
emp_graph.add((ALICE, HR.hasRole,     ENGINEER))
emp_graph.add((ALICE, HR.startDate,   START))
emp_graph.add((ALICE, HR.endDate,     END))
emp_graph.add((ALICE, HR.salary,      SALARY))

# Metadata about the named graph lives in the default (or metadata) graph
meta = ds.graph(EX.metadata_graph)
meta.add((emp_graph_uri, RDF.type,      EX.EmploymentClaim))
meta.add((emp_graph_uri, EX.recordedBy, Literal("HRIS system")))
meta.add((emp_graph_uri, EX.asOfDate,   Literal("2024-01-15", datatype=XSD.date)))

# A second employment in a separate named graph
emp_graph2_uri = EX.employment_alice_beta_2025
emp_graph2 = ds.graph(emp_graph2_uri)
emp_graph2.add((ALICE, HR.worksAt,   EX.BetaCorp))
emp_graph2.add((ALICE, HR.hasRole,   HR.SeniorEngineer))
emp_graph2.add((ALICE, HR.startDate, Literal("2025-01-01", datatype=XSD.date)))

meta.add((emp_graph2_uri, RDF.type,      EX.EmploymentClaim))
meta.add((emp_graph2_uri, EX.recordedBy, Literal("LinkedIn import")))

sparql_results(ds, """
    PREFIX hr: <http://example.org/hr#>
    PREFIX ex: <http://example.org/>
    SELECT ?g ?employer ?start ?role WHERE {
        GRAPH ?g {
            ex:Alice  hr:worksAt   ?employer ;
                      hr:startDate ?start ;
                      hr:hasRole   ?role .
        }
    }
    ORDER BY ?start
""", "All employment claims via named GRAPH (Pattern 3)")

# Also query the metadata graph to show the provenance angle
sparql_results(ds, """
    PREFIX ex: <http://example.org/>
    SELECT ?g ?source WHERE {
        GRAPH ex:metadata_graph {
            ?g  a            ex:EmploymentClaim ;
                ex:recordedBy ?source .
        }
    }
    ORDER BY ?g
""", "Provenance metadata for each employment graph (Pattern 3)")


# ═══════════════════════════════════════════════════════════════════════════════
# PATTERN 4: RDF-STAR (RDF 1.2 / W3C Recommendation 2024)
# Annotating a triple directly using <<s p o>> embedded triples
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("PATTERN 4: RDF-star  (RDF 1.2 — syntax demonstration)")
print("=" * 65)
print("""
  RDF-star (standardised in RDF 1.2, W3C 2024) lets you use a triple
  as the subject or object of another triple, using <<s p o>> syntax.
  This is the most concise annotation mechanism.

  The same employment fact in Turtle-star:

    @prefix ex: <http://example.org/> .
    @prefix hr: <http://example.org/hr#> .
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

    # Base triple (asserted normally)
    ex:Alice hr:worksAt ex:Acme .

    # Annotations on the embedded triple — no separate node needed
    <<ex:Alice hr:worksAt ex:Acme>>
        hr:role          hr:Engineer ;
        hr:startDate     "2020-01-01"^^xsd:date ;
        hr:endDate       "2024-12-31"^^xsd:date ;
        hr:annualSalary  80000 ;
        hr:confidence    "0.99"^^xsd:decimal .

  And in SPARQL-star (SPARQL 1.2):

    SELECT ?role ?start ?end ?salary WHERE {
        <<ex:Alice hr:worksAt ex:Acme>>
            hr:role         ?role ;
            hr:startDate    ?start ;
            hr:endDate      ?end ;
            hr:annualSalary ?salary .
    }

  NOTE on rdflib 7.6 support:
    rdflib 7.6 does not yet fully support RDF-star triple terms as native
    graph nodes. The Turtle-star parser is not bundled. A community fork
    (rdflib-rdfstar) provides partial support, and rdflib's upstream
    tracking issue is open. The patterns above are valid syntax you will
    encounter in triple stores like Stardog, GraphDB, and Apache Jena
    (all support RDF-star natively since 2022-2023).

    For now, use Pattern 1 (intermediate node) or Pattern 2 (rdf:Statement)
    in rdflib 7. When your target triple store supports RDF-star, Pattern 4
    gives you the cleanest read-modify cycle.
""")

# Demonstrate: you CAN simulate the annotation concept using rdf:Statement
# in rdflib, which is the closest native equivalent
print("  Closest rdflib equivalent (rdf:Statement with confidence score):")
g4_sim = Graph()
g4_sim.bind("ex", EX)
g4_sim.bind("hr", HR)

g4_sim.add((ALICE, HR.worksAt, ACME))   # base triple

stmt = EX.stmt_alice_rdfstar
g4_sim.add((stmt, RDF.type,          RDF.Statement))
g4_sim.add((stmt, RDF.subject,       ALICE))
g4_sim.add((stmt, RDF.predicate,     HR.worksAt))
g4_sim.add((stmt, RDF.object,        ACME))
g4_sim.add((stmt, HR.role,           ENGINEER))
g4_sim.add((stmt, HR.startDate,      START))
g4_sim.add((stmt, HR.endDate,        END))
g4_sim.add((stmt, HR.annualSalary,   SALARY))
g4_sim.add((stmt, HR.confidence,     Literal("0.99", datatype=XSD.decimal)))

ttl4 = g4_sim.serialize(format="turtle")
for block in ttl4.split("\n\n"):
    if "Statement" in block:
        print(textwrap.indent(block.strip(), "    "))


# ═══════════════════════════════════════════════════════════════════════════════
# COMPARISON TABLE
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("COMPARISON: Which pattern when?")
print("=" * 65)
print("""
  Pattern             | Extra triples | Query complexity | Best for
  ────────────────────┼───────────────┼──────────────────┼──────────────────────
  1. Intermediate node| 1 node + N    | JOIN on node     | Richly structured facts
                      | (6 triples)   | straightforward  | with many properties
  ────────────────────┼───────────────┼──────────────────┼──────────────────────
  2. rdf:Statement     | 4 + M         | JOIN on 4 props  | Per-triple provenance
                      | per triple    | more verbose     | trust & audit trails
  ────────────────────┼───────────────┼──────────────────┼──────────────────────
  3. Named graph      | 0 (in graph)  | GRAPH clause     | Batch/dataset context
                      | +meta graph   | simple           | versioning, source IDs
  ────────────────────┼───────────────┼──────────────────┼──────────────────────
  4. RDF-star         | M annotations | SPARQL-star      | Annotation-heavy data
                      | per triple    | <<>> syntax      | knowledge graphs, ML
  ────────────────────┴───────────────┴──────────────────┴──────────────────────

  High write-throughput verdict → Pattern 3 (named graph) or Pattern 1.
  Named graphs incur no extra triple overhead per fact (the metadata goes
  in a separate administrative graph), so ingestion is faster. Pattern 1
  is queryable via standard SPARQL 1.0 without graph extensions, making it
  more portable across triple stores.
  (See TODO 3 for the full analysis.)
""")


# ── TODO exercises ─────────────────────────────────────────────────────────────
"""
TODO 1: [Medical] Model a "drug prescription" n-ary fact using the
  intermediate-node pattern (Pattern 1).

  The fact:
    Patient: Bob
    Drug:    Metformin
    Dose:    500 mg/day
    Start:   2022-06-01
    End:     2023-12-31
    Prescriber: Dr_Chen

  Steps:
    a) Declare a class  ex:Prescription  with properties:
         ex:patient, ex:drug, ex:doseMgPerDay, ex:prescriber,
         ex:startDate, ex:endDate
    b) Create the instance  ex:Bob_Metformin_2022  as a Prescription.
    c) Add a second prescription for Bob (Lisinopril, 10mg/day,
       2023-03-01 to present — leave endDate unbound).

TODO 2: [Medical — SPARQL]
  Using the graph from TODO 1, write a SPARQL query that returns all
  prescriptions whose endDate is AFTER 2023-01-01 OR that have no endDate
  (i.e., currently active).
  The result should include ?drug, ?dose, ?start, and optionally ?end.

TODO 3: [Conceptual — write throughput]
  Your team is building a healthcare data platform that ingests 50 000
  clinical events per second, each needing time and source annotations.
  You must choose between Pattern 1 (intermediate node) and Pattern 3
  (named graph). Explain:
    a) Why Pattern 3 has lower write overhead at ingestion time.
    b) What you lose in query expressiveness compared to Pattern 1.
    c) In which scenario would you deliberately choose Pattern 2
       (rdf:Statement) despite its verbosity?
"""

# ── SOLUTIONS ──────────────────────────────────────────────────────────────────

# TODO 1 + 2 solution
print("=" * 65)
print("TODO 1 + 2: Drug prescription — intermediate node + SPARQL")
print("=" * 65)

g_rx = Graph()
g_rx.bind("ex", EX)

# Class and property declarations
g_rx.add((EX.Prescription,   RDF.type, OWL.Class))
for prop, ptype in [
    (EX.patient,        OWL.ObjectProperty),
    (EX.drug,           OWL.ObjectProperty),
    (EX.prescriber,     OWL.ObjectProperty),
    (EX.doseMgPerDay,   OWL.DatatypeProperty),
    (EX.rxStartDate,    OWL.DatatypeProperty),
    (EX.rxEndDate,      OWL.DatatypeProperty),
]:
    g_rx.add((prop, RDF.type, ptype))

# Prescription 1: Bob — Metformin — Dr_Chen — 2022-06-01 to 2023-12-31
rx1 = EX.Bob_Metformin_2022
g_rx.add((rx1, RDF.type,         EX.Prescription))
g_rx.add((rx1, EX.patient,       EX.Bob))
g_rx.add((rx1, EX.drug,          EX.Metformin))
g_rx.add((rx1, EX.doseMgPerDay,  Literal(500,  datatype=XSD.integer)))
g_rx.add((rx1, EX.prescriber,    EX.Dr_Chen))
g_rx.add((rx1, EX.rxStartDate,   Literal("2022-06-01", datatype=XSD.date)))
g_rx.add((rx1, EX.rxEndDate,     Literal("2023-12-31", datatype=XSD.date)))

# Prescription 2: Bob — Lisinopril — Dr_Chen — 2023-03-01 (ongoing)
rx2 = EX.Bob_Lisinopril_2023
g_rx.add((rx2, RDF.type,         EX.Prescription))
g_rx.add((rx2, EX.patient,       EX.Bob))
g_rx.add((rx2, EX.drug,          EX.Lisinopril))
g_rx.add((rx2, EX.doseMgPerDay,  Literal(10,   datatype=XSD.integer)))
g_rx.add((rx2, EX.prescriber,    EX.Dr_Chen))
g_rx.add((rx2, EX.rxStartDate,   Literal("2023-03-01", datatype=XSD.date)))
# No rxEndDate — currently active

sparql_results(g_rx, """
    PREFIX ex: <http://example.org/>
    PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
    SELECT ?drug ?dose ?start ?end WHERE {
        ?rx  a            ex:Prescription ;
             ex:patient   ex:Bob ;
             ex:drug      ?drug ;
             ex:doseMgPerDay ?dose ;
             ex:rxStartDate  ?start .
        OPTIONAL { ?rx ex:rxEndDate ?end }
        FILTER (
            !BOUND(?end) ||
            ?end > "2023-01-01"^^xsd:date
        )
    }
    ORDER BY ?start
""", "TODO 2 — prescriptions ending after 2023-01-01 (or ongoing)")

# TODO 3 solution — conceptual
print("\n" + "=" * 65)
print("TODO 3: Conceptual — write throughput, pattern choice")
print("=" * 65)
print("""
  (a) Pattern 3 (named graph) lower write overhead:
      For each clinical event, Pattern 1 adds N+1 triples (the node + its
      properties). A 6-property fact = 7 triples. Named graphs add only
      the clinical triples themselves inside a fresh graph URI, plus a few
      metadata triples once in the metadata graph. The per-event overhead
      is just the 1-2 context triples (graph URI → source, timestamp) rather
      than a dedicated blank/named node per fact. At 50k events/sec, this
      is a measurable difference in write amplification.

  (b) Loss of expressiveness with Pattern 3:
      Named graphs bundle ALL properties of an event under one graph URI.
      You cannot independently annotate a SINGLE triple within the graph with
      different provenance (e.g., "this specific blood pressure reading was
      flagged for review, but the other triples in the same event are fine").
      Pattern 1 allows per-property annotations via extra properties on the
      intermediate node. SPARQL GRAPH queries are also less composable with
      inference (most reasoners do not reason across named graph boundaries).

  (c) When to choose Pattern 2 (rdf:Statement) despite verbosity:
      When you need to annotate individual triples from data you don't own —
      i.e., you cannot add a new intermediate-node class to the source schema.
      Example: you receive a stream of standard RDF triples from a third-party
      vocabulary (e.g., schema.org or FHIR RDF) and need to attach your own
      confidence scores or temporal context to specific triples without
      modifying the original data model. rdf:Statement lets you "point at"
      any existing triple from outside and annotate it without altering the
      triple itself.
""")
