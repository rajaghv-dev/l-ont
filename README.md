# Learning Ontology — From First Principles

A self-paced course for building deep intuition in ontology engineering. Each lesson is short, grounded in first principles, and ends with practice and thinking exercises that push across critical, creative, and systems perspectives.

Goal: build transferable understanding — not just "how to use OWL" but *why these concepts exist* and *how to apply them in any domain*.

---

## How to use this repo

1. Work through lessons in order (00 → 14). Each builds on the last.
2. Do the practice exercise before reading the sample answer.
3. Answer at least one "Think deeper" question per lesson in writing.
4. After lesson 05, tackle the practice sessions in `practice/`.
5. Run the coding exercises in `code/` alongside the theory lessons (see pairing below).
6. Use `ref/` as a lookup, not a reading list.

### Theory ↔ Code pairing

| Theory lesson | Run alongside |
|---|---|
| 00–01 (triples, identity) | c01, c02, c03 |
| 02–03 (classes, properties) | c04, c05 |
| 04–05 (relations, hierarchies) | c06, c07, c14 |
| 06–07 (axioms, reasoning) | c08, c09, c10, c11, c12 |
| 08 (languages) | c04, c13 |
| 09 (cross-domain) | c13, c15 |
| 10 (property chains) | c16 |
| 11 (n-ary relations) | c17 |
| 12 (temporal ontologies) | c18 |
| 13 (upper ontologies) | c19 |
| 14 (design patterns) | c19, c20 |

---

## Lessons

| # | Lesson | Core concept |
|---|---|---|
| 00 | [What is Ontology?](lessons/00-what-is-ontology.md) | The bridge between philosophical and computational ontology |
| 01 | [Entities and Identity](lessons/01-entities-and-identity.md) | What makes two things the same thing? UNA, OWA |
| 02 | [Classes and Types](lessons/02-classes-and-types.md) | Sets, membership, subClassOf, disjointness |
| 03 | [Properties and Attributes](lessons/03-properties-and-attributes.md) | Object vs. datatype properties, domain/range, characteristics |
| 04 | [Relations and Roles](lessons/04-relations-and-roles.md) | Typed links, role patterns, n-ary relations, reification |
| 05 | [Hierarchies and Taxonomies](lessons/05-hierarchies-and-taxonomies.md) | Is-a vs. is-part-of, polyhierarchy, mereology |
| 06 | [Axioms and Constraints](lessons/06-axioms-and-constraints.md) | OWL axioms for inference, SHACL for validation |
| 07 | [Reasoning and Inference](lessons/07-reasoning-and-inference.md) | Classification, consistency, DL profiles, reasoners |
| 08 | [Ontology Languages](lessons/08-ontology-languages.md) | RDF triples, OWL syntax, SPARQL queries |
| 09 | [Cross-Domain Applications](lessons/09-cross-domain-applications.md) | Biology, law, medicine, AI, enterprise data |
| 10 | [Property Chains](lessons/10-property-chains.md) | `owl:propertyChainAxiom` — composing relations to infer new ones |
| 11 | [N-ary Relations](lessons/11-nary-relations.md) | 4 patterns: intermediate node, reification, named graphs, RDF-star |
| 12 | [Temporal Ontologies](lessons/12-temporal-ontologies.md) | OWL-Time, Allen's interval relations, 3D vs 4D views |
| 13 | [Upper Ontologies](lessons/13-upper-ontologies.md) | BFO, DOLCE, SUMO — foundational frameworks for interoperability |
| 14 | [Ontology Design Patterns](lessons/14-ontology-design-patterns.md) | ODPs — Situation, AgentRole, PartWhole reusable patterns |

---

## Coding exercises

```bash
source .ont/bin/activate
pip install -r requirements.txt
python code/c01-first-triple.py
```

### Beginner track — rdflib

| File | One idea | Domain examples |
|---|---|---|
| [c01](code/c01-first-triple.py) | A fact is a triple | OS, HW, Legal, Math, Physics, Chemistry, Medical, Finance, HR |
| [c02](code/c02-build-a-graph.py) | A graph is many triples sharing nodes | HR org chart, chip containment, chemistry molecules |
| [c03](code/c03-namespaces-and-uris.py) | URIs prevent naming collisions | Linux vs Law vs Chemistry "Process" |
| [c04](code/c04-serialise-and-parse.py) | Same graph: Turtle / JSON-LD / RDF-XML | Physics particle ontology |
| [c05](code/c05-sparql-select.py) | SPARQL SELECT = graph pattern matching | Finance instruments, medical drugs, HR engineers |
| [c06](code/c06-sparql-filter-optional.py) | FILTER, OPTIONAL, UNION | HR payroll gaps, medical incomplete records |
| [c07](code/c07-sparql-aggregates.py) | GROUP BY, COUNT, AVG, HAVING | Chemistry periodic table, finance portfolio stats |

