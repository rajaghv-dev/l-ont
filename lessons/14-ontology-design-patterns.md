# 14 — Ontology Design Patterns

## Core idea

Every large ontology project rediscovers the same dozen modelling problems: how do you attach a context to a relationship? How do you say a person *plays a role* without claiming they permanently *are* that role? How do you model a collection whose members change?

**Ontology Design Patterns (ODPs)** are reusable, tested solutions to these recurring problems — documented as small, self-contained ontology fragments with a name, a problem statement, and a solution. They serve the same function as software design patterns: not code you copy, but *shapes of thought* you recognise and apply.

The key discipline ODPs enforce: separating what something *is* from what *role it plays* in a context.

---

## Intuition pump

A software architect knows: "when multiple objects need to react to state changes in one object, use Observer." They don't redesign that solution from scratch each time. An ontology engineer knows: "when a relationship needs extra context — a time, a confidence, a quantity — wrap it in a Situation node." Patterns are vocabulary that lets practitioners communicate solutions in a word rather than a diagram.

---

## Formal view

### ODP taxonomy

| Category             | What it addresses                                      | Examples |
|----------------------|--------------------------------------------------------|----------|
| **Content patterns** | Domain-level modelling problems                        | AgentRole, TimeIndexedSituation, PartWhole, CollectionEntity, Parameter |
| **Structural patterns** | OWL language-level constructs                       | N-ary relation, Value partition, Normalisation |
| **Reasoning patterns** | Inference shortcuts or classification targets        | Closure axiom, Covering axiom |
| **Presentation patterns** | Naming, labelling, annotation conventions          | Explicit typing, Label everything |

### The Situation pattern (in detail)

OWL properties are binary. "Alice holds 100 shares of AAPL at price $150 on 2024-01-01" has five participants — this cannot be expressed as a single triple. The **Situation** (or *n-ary relation*) pattern wraps the entire event in an individual:

```turtle
:holding-001 a :PositionSituation ;
    :holder    :alice ;
    :asset     :AAPL ;
    :quantity  100 ;
    :priceUSD  150.0 ;
    :asOfDate  "2024-01-01"^^xsd:date .
```

The situation individual is the anchor; binary properties hang off it. Reasoning can now classify, query, and constrain the situation as a first-class entity.

### The AgentRole pattern

An agent plays a role *in a context* — the role is not a permanent property of the agent. The pattern separates three things:

```
Agent ──plays──► Role ──in──► Context
```

In OWL/Turtle:

```turtle
:dr-smith-role a :SurgeonOnCall ;           # the role instance
    :playedBy      :dr-smith ;               # the agent
    :roleContext   :city-hospital ;          # the context
    :duringInterval :iv-oncall-june-2024 .  # temporal extent (compose with OWL-Time)
```

This lets you ask: "who *currently* plays SurgeonOnCall at City Hospital?" without asserting `:dr-smith a :SurgeonOnCall` forever. The agent and the role remain decoupled — Dr. Smith retires; the role continues with another filler.

### PartWhole and CollectionEntity

- **PartWhole** captures mereological structure: `hasPart`, `partOf`, transitivity, and whether the whole can exist without the part (essential vs. contingent parts).
- **CollectionEntity** models groups whose identity is independent of their current membership (a committee, a playlist, a species population). Collections are *not* OWL classes — they are individuals with members.

---

## Cross-domain

**Finance — Position pattern:** "Alice holds 100 shares of AAPL at $150 as of 2024-01-01" is a textbook Situation. Without the pattern, you either lose the price and date (reductive triple), or you invent ad hoc properties that aren't reusable. With the Position pattern as a documented ODP, every system modelling financial holdings speaks the same structural language — enabling cross-portfolio risk aggregation without schema negotiation.

**OS/Linux — AgentRole for kernel threads:** A `kworker` thread plays the role of `BulkIOHandler` in kernel 6.4 when the IO scheduler assigns it. The thread *is not permanently* a BulkIOHandler — it plays that role during a scheduling window, in the context of a specific kernel version and workload. AgentRole cleanly models this: the thread is the agent, BulkIOHandler is the role, the kernel scheduler context is the context. This enables provenance reasoning: "which thread played which role during the incident window?"

---

## Practice

**Exercise:** Apply the AgentRole pattern to model the following in Turtle:

> "Dr. Smith plays the role of SurgeonOnCall at City Hospital from 2024-06-01 to 2024-06-07."

Define the role individual, agent link, context link, and temporal interval. Use OWL-Time for the interval.

<details>
<summary>Sample answer</summary>

```turtle
@prefix :     <http://example.org/hospital#> .
@prefix time: <http://www.w3.org/2006/time#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

# Role instance
:role-drsmith-oncall-june2024 a :SurgeonOnCall ;
    :playedBy        :dr-smith ;
    :roleContext     :city-hospital ;
    :duringInterval  :iv-oncall-june2024 .

# Agent
:dr-smith a :Physician ;
    :name "Dr. Smith" .

# Context
:city-hospital a :Hospital ;
    :name "City Hospital" .

# Temporal interval (OWL-Time)
:iv-oncall-june2024 a time:Interval ;
    time:hasBeginning [ a time:Instant ;
        time:inXSDDate "2024-06-01"^^xsd:date ] ;
    time:hasEnd       [ a time:Instant ;
        time:inXSDDate "2024-06-07"^^xsd:date ] .
```

Note what is *not* asserted: `:dr-smith a :SurgeonOnCall`. The role is scoped to the interval and context — a different physician can fill the same role in the next week without any retraction of facts about Dr. Smith.

</details>

---

## Think deeper

**Critical:** Patterns add indirection — an AgentRole triple requires three nodes and four properties where one triple could have sufficed. When does applying a pattern *over-engineer* a model, and what signals tell you a simpler direct triple is correct?

**Creative:** Invent a new ODP for event sourcing and audit trails — the pattern should let you record not just what is currently true, but every assertion, who made it, and when it was retracted. What are the three or four core classes and properties in your pattern?

**Systems:** ODPs are typically imported as small ontology modules. How do pattern imports interact with OWL ontology modularity, `owl:imports` closure, and the risk of version conflicts when two domain ontologies import different versions of the same pattern?
