# 12 — Temporal Ontologies

## Core idea

A plain OWL triple asserts something *eternally*: `alice :hasCEORole :AcmeCorp` is true forever once stated. But the real world is full of facts that are only true during a window of time — Alice was CEO from 2010 to 2015, then she wasn't.

**Temporal ontologies** add a time dimension to facts. Two philosophical positions frame the choice:

- **Endurantism (3D view):** An entity exists wholly at each moment it exists. Time is external context. A person is the *same* person at 20 and at 60; properties like `isCEO` change but the entity persists unchanged through time.
- **Perdurantism (4D view):** An entity is extended through time just as it is extended through space. Alice-as-CEO-2010-2015 is a distinct *temporal part* (time-slice) of Alice. The full Alice spans from birth to death; we reason about slices of her.

Neither view is universally correct — the choice shapes how you model change, identity, and versioning.

---

## Intuition pump

Think of a video versus a photograph. A photograph is endurantist: it captures an entity at a moment. A video is perdurantist: the entity is the *whole film strip*, and any frame is a slice. When you ask "what was Alice's title in 2012?", you are either (a) looking up a time-indexed property on the same Alice object, or (b) pulling frame 2012 from Alice's life-film and reading the title off that slice. Both work; they just carve reality differently.

---

## Formal view

### OWL-Time vocabulary

The W3C OWL-Time ontology (`time:`) provides building blocks:

```turtle
@prefix time: <http://www.w3.org/2006/time#> .

# An interval with explicit boundaries
:ceoTenure a time:Interval ;
    time:hasBeginning [ a time:Instant ; time:inXSDDate "2010-01-01"^^xsd:date ] ;
    time:hasEnd       [ a time:Instant ; time:inXSDDate "2015-06-30"^^xsd:date ] .
```

Core classes: `time:Interval`, `time:Instant`, `time:Duration`, `time:TemporalEntity`.  
Core properties: `time:before`, `time:after`, `time:hasBeginning`, `time:hasEnd`, `time:inside`.

### Allen's 13 interval relations

James Allen (1983) enumerated every possible relationship between two intervals A and B:

| Relation    | Meaning                        | Inverse        |
|-------------|--------------------------------|----------------|
| before      | A ends before B starts         | after          |
| meets       | A ends exactly when B starts   | metBy          |
| overlaps    | A starts before B starts, ends inside B | overlappedBy |
| starts      | A and B start together, A ends first | startedBy  |
| during      | A is strictly inside B         | contains       |
| finishes    | A and B end together, A starts later | finishedBy |
| equals      | identical start and end        | equals         |

These 13 (7 + 6 inverses, with `equals` being its own inverse) are mutually exclusive and exhaustive for convex intervals.

### Fluents / time-slice pattern (4D)

Instead of time-indexing a property, you create a *time-indexed individual* (a fluent or time-slice):

```turtle
:alice-ceo-slice a :CEORole ;        # a temporal part of Alice
    :ofPerson   :alice ;
    :atOrg      :acmeCorp ;
    :duringInterval :ceoTenure .
```

This sidesteps OWL's inability to annotate triples directly. The "context individual" carries both the relational fact and the temporal extent.

---

## Cross-domain

**HR — employee role transitions:** An employee may move from part-time to full-time to manager. Each role is a separate interval. Using `time:meets`, you can assert that the full-time interval *meets* the manager interval (no gap, no overlap — a clean handover). Querying "who was a manager during 2023?" becomes a range query over `time:Interval` boundaries rather than a scan of every triple.

**Medicine — prescription periods and contraindication windows:** Metformin prescribed 2022-03 to 2023-06 *overlaps* with Lisinopril starting 2022-09 (Allen: `overlaps`). A clinical decision support system can fire a contraindication rule only when two drug-interval individuals satisfy `time:intervalOverlaps`. Without temporal structure, the rule engine would need freeform date arithmetic on raw literals.

---

## Practice

**Exercise:** Model the following scenario using OWL-Time triples in Turtle:

> "Metformin was prescribed to Patient-42 from 2022-03 to 2023-06. Lisinopril was prescribed to the same patient starting 2022-09 (still active). The two prescriptions overlap."

Assert: both prescription intervals, a `time:intervalOverlaps` relation between them, and the patient link.

<details>
<summary>Sample answer</summary>

```turtle
@prefix : <http://example.org/rx#> .
@prefix time: <http://www.w3.org/2006/time#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

# Prescription individuals (fluent / time-slice pattern)
:rx-metformin a :Prescription ;
    :prescribedTo :patient-42 ;
    :drug         :Metformin ;
    :duringInterval :iv-metformin .

:rx-lisinopril a :Prescription ;
    :prescribedTo :patient-42 ;
    :drug         :Lisinopril ;
    :duringInterval :iv-lisinopril .

# Intervals
:iv-metformin a time:Interval ;
    time:hasBeginning [ a time:Instant ;
        time:inXSDgYearMonth "2022-03"^^xsd:gYearMonth ] ;
    time:hasEnd       [ a time:Instant ;
        time:inXSDgYearMonth "2023-06"^^xsd:gYearMonth ] .

:iv-lisinopril a time:Interval ;
    time:hasBeginning [ a time:Instant ;
        time:inXSDgYearMonth "2022-09"^^xsd:gYearMonth ] .
    # no hasEnd — still active

# Allen relation
:iv-metformin time:intervalOverlaps :iv-lisinopril .
```

`time:intervalOverlaps` encodes the Allen *overlaps* relation: Metformin's interval starts first and ends inside Lisinopril's interval.

</details>

---

## Think deeper

**Critical:** Why can't you just add a `validFrom` and `validTo` datatype property to every triple? What breaks when you query, reason, or federate across graphs that use this approach inconsistently?

**Creative:** Design a 4D time-slice model for a version-controlled software library — where each release is a temporal part. How would you represent a security patch that applies retroactively to multiple older versions?

**Systems:** Temporal triples multiply the size of a knowledge graph rapidly. How do temporal ontologies interact with SPARQL query performance, and what indexing or partitioning strategies help?
