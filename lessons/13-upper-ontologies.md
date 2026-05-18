# 13 — Upper Ontologies

## Core idea

Every domain ontology makes implicit assumptions about what kind of thing an "entity" is, whether an "event" is different from an "object", and what "property" means. When two domain ontologies need to be merged — say, a clinical ontology and a pharmaceutical ontology — those hidden assumptions collide.

An **upper ontology** (also called a *foundational ontology*) is a domain-neutral layer that defines the most general categories of existence. Everything in a domain ontology is rooted into these categories. With a shared upper layer, two ontologies can be merged by mapping each to the same root concepts.

The core tension: upper ontologies are philosophically contested. Different schools of metaphysics produce genuinely incompatible upper layers — so choosing one is a commitment, not a neutral act.

---

## Intuition pump

Imagine you are connecting two country's legal systems. Each has its own constitution, but beneath both is a shared human rights framework they both ratified. That framework is the "upper ontology." Without it, "rights" in one system and "rights" in the other may mean subtly different things and can't be reconciled. The upper ontology is the ratified treaty that makes interoperability possible.

---

## Formal view

### BFO — Basic Formal Ontology

BFO (Arp, Smith & Spear) is built on a single, fundamental split:

- **Continuant** — entities that persist through time while potentially changing. They exist *at* times.
  - *Independent continuant*: exists on its own (person, cell, organ).
  - *Specifically dependent continuant*: depends on exactly one bearer (a headache depends on this particular head; a smile depends on this face). Includes qualities, dispositions, functions, roles.
  - *Generically dependent continuant*: depends on some bearer but is copyable (a software specification, a gene sequence — the information, not the substrate).
- **Occurrent** — entities that unfold through time. They *occupy* temporal regions.
  - Processes, process boundaries, temporal regions, spatiotemporal regions.

```
Entity
├── Continuant
│   ├── Independent Continuant   (material entity, object aggregate, fiat object part)
│   └── Dependent Continuant
│       ├── Specifically Dependent (quality, disposition, function, role)
│       └── Generically Dependent  (information artifact)
└── Occurrent
    ├── Process
    ├── Process Boundary
    └── Temporal Region
```

### DOLCE — Descriptive Ontology for Linguistic and Cognitive Engineering

DOLCE (Masolo et al., LOA-ISTC) is *cognitive* — it models how humans conceptualise reality, not reality-in-itself.

Key distinctions absent from BFO:
- **Qualities** are first-class entities, not just attributes. A particular red is an individual quality, not a property of an object.
- **Perdurant** (DOLCE's occurrent equivalent) includes both events and states.
- **Abstract** and **Social** entities are top-level: norms, organisations, and plans are not reducible to physical stuff.

### SUMO — Suggested Upper Merged Ontology

SUMO (Niles & Pease) takes a more pragmatic, broad stance. It includes thousands of mid-level concepts as well as the top layer. Top split: **Entity → Abstract | Physical** (Physical → Object | Process; Abstract → Attribute | Quantity | Relation). SUMO is mapped to WordNet, making it useful for NLP applications.

### Key incompatibility: roles

In BFO, a *role* is a specifically dependent continuant that inheres in an independent continuant. A person *bears* the role of Employee; the role depends on the person and on the context (the organisation). In DOLCE, roles are modelled differently — they are *anti-rigid* properties (an entity can gain or lose them without changing identity), and DOLCE uses a separate *Agentive Social Object* layer for organisations. Mapping a BFO role to a DOLCE role requires non-trivial alignment work, and there is no lossless translation.

---

## Cross-domain

**Bioinformatics — Gene Ontology (GO) roots in BFO:** The Gene Ontology describes biological processes, molecular functions, and cellular components. All three GO namespaces map to BFO categories: Biological Process → `bfo:Process`; Molecular Function → `bfo:Disposition`; Cellular Component → `bfo:MaterialEntity`. This grounding lets GO integrate with anatomy ontologies (UBERON), phenotype ontologies (HPO), and disease ontologies (MONDO) without ad hoc mapping — they all share the same root.

**Legal — LKIF roots in DOLCE for norms and acts:** The Legal Knowledge Interchange Format (LKIF) builds on DOLCE because legal reality is irreducibly social. A contract is not a physical object; it is a social/normative entity. DOLCE's top-level `Social Object` category accommodates legal norms, obligations, and rights naturally. BFO's purely physical-and-information-artifact upper layer makes social objects harder to model without extension.

---

## Practice

**Exercise:** Classify each of the following 8 entities as a BFO **continuant** (and which kind) or **occurrent**, and give a one-sentence justification.

1. Employee  
2. Salary  
3. Hiring  
4. Department  
5. Contract  
6. Pain  
7. Policy  
8. Meeting  

<details>
<summary>Sample answer</summary>

| Entity     | BFO Category                             | Justification |
|------------|------------------------------------------|---------------|
| Employee   | Continuant — specifically dependent (role) | A role borne by a person; depends on the person and the employment context. |
| Salary     | Continuant — specifically dependent (quality) | A quantitative quality that inheres in an employment relationship at a time. |
| Hiring     | Occurrent — process                      | It unfolds over time; has a beginning, middle, and end. |
| Department | Continuant — independent continuant (object aggregate) | A collection of persons that persists through time; can change membership while remaining the same department. |
| Contract   | Continuant — generically dependent       | An information artifact; the content is copyable and substrate-independent. |
| Pain       | Continuant — specifically dependent (quality) | Inheres in exactly one organism at a time; ceases to exist when the organism's state changes. |
| Policy     | Continuant — generically dependent       | Like a contract — an information artifact encoding norms, copyable and substrate-independent. |
| Meeting    | Occurrent — process                      | It happens over a temporal interval; participants and agenda are features of the process, not the meeting as a persistent object. |

Note: "Salary" could also be modelled as a generically dependent continuant (an information artifact — a number on a document). Justified ambiguity like this is expected; the important thing is committing to a choice and knowing why.

</details>

---

## Think deeper

**Critical:** BFO insists on grounding in physical reality and resists "social objects" as top-level categories. DOLCE embraces social and normative entities at the top. What design philosophy drives each choice, and at what concrete modelling tasks does each choice create friction?

**Creative:** Propose a minimal upper ontology (five or fewer top-level categories) specifically for reasoning about AI agent behaviour — actions, beliefs, goals, capabilities, and context. How does it differ from both BFO and DOLCE?

**Systems:** When two federated knowledge graphs each root into a different upper ontology, what is the minimal alignment work required to merge a query across them? What breaks silently versus noisily?
