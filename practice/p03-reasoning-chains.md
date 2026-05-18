# Practice 03 — Trace Reasoning Chains

**Covers:** Lessons 06–07 (axioms, reasoning, inference)

**Time estimate:** 30 minutes

---

## The setup

You have an ontology for a social network. Work through each scenario manually — simulate what a reasoner would do, step by step.

```turtle
# Classes
:Person      a  owl:Class .
:User        a  owl:Class ;  rdfs:subClassOf  :Person .
:Influencer  a  owl:Class .   # defined by axiom below
:MinorUser   a  owl:Class .   # defined by axiom below

# Axioms
:Influencer  owl:equivalentClass  [
    owl:intersectionOf (
        :User
        [ owl:onProperty :hasFollower ; owl:minCardinality 10000 ]
    )
] .

:MinorUser  owl:equivalentClass  [
    owl:intersectionOf (
        :User
        [ owl:onProperty :age ; owl:maxInclusive 17 ]
    )
] .

:User        owl:disjointWith  owl:Nothing .   # (Users exist)
:Influencer  owl:disjointWith  :MinorUser .   # Influencers cannot be minors

# Properties
:hasFollower  a  owl:ObjectProperty .
:age          a  owl:DatatypeProperty ;  rdfs:range  xsd:integer .
:follows      a  owl:ObjectProperty ;  owl:inverseOf  :hasFollower .

# Individuals
:Alex  a  :User ;  :age  25 ;  :hasFollower  :u1, :u2 .   # 2 followers
:Sam   a  :User ;  :age  16 .
:Jordan  a  :User .  # 10001 follows Jordan (see below)
```

A batch job asserts: `:u1` through `:u10001` all `:follows :Jordan`.

---

## Scenarios

### Scenario A — Classification
After the batch job runs, what type(s) will a reasoner infer for `:Jordan`? Show the inference chain.

### Scenario B — Consistency check
A new user, `:Casey`, is asserted as:
```turtle
:Casey  a  :User ;  :age  15 .
```
Then the batch job asserts that 15 000 accounts follow Casey.  
Will the ontology remain consistent? Why or why not?

### Scenario C — Inverse property inference
`:Alex :hasFollower :Sam` is asserted.  
What can be inferred about `:Sam` from the `owl:inverseOf` declaration?

### Scenario D — Open World trap
A query asks: `SELECT ?influencer WHERE { ?influencer a :Influencer }`.  
Before the batch job runs, `:Jordan` is not returned. Does this mean Jordan is *not* an influencer? Justify your answer.

---

<details>
<summary>Solutions</summary>

**Scenario A:**
1. 10 001 accounts follow Jordan → `:Jordan :hasFollower` count ≥ 10 000
2. Jordan is a `:User` (stated)
3. Equivalence axiom: `Influencer ≡ User ∧ hasFollower ≥ 10000`
4. Jordan satisfies both conditions → reasoner infers `:Jordan a :Influencer`

**Scenario B:**
Inconsistent. Casey is 15 → satisfies MinorUser conditions → inferred as MinorUser. Casey has 15 000 followers and is a User → satisfies Influencer conditions → inferred as Influencer. But `Influencer owl:disjointWith MinorUser`. Casey cannot be both → **contradiction**. The ontology becomes unsatisfiable for Casey. A reasoner would flag this as an inconsistency.

**Scenario C:**
`follows owl:inverseOf hasFollower`. `:Alex :hasFollower :Sam` → by inverse property, `:Sam :follows :Alex` is inferred automatically. No explicit assertion needed.

**Scenario D:**
No — Open World Assumption. The query returns no results because no one has been *explicitly* typed as Influencer yet, and the reasoner hasn't had a chance to run (or materialization hasn't occurred). But this is absence of information, not proof of absence. Jordan may well be an Influencer — we just haven't computed it yet. This is the OWA trap: a query returning 0 results is not the same as "nothing exists."

</details>

---

## Extension challenge

Design a scenario where:
1. The same individual is simultaneously inferred to be a member of two disjoint classes
2. The inference chain has at least 3 steps
3. The bug is introduced by a *property domain axiom*, not a direct type assertion

Write the ontology snippet and the inference chain that leads to the contradiction.

---

## Solution

