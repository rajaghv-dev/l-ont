# 00 — What Is Ontology?

## Core idea
Ontology asks: **what exists, and how can we describe it precisely enough that two different minds agree on it?**

Philosophy uses "ontology" to mean the study of being itself.  
Computer science borrows the word to mean **a formal, shared specification of a conceptualisation** — a model that lets machines and humans agree on what things are, what they're called, and how they relate.

The bridge: both senses care about *making implicit knowledge explicit and unambiguous*.

---

## Intuition pump
Imagine two doctors in different hospitals filling out the same form. One writes "heart attack", the other writes "myocardial infarction". Same event — different labels. Now a billing system counts them as two different diseases.

An ontology is the agreed-upon rulebook that says: `"heart attack" owl:sameAs "myocardial infarction"`. Once that rule is in place, every system that reads it can reconcile the two labels automatically.

---

## Formal view
Formally, an ontology O is a triple:

```
O = (C, R, A)
```

- **C** — a set of *concepts* (classes, types, categories)
- **R** — a set of *relations* (links between concepts or individuals)
- **A** — a set of *axioms* (logical statements that constrain what is true)

Everything else in ontology engineering — taxonomies, properties, inference rules — is built from these three primitives.

---

## Cross-domain

**Biology** — Gene Ontology (GO) defines ~40 000 biological concepts (genes, processes, cellular components) so that a lab in Tokyo and a lab in Berlin annotate the same gene function with the same term. Without it, comparing genomic studies across labs would be a babel of local labels.

**Legal systems** — LKIF (Legal Knowledge Interchange Format) represents laws as ontologies. "Contract", "obligation", "breach" become formal concepts with axioms, letting automated systems reason about whether a clause in one jurisdiction is equivalent to one in another.

---

## Practice

**Exercise:** Take the domain of a university. List:
1. Five *concepts* that exist in this domain
2. Three *relations* between those concepts
3. One *axiom* that constrains what is allowed

Write it informally — plain sentences are fine.

<details>
<summary>Sample answer</summary>

**Concepts:** Student, Course, Professor, Department, Degree  
**Relations:** `enrolledIn(Student, Course)`, `taughtBy(Course, Professor)`, `belongsTo(Course, Department)`  
**Axiom:** "A student cannot be enrolled in a course that belongs to a department they have not been accepted into." (a constraint on the relation composition)

</details>

---

## Think deeper

**Critical:** The GO ontology has ~40 000 terms. What happens when a new organism is discovered whose biology doesn't fit any existing term? Does the ontology fail, or does the organism?

**Creative:** Could you build an ontology of *emotions*? What would make it hard? What would "anger" as a formal class look like?

**Systems:** An ontology is a shared model — consensus is required. What political or economic forces might cause two organisations to *deliberately* maintain incompatible ontologies?
