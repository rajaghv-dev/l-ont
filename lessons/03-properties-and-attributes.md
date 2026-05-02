# 03 — Properties and Attributes

## Core idea
Classes tell you *what kind* a thing is. **Properties** tell you *what it has*, *what it does*, and *how it connects to other things*.

Two fundamentally different kinds of property:
- **Object property** — links an individual to another individual  
  `worksFor(Alice, Acme Corp)`
- **Datatype property** — links an individual to a literal value  
  `age(Alice, 34)`

This distinction matters: object properties carry semantic weight (the target is a named thing with its own type and relations); datatype properties carry data (the target is just a value).

---

## Intuition pump
Think of a person's profile: `name = "Alice"` is a datatype property — a raw value. `friendOf = Bob` is an object property — Bob is himself a node in the graph with his own properties and connections. When you follow object properties, you walk through a network; datatype properties are where you stop and read a value.

---

## Formal view

```turtle
# Object property
:worksFor  a  owl:ObjectProperty ;
           rdfs:domain  :Person ;
           rdfs:range   :Organisation .

# Datatype property
:age  a  owl:DatatypeProperty ;
      rdfs:domain  :Person ;
      rdfs:range   xsd:integer .
```

**Domain and range** are not *constraints* in OWL — they are *inference triggers*. If you say `worksFor` has domain `:Person` and then assert `:Alice worksFor :Acme`, the reasoner will *infer* that Alice is a Person, even if you never stated it. This surprises people used to database schemas.

**Property characteristics:**
| Characteristic | Meaning | Example |
|---|---|---|
| `owl:FunctionalProperty` | At most one value per subject | `hasBirthCertificate` |
| `owl:InverseFunctionalProperty` | At most one subject per value | `hasSSN` |
| `owl:SymmetricProperty` | if A→B then B→A | `marriedTo` |
| `owl:TransitiveProperty` | if A→B and B→C then A→C | `ancestorOf` |
| `owl:AsymmetricProperty` | if A→B then NOT B→A | `parentOf` |
| `owl:IrreflexiveProperty` | nothing relates to itself | `parentOf` |

---

## Cross-domain

**E-commerce** — Product ontologies (e.g., GS1, Schema.org Product) distinguish: `hasPrice` (datatype, a number) from `hasSeller` (object, links to a Seller individual who has their own address, rating, policies). Recommendation engines traverse object properties to find "products bought by people who bought X"; pricing engines read datatype properties.

**Neuroscience** — The NeuroLex ontology models brain regions. `connectedTo` is a symmetric object property between regions; `hasCellDensity` is a datatype property. Transitivity is deliberately *not* declared for `connectedTo` because neural connectivity is not transitive — the fact that A connects to B and B connects to C does not mean A connects to C.

---

## Practice

**Exercise:** Model a small "academic paper" ontology with:

1. Three object properties (choose meaningful domain/range pairs)
2. Two datatype properties
3. Assign at least one characteristic (transitive, symmetric, functional, etc.) to one of your properties and justify why

<details>
<summary>Sample answer</summary>

**Object properties:**
- `cites(Paper → Paper)` — transitive? No: A citing B and B citing C does not mean A cites C (intentional authorial act, not automatic).
- `authoredBy(Paper → Researcher)` — no special characteristic.
- `publishedIn(Paper → Journal)` — functional: a paper is published in exactly one venue (for the canonical version).

**Datatype properties:**
- `pageCount(Paper → xsd:integer)`
- `publicationYear(Paper → xsd:gYear)`

**Characteristic choice:** `publishedIn` as `owl:FunctionalProperty`. Justification: each paper has exactly one canonical publication venue. If a reasoner finds two different values for `publishedIn` on the same paper, it should flag a contradiction (or infer the venues are the same via owl:sameAs).

</details>

---

## Think deeper

**Critical:** OWL domain/range declarations *infer* types rather than *enforce* them. This means a "wrong" triple doesn't raise an error — it triggers an unexpected inference. How would you detect that a domain/range axiom is causing silent misclassification in a large knowledge graph?

**Creative:** Design a property that is *contextually* transitive — it should be transitive in one context but not another. How would you represent this? What does OWL's static property-characteristic model fail to capture?

**Systems:** Schema.org has ~800 properties shared across the entire web. A specialised medical ontology might need 10 000 fine-grained properties. What are the trade-offs between a *broad shallow* property vocabulary (Schema.org style) and a *narrow deep* one (SNOMED style) for a system that must communicate with both?