### Scenario A — Classification

**Question:** After the batch job runs, what type(s) will a reasoner infer for `:Jordan`?

```
Step 1: (:u1 :follows :Jordan), (:u2 :follows :Jordan), ..., (:u10001 :follows :Jordan)
        + [:follows owl:inverseOf :hasFollower]
        → :Jordan :hasFollower :u1, :u2, ..., :u10001
          (10 001 distinct hasFollower values asserted)

Step 2: :Jordan :hasFollower {10 001 individuals}
        + [cardinality counting: 10 001 ≥ 10 000]
        → :Jordan satisfies [owl:onProperty :hasFollower; owl:minCardinality 10000]

Step 3: :Jordan a :User  (stated directly)
        + :Jordan satisfies minCardinality 10000 on :hasFollower  (from Step 2)
        + [:Influencer owl:equivalentClass (:User AND hasFollower ≥ 10000)]
        → :Jordan a :Influencer

Step 4: :User rdfs:subClassOf :Person
        + :Jordan a :User  (stated)
        → :Jordan a :Person
```

**Conclusion:** The reasoner infers `:Jordan a :Influencer` and `:Jordan a :Person` (in addition to the stated `:User`).

**Principle at play — Equivalent-class (necessary AND sufficient conditions).**
`owl:equivalentClass` works in both directions: anything satisfying the right-hand conditions is automatically classified into the named class. This is OWL's "defined class" pattern. Without `equivalentClass` (if only `rdfs:subClassOf` were used) the inference would not fire — the reasoner would need an explicit `a :Influencer` assertion.

---

### Scenario B — Consistency check

**Question:** After `:Casey a :User; :age 15` and 15 000 follows, is the ontology consistent?

```
Step 1: :Casey a :User  (stated)
        + :Casey :age 15  (stated)
        + 15 ≤ 17
        + [:MinorUser owl:equivalentClass (:User AND age ≤ 17)]
        → :Casey a :MinorUser

Step 2: :Casey a :User  (stated)
        + :Casey :hasFollower {15 000 individuals}  (batch job)
        + 15 000 ≥ 10 000
        + [:Influencer owl:equivalentClass (:User AND hasFollower ≥ 10000)]
        → :Casey a :Influencer

Step 3: :Casey a :MinorUser  (Step 1)
        + :Casey a :Influencer  (Step 2)
        + [:Influencer owl:disjointWith :MinorUser]
        → CONTRADICTION — Casey is a member of two disjoint classes simultaneously
```

**Conclusion:** The ontology becomes **inconsistent** (unsatisfiable for `:Casey`). An OWL reasoner (e.g., HermiT, Pellet) will report a consistency violation and flag `:Casey` as `:owl:Nothing`.

**Principle at play — Disjointness + equivalent-class interaction.**
`owl:disjointWith` says the class extensions cannot overlap. Because both `Influencer` and `MinorUser` use `owl:equivalentClass` (sufficient conditions), the reasoner is *forced* to classify Casey into both — and then immediately detect the contradiction with the disjointness axiom. This is not a "maybe" — the reasoner has no choice but to derive both memberships and report unsatisfiability.

---

### Scenario C — Inverse property inference

**Question:** `:Alex :hasFollower :Sam` is asserted. What can be inferred about `:Sam`?

```
Step 1: :Alex :hasFollower :Sam  (asserted)
        + [:follows owl:inverseOf :hasFollower]
        → :Sam :follows :Alex

Step 2: :follows a owl:ObjectProperty  (stated)
        + :Sam :follows :Alex  (Step 1)
        → the triple (:Sam, :follows, :Alex) is entailed in the graph;
          no explicit assertion needed
```

**Conclusion:** The reasoner automatically infers `:Sam :follows :Alex`. The triple is entailed — a SPARQL query for `?x :follows :Alex` will return `:Sam` even though the triple was never written in the source data.

**Principle at play — owl:inverseOf symmetry.**
`owl:inverseOf` is a bidirectional declaration. Whenever a triple `(A P B)` exists, the reasoner immediately generates `(B P_inv A)`. This works in both directions: asserting either form entails the other. It is one of the simplest OWL property characteristics to reason with, and it illustrates how explicit structural knowledge (declaring the inverse relationship once in the schema) removes the need to duplicate data at the instance level.

