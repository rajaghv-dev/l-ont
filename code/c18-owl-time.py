"""
c18 — OWL-Time: Temporal Facts and Allen's Interval Relations
=============================================================
LESSON REFERENCE: Lesson 12 — OWL-Time and Temporal Reasoning

TOPIC SUMMARY:
  Time is pervasive in real knowledge — projects have phases, employees have
  tenures, prescriptions have validity windows. OWL-Time gives you a formal
  vocabulary for representing these, so you can reason about WHEN things are
  true rather than just WHETHER they are true.

  Two key concepts:
    time:Instant   — a point in time (no duration)
    time:ProperInterval — a period with a distinct start and end

  Allen's 13 interval relations (1983) are the complete vocabulary for how
  two intervals can relate:
    before, meets, overlaps, starts, during, finishes, equals
    (and their inverses: after, metBy, overlappedBy, startedBy, contains, finishedBy)

  OWL-Time (https://www.w3.org/TR/owl-time/) maps these to OWL properties
  so you can assert them, query them, and (with SPARQL date filters) derive them
  from actual date literals.

WHAT YOU WILL LEARN:
  - How to model time:Instant and time:ProperInterval with xsd:date literals
  - How to assert Allen relations (time:before, time:meets, time:overlaps, etc.)
  - SPARQL patterns for temporal queries (point-in-time, range overlap)
  - The difference between asserting an OWL-Time property vs. filtering on dates
  - Three real domains: software releases, HR tenure, medical prescriptions

REFERENCE:
  OWL-Time spec:    https://www.w3.org/TR/owl-time/
  Allen's paper:    https://dl.acm.org/doi/10.1145/182.358434
  rdflib TIME ns:   https://www.w3.org/2006/time#  (available as rdflib.namespace.TIME)
"""

from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, RDFS, XSD, OWL, TIME

EX = Namespace("http://example.org/")


def q(g, sparql_str, heading):
    """Run a SPARQL SELECT and print results."""
    print(f"\n  SPARQL — {heading}:")
    rows = list(g.query(sparql_str))
    if not rows:
        print("    (no results)")
        return
    for row in rows:
        parts = []
        for var in row.labels:
            val = getattr(row, var)
            if val is None:
                continue
            s = str(val)
            # shorten URIs to local name
            if s.startswith("http://"):
                s = s.split("/")[-1].split("#")[-1]
            parts.append(f"{var}={s}")
        print("    " + "  ".join(parts))


def add_interval(g, uri, start_date_str, end_date_str=None, label=None):
    """
    Add a time:ProperInterval with optional start/end Instants.
    Dates are ISO 8601 strings. If end_date_str is None, interval is open.
    """
    g.add((uri, RDF.type, TIME.ProperInterval))
    if label:
        g.add((uri, RDFS.label, Literal(label)))
    if start_date_str:
        start_inst = URIRef(str(uri) + "_start")
        g.add((start_inst, RDF.type, TIME.Instant))
        g.add((start_inst, TIME.inXSDDate,
               Literal(start_date_str, datatype=XSD.date)))
        g.add((uri, TIME.hasBeginning, start_inst))
    if end_date_str:
        end_inst = URIRef(str(uri) + "_end")
        g.add((end_inst, RDF.type, TIME.Instant))
        g.add((end_inst, TIME.inXSDDate,
               Literal(end_date_str, datatype=XSD.date)))
        g.add((uri, TIME.hasEnd, end_inst))


# ═══════════════════════════════════════════════════════════════════════════════
# SCENARIO 1: [Software Engineering — Release Cycle]
# Phases: Design → Dev → QA → Release
# Allen relations: meets (no gap), overlaps (phases overlap), before (gap)
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 65)
print("SCENARIO 1: [Software Engineering] Release cycle phases")
print("=" * 65)
print("""
  Release cycle for v2.0:
    Design:  2024-01-01  →  2024-02-29   (2 months)
    Dev:     2024-02-29  →  2024-06-30   (meets Design — starts the day Design ends)
    QA:      2024-06-15  →  2024-07-31   (overlaps Dev — QA starts during Dev)
    Release: 2024-07-31  →  2024-08-01   (meets QA)

  Allen relations asserted:
    Design  time:meets   Dev
    Dev     time:overlaps QA
    QA      time:meets   Release
""")

