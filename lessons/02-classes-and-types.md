# 02 — Classes and Types

## Core idea
A **class** is a set of things that share a common description.  
A **type** is the label that marks membership in that class.

The key move: we shift from talking about *individual things* to talking about *kinds of things*. This is what lets ontologies scale — you define rules once for a class, and every member inherits them.

The hard question: **is a class a real thing in the world, or just a label we invented?**  
- Realist view: "Dog" refers to something genuinely out there — a natural kind.  
- Nominalist view: "Dog" is just a convenient grouping; nature has no seams.

Ontology engineering doesn't force you to pick a side, but your design choices reflect the tension.

---

## Intuition pump
A cookie cutter and a cookie are not the same thing. The cutter is the *class*; each cookie baked from it is an *instance*. Change the cutter and all future cookies change — but the cookies already baked are unaffected. This is the class/instance split in miniature.

---

## Formal view

```turtle
# Class declaration
:Animal  a  owl:Class .
:Dog     a  owl:Class ;
         rdfs:subClassOf  :Animal .

# Instance
:Fido  a  :Dog .
```

**Subclass (rdfs:subClassOf):** If Dog ⊆ Animal, then every Dog is an Animal. This gives you *inheritance* of properties and axioms.

**Class vs. individual confusion:** In OWL, a class *can itself* be treated as an individual in another ontology. `Dog` can be a member of `Species`. This is called **punning** and is a source of subtle bugs — handle carefully.

**Disjoint classes:** Declaring `Dog` and `Cat` disjoint means no individual can be both:
```turtle
[]  a  owl:AllDisjointClasses ;
    owl:members  ( :Dog :Cat ) .
```

Without disjointness declarations, a reasoner will not infer a contradiction if you accidentally type something as both.

---

## Cross-domain

**Medicine (SNOMED CT)** — Over 350 000 clinical concepts are organised as a class hierarchy. `Fracture of femur` is a subclass of `Fracture of lower limb` is a subclass of `Fracture`. A query for "all fractures" automatically returns all sub-types. Clinical decision support systems rely on this hierarchy to fire alerts across all relevant diagnoses.

**Software engineering** — OOP classes are the same idea. But OWL classes are *descriptions*, not *templates*. In Java you define a class by listing its methods; in OWL you define a class by listing the *conditions* under which something is a member — this is called a **necessary and sufficient condition** definition (an "equivalent class" axiom), and it enables automatic classification that Java cannot do.

---

## Practice

**Exercise:** You are building an ontology for a music streaming service.

1. Define a small class hierarchy (3–4 levels deep) for audio content.
2. Add at least one disjoint pair.
3. Write one "necessary and sufficient condition" for a class (plain English is fine): "X is a member of class PodcastEpisode if and only if…"

<details>
<summary>Sample answer</summary>

**Hierarchy:**
```
AudioContent
├── Music
│   ├── Track
│   └── Album
└── SpokenWord
    ├── PodcastEpisode
    └── Audiobook
```

**Disjoint:** `Music` and `SpokenWord` are disjoint (nothing can be both).

**Necessary and sufficient:** "X is a PodcastEpisode if and only if X is a SpokenWord AND X has a duration AND X is part of a PodcastSeries AND X has a release date."

This is an OWL *equivalent class* definition — any individual satisfying all four conditions is automatically classified as a PodcastEpisode by a reasoner, even if you didn't explicitly type it.

</details>

---

## Think deeper

**Critical:** SNOMED CT has 350 000 classes. At what point does a class hierarchy become *too granular* to be useful? Who decides where to draw the line, and what are the politics of that decision?

**Creative:** Imagine a class called `ThingThatMightExist`. What would its members be? How would you use disjointness and subclassing to represent the difference between fiction, mythology, and scientific hypotheses?

**Systems:** Class hierarchies embed assumptions about the world. When two organisations merge their ontologies, whose hierarchy "wins"? Design a protocol for resolving hierarchy conflicts without losing information from either side.
