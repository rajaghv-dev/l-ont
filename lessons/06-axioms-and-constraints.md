# 06 — Axioms and Constraints

## Core idea
An **axiom** is a logical statement that is *always true* in your domain — a rule the world must obey.  
A **constraint** is a rule that data must satisfy — a rule the *model* must obey.

They sound the same but are subtly different:
- An axiom adds *inference* — a reasoner can derive new facts from it.
- A constraint adds *validation* — a system checks whether data violates it.

OWL is primarily an axiom language. SHACL (Shapes Constraint Language) is the constraint language. Real knowledge graphs need both.

---

## Intuition pump
A physics textbook says "energy is conserved" — that's an axiom. It lets you infer unknown quantities from known ones. A bank's compliance system says "no single transaction over $10 000 without reporting" — that's a constraint. It doesn't infer anything; it raises an alarm when violated.

---

## Formal view

**Common OWL axiom types:**

| Axiom | Notation | Meaning |
|---|---|---|
| SubClass | `A ⊆ B` | Every A is a B |
| Equivalent class | `A ≡ B` | A and B have the same members |
| Disjoint classes | `A ∩ B = ∅` | Nothing is both A and B |
| All values from | `∀p.C` | All values of property p are from class C |
| Some values from | `∃p.C` | At least one value of property p is from class C |
| Cardinality | `=n p` | Exactly n values of property p |
| HasValue | `p hasValue v` | Property p has this specific value |

**Example — defining a Parent:**
```turtle
:Parent  owl:equivalentClass  [
    a  owl:Restriction ;
    owl:onProperty  :hasChild ;
    owl:someValuesFrom  :Person
] .
```
This says: "X is a Parent if and only if X has at least one child who is a Person." Any individual satisfying this condition is *automatically* classified as a Parent by a reasoner — without being explicitly typed.

**SHACL constraint (validation, not inference):**
```turtle
:PersonShape  a  sh:NodeShape ;
    sh:targetClass  :Person ;
    sh:property [
        sh:path  :age ;
        sh:minInclusive  0 ;
        sh:maxInclusive  150 ;
        sh:datatype  xsd:integer ;
    ] .
```
This validates that every Person's age is an integer between 0 and 150. A SHACL processor reports violations; it doesn't infer anything.

---

## Cross-domain

**Pharmacology (DrugBank ontology)** — Axioms encode drug interaction rules: "Any compound that inhibits CYP3A4 AND is co-administered with a CYP3A4-substrate drug *has potential for interaction*." This is an inference axiom — the system derives interaction alerts automatically as new drugs are added, without manually cataloguing every pair.

**Financial regulation (FIBO)** — The Financial Industry Business Ontology uses SHACL constraints to validate regulatory reports. A constraint might say: "Every SystemicallyImportantBank must have exactly one ReportingLegalEntityIdentifier." Reports that fail validation are flagged before submission to regulators.

---

## Practice

**Exercise:** You are modelling a rental property platform.

1. Write three axioms (in plain English, then in pseudo-OWL):
   - One that enables inference (defines a class by necessary and sufficient conditions)
   - One that creates a subclass relationship
   - One that asserts disjointness

2. Write two SHACL-style constraints (plain English):
   - One property constraint (type/range)
   - One cardinality constraint

<details>
<summary>Sample answer</summary>

**Axioms:**

1. *Inference axiom (equivalent class):*  
   "X is a VerifiedProperty if and only if X has a verified address AND X has at least one photo AND X has a price per night."
   ```turtle
   :VerifiedProperty  owl:equivalentClass  [
       owl:intersectionOf (
           [ owl:onProperty :hasVerifiedAddress ; owl:hasValue true ]
           [ owl:onProperty :hasPhoto ; owl:minCardinality 1 ]
           [ owl:onProperty :pricePerNight ; owl:minCardinality 1 ]
       )
   ] .
   ```

2. *SubClass:*  
   `LuxuryProperty subClassOf VerifiedProperty` — every luxury listing must first be verified.

3. *Disjoint:*  
   `SharedRoom` and `EntireProperty` are disjoint — a listing cannot be both.

**SHACL constraints:**

1. *Property constraint:* `pricePerNight` must be a positive decimal (xsd:decimal, minExclusive 0).

2. *Cardinality constraint:* Each Property must have exactly one `hostOf` relation pointing to a Host individual (no orphan listings, no listings with two hosts).

</details>

---

## Think deeper

**Critical:** OWL's Open World Assumption means an axiom violation doesn't automatically raise an error — the reasoner may instead silently infer something unexpected ("satisfiability" is preserved by adding new classes). How do you set up a workflow that catches logical inconsistencies before they corrupt a production knowledge graph?

**Creative:** Design an "axiom budget" for a domain ontology. The idea: each axiom costs computation time at inference; too many axioms → the graph becomes unqueryable. How would you prioritise which axioms to include? What metrics would guide the decision?

**Systems:** SHACL constraints and OWL axioms serve different masters — data engineers want constraints, knowledge engineers want axioms. When these two communities share a single ontology, whose rules take precedence when they conflict? Design a governance process.