g1 = Graph()
g1.bind("ex", EX)
g1.bind("time", TIME)

# Define the four phase intervals
add_interval(g1, EX.phase_design,  "2024-01-01", "2024-02-29", "Design")
add_interval(g1, EX.phase_dev,     "2024-02-29", "2024-06-30", "Development")
add_interval(g1, EX.phase_qa,      "2024-06-15", "2024-07-31", "QA")
add_interval(g1, EX.phase_release, "2024-07-31", "2024-08-01", "Release")

# Assert Allen relations
# time:meets — interval A ends exactly where interval B begins (no gap, no overlap)
g1.add((EX.phase_design,  TIME.intervalMeets,    EX.phase_dev))
# time:overlaps — A starts before B starts, A ends during B
g1.add((EX.phase_dev,     TIME.intervalOverlaps, EX.phase_qa))
# time:meets again — QA ends exactly where Release begins
g1.add((EX.phase_qa,      TIME.intervalMeets,    EX.phase_release))

# Also assert before for the Design → QA skip (non-adjacent phases)
g1.add((EX.phase_design, TIME.intervalBefore, EX.phase_qa))
g1.add((EX.phase_design, TIME.intervalBefore, EX.phase_release))

# Query 1: all phases that MEET another phase (zero-gap handoffs)
q(g1, """
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?phaseA ?labelA ?phaseB ?labelB WHERE {
        ?phaseA time:intervalMeets ?phaseB .
        OPTIONAL { ?phaseA rdfs:label ?labelA }
        OPTIONAL { ?phaseB rdfs:label ?labelB }
    }
    ORDER BY ?labelA
""", "Phases that MEET (zero-gap handoffs)")

# Query 2: find all phases that overlap — QA and Dev share work-in-progress
q(g1, """
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?phaseA ?labelA ?phaseB ?labelB WHERE {
        ?phaseA time:intervalOverlaps ?phaseB .
        OPTIONAL { ?phaseA rdfs:label ?labelA }
        OPTIONAL { ?phaseB rdfs:label ?labelB }
    }
""", "Phases that OVERLAP (parallel work)")

# Query 3: phases that are active on a specific date using date filters
target_date = "2024-06-20"
q(g1, f"""
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
    SELECT ?phase ?label ?start ?end WHERE {{
        ?phase a time:ProperInterval ;
               time:hasBeginning ?startInst ;
               time:hasEnd       ?endInst .
        OPTIONAL {{ ?phase rdfs:label ?label }}
        ?startInst time:inXSDDate ?start .
        ?endInst   time:inXSDDate ?end .
        FILTER(?start <= "{target_date}"^^xsd:date && ?end >= "{target_date}"^^xsd:date)
    }}
    ORDER BY ?start
""", f"Phases active on {target_date} (SPARQL date filter)")


# ═══════════════════════════════════════════════════════════════════════════════
# SCENARIO 2: [HR — Employee Tenure]
# Alice's role progression: Junior Engineer → Senior Engineer → Staff Engineer
# Allen relation used: time:meets (each role ends where the next begins)
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("SCENARIO 2: [HR] Alice's role progression over time")
print("=" * 65)
print("""
  Alice's career at Omega Corp:
    Junior Engineer:  2018-06-01  →  2021-05-31
    Senior Engineer:  2021-06-01  →  2024-05-31
    Staff Engineer:   2024-06-01  →  (ongoing / open interval)

  Each role MEETS the next — no gaps, no overlaps.
  An open interval (no end date) models a currently active tenure.
""")

g2 = Graph()
g2.bind("ex", EX)
g2.bind("time", TIME)

# Role intervals
add_interval(g2, EX.alice_junior,  "2018-06-01", "2021-05-31", "Junior Engineer")
add_interval(g2, EX.alice_senior,  "2021-06-01", "2024-05-31", "Senior Engineer")
add_interval(g2, EX.alice_staff,   "2024-06-01", None,         "Staff Engineer")  # open

