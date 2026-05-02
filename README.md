# Learning Ontology — From First Principles

A self-paced course for building deep intuition in ontology engineering. Each lesson is short, grounded in first principles, and ends with practice and thinking exercises that push across critical, creative, and systems perspectives.

Goal: build transferable understanding — not just "how to use OWL" but *why these concepts exist* and *how to apply them in any domain*.

---

## How to use this repo

1. Work through lessons in order (00 → 09). Each builds on the last.
2. Do the practice exercise before reading the sample answer.
3. Answer at least one "Think deeper" question per lesson in writing.
4. After lesson 05, tackle the practice sessions in `practice/`.
5. Use `ref/` as a lookup, not a reading list.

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