---

### Scenario D — Open World trap

**Question:** Before the batch job runs, the SPARQL query returns no results for `:Jordan`. Does that mean Jordan is *not* an influencer?

```
Step 1: Query returns no rows WHERE { ?x a :Influencer }
        → Under CWA (Closed World Assumption): "no known influencers exist"
          Under OWA (Open World Assumption): "no influencer has been asserted or inferred yet"

Step 2: :Jordan a :User  (stated)
        + no :follows triples for Jordan yet  (batch job not run)
        + [:Influencer owl:equivalentClass (:User AND hasFollower ≥ 10000)]
        → Jordan has not yet been classified as Influencer because the
          follower count is unknown, not because it is known to be < 10000

Step 3: OWA rule: absence of a triple ≠ negation of that triple
        → The ontology says nothing about Jordan's follower count before the batch job.
          "Unknown" is not the same as "false."
```

**Conclusion:** No — the empty query result does not mean Jordan is not an influencer. It means the reasoner has not yet been given enough information to classify Jordan. Once the batch job asserts the 10 001 follows triples, the classification fires immediately.

**Principle at play — Open World Assumption (OWA).**
OWL operates under OWA: anything not stated or derived is *unknown*, not false. This is the opposite of databases (which use CWA: what is not in the table is assumed not to exist). In OWL, a query returning zero results is evidence of missing data, not evidence of non-membership. The OWA trap is one of the most common mistakes when moving from SQL/relational thinking to ontology reasoning.

---

### Extension Challenge — Domain-Axiom Contradiction

**Goal:** Force one individual into two disjoint classes using a property *domain* axiom, with at least 3 inference steps.

**Ontology snippet:**

```turtle
# Classes (reusing the social network ontology base)
:VerifiedAccount  a  owl:Class .   # e.g., journalist, public figure — verified by platform
:AutomatedBot     a  owl:Class .   # non-human automated account

:VerifiedAccount  owl:disjointWith  :AutomatedBot .

# Property with a domain axiom — the key trap
:publishesBreakingNews  a  owl:ObjectProperty ;
    rdfs:domain  :VerifiedAccount .    # ← domain axiom: anyone who publishes breaking news
                                        #   is inferred to be a VerifiedAccount

:isControlledBy  a  owl:ObjectProperty ;
    rdfs:domain  :AutomatedBot .       # ← domain axiom: anyone that is "controlled by"
                                        #   something is inferred to be an AutomatedBot

# Individual — no explicit type stated
:NewsBot  :publishesBreakingNews  :Story42 .   # only property use, no 'a' assertion
:NewsBot  :isControlledBy         :ScriptX .   # only property use, no 'a' assertion
```

**Inference chain:**

```
Step 1: :NewsBot :publishesBreakingNews :Story42  (asserted — no type given)
        + [:publishesBreakingNews rdfs:domain :VerifiedAccount]
        → :NewsBot a :VerifiedAccount
          (rdfs:domain fires: subject of a triple using this property
           must belong to the property's domain class)

Step 2: :NewsBot :isControlledBy :ScriptX  (asserted — no type given)
        + [:isControlledBy rdfs:domain :AutomatedBot]
        → :NewsBot a :AutomatedBot
          (same domain-axiom mechanism fires on the second property)

Step 3: :NewsBot a :VerifiedAccount  (Step 1)
        + :NewsBot a :AutomatedBot   (Step 2)
        + [:VerifiedAccount owl:disjointWith :AutomatedBot]
        → CONTRADICTION — NewsBot is simultaneously VerifiedAccount and AutomatedBot,
          which the disjointness axiom forbids → ontology inconsistent
```

**Why the domain axiom is the bug:**
The modeller intended `rdfs:domain` as documentation ("this property is *about* verified accounts"), but OWL treats domain as a *class inference trigger*. Any individual that appears as the subject of `:publishesBreakingNews` is *automatically typed* as `:VerifiedAccount` — regardless of whether the modeller intended that. Combining two such domain axioms that pull toward disjoint classes creates an inescapable contradiction. The fix is either to remove one domain axiom, merge the two classes, or remove the disjointness — but all three choices require a deliberate modelling decision.