# Allen: each meets the next
g2.add((EX.alice_junior, TIME.intervalMeets, EX.alice_senior))
g2.add((EX.alice_senior, TIME.intervalMeets, EX.alice_staff))

# Annotate each interval with the actual role URI
g2.add((EX.alice_junior, EX.forRole,   EX.JuniorEngineer))
g2.add((EX.alice_senior, EX.forRole,   EX.SeniorEngineer))
g2.add((EX.alice_staff,  EX.forRole,   EX.StaffEngineer))
g2.add((EX.alice_junior, EX.employee,  EX.Alice))
g2.add((EX.alice_senior, EX.employee,  EX.Alice))
g2.add((EX.alice_staff,  EX.employee,  EX.Alice))

# Query: "What was Alice's role in 2022?"
# Uses date filters on the interval boundaries
q(g2, """
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX ex:   <http://example.org/>
    PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
    SELECT ?role ?start ?end WHERE {
        ?tenure  ex:employee  ex:Alice ;
                 ex:forRole   ?role ;
                 time:hasBeginning ?si .
        ?si time:inXSDDate ?start .
        OPTIONAL {
            ?tenure time:hasEnd ?ei .
            ?ei time:inXSDDate ?end .
        }
        FILTER (?start <= "2022-01-01"^^xsd:date)
        FILTER (!BOUND(?end) || ?end >= "2022-01-01"^^xsd:date)
    }
""", "Alice's role on 2022-01-01 (point-in-time lookup)")

# Query: full career timeline
q(g2, """
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX ex:   <http://example.org/>
    SELECT ?role ?start ?end WHERE {
        ?tenure  ex:employee  ex:Alice ;
                 ex:forRole   ?role ;
                 time:hasBeginning ?si .
        ?si time:inXSDDate ?start .
        OPTIONAL {
            ?tenure time:hasEnd ?ei .
            ?ei time:inXSDDate ?end .
        }
    }
    ORDER BY ?start
""", "Alice's full career timeline")

# Query: roles in order using the Allen meets chain
q(g2, """
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX ex:   <http://example.org/>
    SELECT ?roleA ?roleB WHERE {
        ?tenureA time:intervalMeets ?tenureB .
        ?tenureA ex:forRole ?roleA .
        ?tenureB ex:forRole ?roleB .
    }
    ORDER BY ?roleA
""", "Promotion sequence via time:intervalMeets")


# ═══════════════════════════════════════════════════════════════════════════════
# SCENARIO 3: [Medical — Prescription Overlap]
# Metformin (2022-03 to 2023-06) overlaps Lisinopril (2022-09 to ongoing)
# Allen relation: time:overlaps — first drug's window straddles second drug's start
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("SCENARIO 3: [Medical] Drug prescription overlap detection")
print("=" * 65)
print("""
  Patient: Bob
    Metformin:  2022-03-01  →  2023-06-30   (diabetes, 18 months)
    Lisinopril: 2022-09-01  →  (ongoing)    (hypertension, added mid-Metformin)

  Allen relation: Metformin intervalOverlaps Lisinopril
    — Metformin starts BEFORE Lisinopril starts
    — Metformin ends DURING Lisinopril (after Lisinopril starts, before it ends)
    — The co-prescription window is 2022-09-01 to 2023-06-30

  Clinical relevance: concurrent prescriptions need drug-interaction checks.
  Modelling the Allen relation makes it queriable: "find all overlapping Rx pairs".
""")

g3 = Graph()
g3.bind("ex", EX)
g3.bind("time", TIME)

add_interval(g3, EX.rx_metformin,   "2022-03-01", "2023-06-30", "Metformin course")
add_interval(g3, EX.rx_lisinopril,  "2022-09-01", None,         "Lisinopril course")

# Assert the Allen overlap relation
g3.add((EX.rx_metformin,  TIME.intervalOverlaps, EX.rx_lisinopril))

