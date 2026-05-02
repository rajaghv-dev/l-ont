# 05 — Hierarchies and Taxonomies

## Core idea
A **taxonomy** is a tree: things are organised from general to specific via a single *is-a* (subClassOf) relation.  
An **ontology** hierarchy can be a lattice: a class can have multiple parents, and the structure encodes *why* things are grouped, not just *that* they are grouped.

The crucial insight: **every subClassOf is a claim about necessary conditions**. If `Dog subClassOf Animal`, then being an Animal is a *necessary condition* for being a Dog — any dog is guaranteed to be an animal. But it is not sufficient (not every animal is a dog).

---

## Intuition pump
A library catalogue uses a taxonomy: History > European History > French History. Clean, navigable, but brittle — where does "French colonial history in Africa" go? It fits in both branches. Hierarchies in real knowledge are *lattices*, not trees. The moment you admit multiple inheritance, you've moved from a taxonomy to an ontology.

---

## Formal view

**Single inheritance (tree):**
```
Animal
└── Vertebrate
    └── Mammal
        └── Dog
```

**Multiple inheritance (lattice):**
```
Animal          PetAnimal
└── Mammal      └── DomesticDog
    └── Dog ─────────┘
         ↓
     FamilyPet  (subClassOf both Dog AND PetAnimal)
```

**Is-a vs. Is-part-of — the most common modelling mistake:**
- `is-a` (subClassOf): a Finger is-a BodyPart ✗ — wrong!
- `is-part-of` (partOf): a Finger is-part-of a Hand ✓

Confusing these two produces hierarchies where `Heart subClassOf Chest` — which would mean every heart *is* a chest.

**Mereology** is the formal study of part-whole relations. The property `partOf` (or `hasPart`) is transitive: if a finger is part of a hand and a hand is part of an arm, a finger is part of an arm.

**Polyhierarchy in medical ontologies:** SNOMED CT allows a concept to have multiple parents. "Viral pneumonia" is a subtype of both "Pneumonia" (by pathology) and "Viral infection" (by aetiology). This polyhierarchy lets clinicians search from either angle and retrieve the same concept.

---

## Cross-domain

**Taxonomy in e-commerce** — Amazon's product taxonomy has ~10 000 leaf nodes. Misclassified products surface in wrong searches → lost sales. Sellers game the hierarchy by listing in high-traffic categories that don't quite fit. This is a system-level behaviour the taxonomy itself creates.

**Evolutionary biology** — The Tree of Life is literally a subClassOf hierarchy with a biological grounding: shared common ancestry. When horizontal gene transfer was discovered (bacteria exchanging genes sideways), the tree structure broke — biologists had to move to a network model. The taxonomy encoded a false ontological assumption.

---

## Practice

**Exercise:** You are building a vehicle ontology.

1. Write a 3-level taxonomy for vehicles (at least 8 classes total).
2. Identify one place where multiple inheritance is necessary (i.e., a class legitimately belongs under two parents).
3. Find one is-a vs. is-part-of confusion that would be easy to make. Write both the wrong and the correct triple.

<details>
<summary>Sample answer</summary>

**Taxonomy:**
```
Vehicle
├── LandVehicle
│   ├── Car
│   │   ├── ElectricCar
│   │   └── HybridCar
│   └── Truck
└── WaterVehicle
    └── Hovercraft       ← also a LandVehicle!
```

**Multiple inheritance:** `Hovercraft subClassOf LandVehicle AND subClassOf WaterVehicle`. A hovercraft operates on both surfaces — a tree forces an arbitrary choice that loses information.

**is-a vs. is-part-of confusion:**
- Wrong: `Engine subClassOf Car` (an engine is-a car? No.)
- Correct: `Engine partOf Car` / `Car hasPart Engine`

</details>

---

## Think deeper

**Critical:** All classification systems are political. The WHO International Classification of Diseases once classified homosexuality as a disorder. What ontological commitments does that classification encode, and what does its removal in 1990 tell us about the relationship between ontologies and social power?

**Creative:** Design a "faceted taxonomy" for music — one that lets a song be simultaneously classified by genre, mood, tempo, and era without forcing a tree. How is this different from tagging? What does it gain and lose compared to a strict hierarchy?

**Systems:** When you add a new class to a large hierarchy, you may invalidate thousands of existing queries (any query that counted on the old structure). Design a versioning and migration strategy for a live production ontology that is updated quarterly while downstream systems continue reading it.