### Intermediate track — OWL axioms + owlrl

| File | One idea | Domain examples |
|---|---|---|
| [c08](code/c08-subclass-inference.py) | SubClassOf: the reasoner derives types automatically | Medical drug hierarchy, OS file types, legal instruments, HW cache |
| [c09](code/c09-property-characteristics.py) | Transitive / symmetric / functional / inverse | HW containment, HR org chart, chemistry bonds, math sets |
| [c10](code/c10-equivalent-class.py) | Equivalent class: auto-classification | Finance instruments, medical patient classification, OS processes |
| [c11](code/c11-disjointness.py) | Disjointness catches contradictions | HR roles, OS process states, chemistry phases, legal entities |
| [c12](code/c12-shacl-validation.py) | SHACL validates; OWL infers — two tools | HR records, medical records, finance trade reports |

### Intermediate track — live data + visualisation

| File | One idea | Domain examples |
|---|---|---|
| [c13](code/c13-wikidata-live.py) | Query 100M real triples on Wikidata | Physics Nobel, Chemistry elements, Medical diseases, Finance, OS, Math |
| [c14](code/c14-property-paths.py) | Property paths: transitive chains, sequences | OS package deps, HR reporting chain, Legal hierarchy, HW SoC, Math sets |
| [c15](code/c15-visualise-hierarchy.py) | Render hierarchy as interactive graph | Medical, Finance, OS — colour-coded pyvis HTML |

### Advanced track — alignment, reasoning, and DL theory

| File | One idea | Domain examples |
|---|---|---|
| [c16](code/c16-property-chains.py) | `owl:propertyChainAxiom` — compose relations to infer new ones | Biology genealogy, supply chain, HR org chart |
| [c17](code/c17-nary-relations.py) | N-ary facts across 4 reification patterns | Employment record, drug prescription |
| [c18](code/c18-owl-time.py) | OWL-Time vocabulary and Allen interval relations | Project milestones, HR tenure, clinical overlaps |
| [c19](code/c19-ontology-alignment.py) | `owl:equivalentClass/Property`, `owl:sameAs`, SKOS vs OWL | Two HR ontologies aligned and merged |
| [c20](code/c20-dl-profiles.py) | OWL 2 EL/QL/RL profiles, SROIQ expressivity ladder | Medical EL ontology, HR QL, legal full-DL |

---

## Practice sessions

| File | What you do | Concepts covered |
|---|---|---|
| [p01 — Model a Domain](practice/p01-model-a-domain.md) | Build a small ontology from scratch | Lessons 00–05 |
| [p02 — Debug an Ontology](practice/p02-debug-an-ontology.md) | Find and fix 7 bugs in a broken ontology | Lessons 01–07 |
| [p03 — Reasoning Chains](practice/p03-reasoning-chains.md) | Manually trace what a reasoner would infer | Lessons 06–07 |

---

## Reference

| File | Contents |
|---|---|
| [Glossary](ref/glossary.md) | ~50 core terms, defined precisely |
| [OWL 2 Cheat Sheet](ref/owl-cheatsheet.md) | Axioms, restrictions, property characteristics — copy-paste ready |
| [SPARQL 1.1 Cheat Sheet](ref/sparql-cheatsheet.md) | Query forms, property paths, aggregates, update, functions |
| [Ontology Landscape](ref/ontology-landscape.md) | Map of major ontologies, tools, triple stores, standards |
| [Thinking Frameworks](ref/thinking-frameworks.md) | Critical / creative / systems lenses for ontology problems |

---

## Mental model: the three layers

```
  SPARQL   ─── "ask questions about what exists"
    OWL    ─── "define what can exist and what follows from it"
    RDF    ─── "express that something exists (subject–predicate–object)"
```

Everything in this repo is exploring one question from multiple angles:

> **What exists, how do we describe it precisely, and what can we infer from that description?**

---

## Prompts log

All prompts that shaped this repo: [prompts.md](prompts.md)