# Annotate with patient and drug info
g3.add((EX.rx_metformin,  EX.patient, EX.Bob))
g3.add((EX.rx_metformin,  EX.drug,    EX.Metformin))
g3.add((EX.rx_lisinopril, EX.patient, EX.Bob))
g3.add((EX.rx_lisinopril, EX.drug,    EX.Lisinopril))

# Query 1: find all overlapping prescription pairs via the Allen property
q(g3, """
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX ex:   <http://example.org/>
    SELECT ?drugA ?drugB ?patient WHERE {
        ?rxA time:intervalOverlaps ?rxB .
        ?rxA ex:drug ?drugA ;  ex:patient ?patient .
        ?rxB ex:drug ?drugB .
    }
""", "Overlapping prescriptions (via Allen time:intervalOverlaps)")

# Query 2: compute the co-prescription window using date arithmetic
q(g3, """
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX ex:   <http://example.org/>
    PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
    SELECT ?drugA ?drugB ?coStart ?coEnd WHERE {
        ?rxA time:intervalOverlaps ?rxB .
        ?rxA ex:drug ?drugA ;
             time:hasBeginning ?siA ; time:hasEnd ?eiA .
        ?rxB ex:drug ?drugB ;
             time:hasBeginning ?siB .
        ?siA time:inXSDDate ?startA .
        ?eiA time:inXSDDate ?endA .
        ?siB time:inXSDDate ?startB .
        OPTIONAL { ?rxB time:hasEnd ?eiB . ?eiB time:inXSDDate ?endB . }
        # co-prescription window: max(startA, startB) to min(endA, endB)
        BIND(IF(?startA > ?startB, ?startA, ?startB) AS ?coStart)
        BIND(?endA AS ?coEnd)
    }
""", "Co-prescription window (overlap dates)")

# Query 3: drugs still active after a given date (open interval = ongoing)
cutoff = "2023-01-01"
q(g3, f"""
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX ex:   <http://example.org/>
    PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
    SELECT ?drug ?start ?end WHERE {{
        ?rx  a    time:ProperInterval ;
             ex:drug ?drug ;
             time:hasBeginning ?si .
        ?si time:inXSDDate ?start .
        OPTIONAL {{ ?rx time:hasEnd ?ei . ?ei time:inXSDDate ?end . }}
        FILTER(!BOUND(?end) || ?end > "{cutoff}"^^xsd:date)
    }}
    ORDER BY ?start
""", f"Prescriptions active after {cutoff} (open OR ending after cutoff)")


# ═══════════════════════════════════════════════════════════════════════════════
# KEY INSIGHT: OWL-Time properties vs. SPARQL date filters
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 65)
print("KEY INSIGHT: OWL-Time relations vs. SPARQL FILTER on dates")
print("=" * 65)
print("""
  Approach A — Assert the Allen relation explicitly:
      ex:rx_metformin  time:intervalOverlaps  ex:rx_lisinopril .

  Approach B — Compute from dates in SPARQL:
      FILTER(?startA < ?startB && ?endA > ?startB && ?endA < ?endB)

  SEMANTIC RICHNESS — Approach A wins:
    The OWL-Time assertion is a first-class RDF statement: it can be
    queried, reasoned over, exported, and explained to other agents.
    It survives transformations that might drop date literals.
    Allen relations carry more information than raw dates: "meets" is
    NOT just "endA == startB" — it also implies no overlap and no gap,
    which is a semantic commitment, not just a date arithmetic fact.

  DERIVABILITY — Approach B wins:
    If you have the dates, you CAN derive all Allen relations with FILTER.
    OWL-Time assertions are redundant if you always have both dates AND
    always compute from them. The real win of Approach A is when:
      1. You have partial temporal information (open intervals, fuzzy dates).
      2. You need the relation to be machine-readable without access to dates.
      3. You want to use a reasoner (not SPARQL) to infer further relations
         (e.g., time:before is transitive — the OWL property carries this).

  PRACTICAL RULE:
    Assert OWL-Time Allen relations when they encode domain knowledge
    (e.g., "design MEETS dev" is a planning constraint, not just a fact).
    Use SPARQL date filters for ad-hoc temporal queries on data that
    happens to have date literals (e.g., log analysis).
""")

