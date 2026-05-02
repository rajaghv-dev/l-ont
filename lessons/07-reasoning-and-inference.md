# 07 — Reasoning and Inference

## Core idea
**Reasoning** is the process of deriving new facts that are *logically entailed* by the axioms and data you already have — without anyone writing those facts explicitly.

This is the payoff of all the formal machinery in earlier lessons: once you have a consistent, axiom-rich ontology, a *reasoner* (also called an *inference engine* or *classifier*) can:

1. **Check consistency** — does the ontology contradict itself?
2. **Classify** — automatically place individuals and classes in the right hierarchy positions
3. **Complete** — infer missing facts (Alice is a Parent because she has a child)
4. **Explain** — trace *why* a conclusion was derived (which axioms fired)

---

## Intuition pump
You know: "All birds have wings." You observe: "Tweety is a bird." You didn't need someone to tell you "Tweety has wings" — you derived it. That's a syllogism, the oldest form of inference. Reasoners do this at scale, across millions of facts and thousands of axioms, in milliseconds.

---

## Formal view

**Description Logic (DL)** is the formal logic underlying OWL. OWL DL corresponds to the DL called SROIQ(D).

Key reasoning services:
- **Satisfiability** — can a class have any members? (If not, it's unsatisfiable — usually a bug.)
- **Subsumption** — is class A a subclass of class B? (Enables auto-classification.)
- **Instance checking** — is individual i a member of class C?
- **Conjunctive query answering** — what individuals satisfy a complex pattern?

**Reasoners:** Pellet, HermiT, FaCT++, ELK (for large biomedical ontologies — trades completeness for speed).

**Reasoning profiles** (OWL 2 sub-languages — choose based on your scale/expressivity tradeoff):

| Profile | Expressivity | Scale | Use case |
|---|---|---|---|
| OWL 2 Full | Maximum | Low | Research ontologies |
| OWL 2 DL | High | Medium | Most enterprise ontologies |
| OWL 2 EL | Medium | Very high | Biomedical (SNOMED, GO) |
| OWL 2 QL | Medium | Very high | Large databases, SPARQL |
| OWL 2 RL | Medium | High | Rule-based systems |

**SPARQL reasoning example:**
```sparql
SELECT ?person WHERE {
    ?person rdf:type :Parent .
}
```
Without inference: returns only explicitly typed Parents.  
With inference: also returns anyone with a child (because the equivalentClass axiom lets the reasoner infer Parent-hood).

---

## Cross-domain

**Drug interaction detection (FDA)** — The FDA's drug ontology uses reasoners to detect interaction risks automatically. When a new drug is added with its molecular properties, the reasoner classifies it under relevant interaction classes and fires alerts — no human needs to manually check every existing drug against every new one. The inference is *proactive*, not reactive.

**IT configuration management (ITSM)** — A configuration management ontology represents all servers, services, and their dependencies. A reasoner infers the *blast radius* of a failing server: because `ServiceX dependsOn ServerA` and `ApplicationY dependsOn ServiceX`, a transitive inference chain shows that ApplicationY will be affected — without a human tracing the chain manually. On-call engineers see the derived impact list automatically.

---

## Practice

**Exercise:** Given this small ontology:

```
Classes: Person, Parent, GrandParent, LegalGuardian
Properties: hasChild (transitive: no), isGuardianOf
Axioms:
  - Parent ≡ Person ∧ ∃hasChild.Person
  - GrandParent ≡ Person ∧ ∃hasChild.Parent
  - LegalGuardian ≡ Person ∧ ∃isGuardianOf.Person

Individuals:
  - Alice hasChild Bob
  - Bob hasChild Carol
```

1. What can a reasoner infer about Alice, Bob, and Carol's types?
2. Is Alice a GrandParent? Show the inference chain.
3. Add one individual and one assertion that would make the ontology *inconsistent* — and explain why.

<details>
<summary>Sample answer</summary>

**Inferred types:**
- Bob is a Person (stated) → Bob has a child (Carol) → Bob is a **Parent** (by equivalentClass axiom)
- Alice is a Person (stated) → Alice has a child (Bob) → Alice is a **Parent**
- Alice has a child (Bob) who is a Parent → Alice is a **GrandParent** (by equivalentClass axiom)
- Carol: typed as Person (domain of hasChild), no further inference without more data

**GrandParent inference chain:**
1. `Bob hasChild Carol` + `Carol a Person` → `Bob a Parent` (Parent ≡ ∃hasChild.Person)
2. `Alice hasChild Bob` + `Bob a Parent` → `Alice a GrandParent` (GrandParent ≡ ∃hasChild.Parent)

**Making it inconsistent:** Add `Person` and `LegalGuardian` as disjoint classes (`owl:disjointWith`), then assert `:David a LegalGuardian ; isGuardianOf :Carol`. Since `LegalGuardian ≡ Person ∧ …`, David would have to be both a Person and not a Person simultaneously → contradiction → the ontology is unsatisfiable.

</details>

---

## Think deeper

**Critical:** Reasoners are sound (they only derive true conclusions) but may not be complete (they may miss some entailments depending on the profile). ELK is incomplete for full OWL DL to gain speed. In a medical ontology, an incomplete reasoner might miss a diagnosis. How do you communicate this risk to clinicians who trust the system?

**Creative:** Abductive reasoning (inferring the *best explanation* for observations) is not part of standard OWL reasoning. Design a workflow that combines OWL deductive inference with a probabilistic layer (e.g., a Bayesian model) to support abductive conclusions. What are the failure modes?

**Systems:** Reasoning over a large ontology (SNOMED: 350 000 classes) can take minutes. In a real-time clinical system, you can't wait. Design a caching and pre-computation strategy so that the most common inference queries are answered in milliseconds while the full reasoner runs in the background.