# Show that time:intervalBefore is declared as transitive in OWL-Time
# and can therefore be used with a transitivity-aware reasoner
print("  OWL-Time and Allen transitivity:")
print("    time:intervalBefore  is transitive  (if A before B and B before C → A before C)")
print("    time:intervalMeets   is NOT transitive")
print("    time:intervalOverlaps is NOT transitive  (but overlaps+contains = overlaps)")
print("    This is why asserting the relations (Approach A) is more powerful")
print("    than pure SPARQL filtering when transitivity matters.\n")


# ── TODO exercises ─────────────────────────────────────────────────────────────
"""
TODO 1: [Software Engineering — Maintenance phase]
  Add a fifth phase to the Scenario 1 release cycle:
      Maintenance: 2024-08-01 → (ongoing / open)
  Assert that QA (or Release) time:intervalMeets Maintenance.
  Write a SPARQL query that retrieves all phases in chronological order
  using their start dates (not the Allen chain). Verify that Maintenance
  appears last with no end date.

TODO 2: [General — Point-in-time query for intervals]
  Write a reusable SPARQL query (parameterised by a ?pointInTime variable)
  that finds ALL time:ProperInterval instances in any graph that:
    - have a start date ≤ ?pointInTime
    - AND either have no end date OR have an end date ≥ ?pointInTime
  Test it on the combined graph from Scenarios 2 and 3 with
  ?pointInTime = "2022-10-15"^^xsd:date.
  Expected: Senior Engineer tenure (Alice), Metformin course, Lisinopril course.

TODO 3: [Conceptual — OWL-Time property vs. SPARQL FILTER]
  You are building a legal document management system. Documents have
  effective_date and expiry_date. You need to answer:
    "Find all pairs of documents whose effective periods overlap."
  (a) Write the query using only SPARQL date FILTERs (no OWL-Time properties).
  (b) Now write it using asserted time:intervalOverlaps triples instead.
  (c) Explain which approach is better for this system and WHY, considering:
      - the volume of documents (millions),
      - the need to share data with external legal systems,
      - the possibility of documents with no expiry (perpetually valid).
"""

# ── SOLUTIONS ──────────────────────────────────────────────────────────────────

# TODO 1 solution
print("=" * 65)
print("TODO 1: Add Maintenance phase and query chronological order")
print("=" * 65)

g1_ext = Graph()
g1_ext.bind("ex", EX)
g1_ext.bind("time", TIME)

# Re-add original phases
add_interval(g1_ext, EX.phase_design,      "2024-01-01", "2024-02-29", "Design")
add_interval(g1_ext, EX.phase_dev,         "2024-02-29", "2024-06-30", "Development")
add_interval(g1_ext, EX.phase_qa,          "2024-06-15", "2024-07-31", "QA")
add_interval(g1_ext, EX.phase_release,     "2024-07-31", "2024-08-01", "Release")
# New: Maintenance phase (open interval)
add_interval(g1_ext, EX.phase_maintenance, "2024-08-01", None,         "Maintenance")

# Allen: Release meets Maintenance
g1_ext.add((EX.phase_release, TIME.intervalMeets, EX.phase_maintenance))

q(g1_ext, """
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
    SELECT ?label ?start ?end WHERE {
        ?phase  a             time:ProperInterval ;
                rdfs:label    ?label ;
                time:hasBeginning ?si .
        ?si time:inXSDDate ?start .
        OPTIONAL { ?phase time:hasEnd ?ei . ?ei time:inXSDDate ?end . }
    }
    ORDER BY ?start
""", "All phases in chronological order (including open Maintenance)")

# TODO 2 solution
print("\n" + "=" * 65)
print("TODO 2: Point-in-time query across all scenarios")
print("=" * 65)

# Merge scenario 2 and 3 into one graph for the cross-domain query
g_combined = Graph()
g_combined.bind("time", TIME)
g_combined.bind("ex", EX)

# Scenario 2: Alice's tenures
add_interval(g_combined, EX.alice_junior, "2018-06-01", "2021-05-31", "Junior Engineer")
add_interval(g_combined, EX.alice_senior, "2021-06-01", "2024-05-31", "Senior Engineer")
add_interval(g_combined, EX.alice_staff,  "2024-06-01", None,         "Staff Engineer")

# Scenario 3: prescriptions
add_interval(g_combined, EX.rx_metformin,  "2022-03-01", "2023-06-30", "Metformin course")
add_interval(g_combined, EX.rx_lisinopril, "2022-09-01", None,         "Lisinopril course")

POINT = "2022-10-15"
q(g_combined, f"""
    PREFIX time: <http://www.w3.org/2006/time#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
    SELECT ?label ?start ?end WHERE {{
        ?iv  a             time:ProperInterval ;
             rdfs:label    ?label ;
             time:hasBeginning ?si .
        ?si time:inXSDDate ?start .
        OPTIONAL {{ ?iv time:hasEnd ?ei . ?ei time:inXSDDate ?end . }}
        FILTER(?start <= "{POINT}"^^xsd:date)
        FILTER(!BOUND(?end) || ?end >= "{POINT}"^^xsd:date)
    }}
    ORDER BY ?start
""", f"All intervals active on {POINT} (point-in-time, combined graph)")

# TODO 3 solution — conceptual
print("\n" + "=" * 65)
print("TODO 3: Conceptual — legal doc system, OWL-Time vs. SPARQL FILTER")
print("=" * 65)
print("""
  (a) SPARQL date FILTER approach:
      SELECT ?docA ?docB WHERE {
          ?docA ex:effectiveDate ?startA ; ex:expiryDate ?endA .
          ?docB ex:effectiveDate ?startB ; ex:expiryDate ?endB .
          FILTER(?docA != ?docB)
          FILTER(?startA < ?endB && ?startB < ?endA)
      }
      For open-ended docs (no expiryDate), add:
          OPTIONAL { ?docA ex:expiryDate ?endA }
          OPTIONAL { ?docB ex:expiryDate ?endB }
          FILTER(?startA < ?startB || !BOUND(?endB))
          ...
      This becomes complex quickly.

  (b) OWL-Time approach:
      Pre-compute or assert:
          ?docA time:intervalOverlaps ?docB .
      Query:
          SELECT ?docA ?docB WHERE {
              ?docA time:intervalOverlaps ?docB .
          }
      Simple, readable, shareable.

  (c) Analysis for the legal system:

    Volume (millions of docs):
      Pre-computing pairwise time:intervalOverlaps for millions of docs is
      O(n²) in the worst case — impractical to assert for every pair.
      SPARQL date FILTERs scale better for bulk queries because they can
      use index scans on date literals rather than a materialised pairs table.
      VERDICT for volume: Approach A (SPARQL FILTER) at query time.

    External sharing:
      If you export the data to external legal systems (courts, regulators),
      OWL-Time assertions are self-explanatory semantic triples — no need
      for the recipient to know your date schema. A triple that says
      "ContractA intervalOverlaps ContractB" is universally interpretable.
      VERDICT for sharing: Approach B (OWL-Time assertions) for key relationships.

    Perpetually valid documents (no expiry):
      SPARQL FILTER breaks: FILTER(?startA < ?endB) fails when ?endB is
      unbound. You need OPTIONAL + extra FILTER branches, which are fragile.
      OWL-Time handles it naturally: an open time:ProperInterval (no
      time:hasEnd) is still a valid interval, and time:intervalOverlaps
      can be asserted regardless of whether the end is known.
      VERDICT for open intervals: Approach B (OWL-Time).

    RECOMMENDED HYBRID:
      Use SPARQL FILTER for ad-hoc bulk analytics (find all current overlaps).
      Use pre-asserted OWL-Time relations for HIGH-VALUE pairs that must be
      permanently recorded and shared (e.g., "this contract legally overlaps
      that regulation — recorded at time of legal review"). The annotation
      survives even if the underlying date literals change.
""")
