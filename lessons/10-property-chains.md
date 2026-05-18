# 10 — Property Chains

## Core idea
A **property chain** lets you compose two (or more) existing properties into a third, inferred property.  
If you can walk from A to B along property `p`, and from B to C along property `q`, then a chain axiom lets a reasoner conclude that A is also related to C along a new property `r` — automatically, for every matching path in the graph.

This is *relational composition* baked directly into OWL. You write the rule once; the reasoner applies it to every individual in the graph without further instruction.

---

## Intuition pump
Think about directions on a map. "Drive north on Route 1 to reach Springfield, then drive north on Route 1 again to reach Greenfield." You composed two `north-of` steps and concluded Greenfield is north of your starting point. You didn't need someone to tell you directly — you *chained* the steps.

A property chain axiom is exactly this: a standing instruction to the reasoner that says "whenever you find this two-step path, shortcut it into a single direct link."

---

## Formal view

**OWL Manchester Syntax:**
```manchester
ObjectProperty: r
  SubPropertyChain: p o q
```

**OWL Turtle:**
```turtle
:r  owl:propertyChainAxiom  ( :p  :q ) .
```

**Reading:** "For all x, y, z: if `x :p y` and `y :q z`, then infer `x :r z`."

This is written in Description Logic as:
```
p ∘ q ⊑ r
```
(p composed with q is a sub-property of r)

**Important constraints:**
- A chain may have two or more properties: `( p  q  s ) ⊑ r`
- A property can appear in chains that conclude *itself*, but only if it is also declared `owl:TransitiveProperty` — otherwise the chain is unsound (the OWL spec prohibits this to keep reasoning decidable).
- Chains are **not** symmetric — `( p  q )` and `( q  p )` give different inferences.

**Worked example — family ontology:**
```turtle
:hasGrandparent  owl:propertyChainAxiom  ( :hasParent  :hasParent ) .
```
Given:
```turtle
:alice  :hasParent  :bob .
:bob    :hasParent  :carol .
```
A reasoner infers: `:alice :hasGrandparent :carol` — without this triple ever being asserted.

---

## Cross-domain

**Biology — taxonomic lineage**  
In the Gene Ontology (GO) and OBO ontologies, `part_of` and `participates_in` are composed into `indirectly_participates_in`. The Relation Ontology (RO) defines dozens of chains like:
```turtle
:hasParent  owl:propertyChainAxiom  ( :hasParent  :hasParent ) .
# i.e. grandparent is the canonical example
```
In anatomy, `part_of o part_of → part_of` (transitivity expressed as a chain) lets a reasoner infer that a *mitochondrion* is part of the *organism* by traversing: mitochondrion → part_of → cell → part_of → tissue → … → organism. No one hand-codes each transitive closure.

**Supply chain — country of origin**  
A product knowledge graph tracks manufacturers and their locations:
```turtle
:producedInCountry  owl:propertyChainAxiom  ( :manufacturedBy  :locatedIn ) .
```
Given that `:WidgetA :manufacturedBy :FactoryX` and `:FactoryX :locatedIn :Germany`, the reasoner infers `:WidgetA :producedInCountry :Germany`. Trade compliance rules and tariff calculations can then be applied uniformly, without the data team updating every product record when a factory relocates — only the `:locatedIn` triple needs updating.

---

## Practice

**Exercise:** You are building a hospital ontology. The following object properties exist:

- `:attendsWard` — a clinician attends a ward  
- `:managedBy` — a ward is managed by a consultant

Model the chain so that a reasoner can infer which consultant supervises each clinician. Write:

1. The `owl:propertyChainAxiom` in Manchester Syntax and in Turtle.
2. Two sample triples that would trigger the inference.
3. The triple the reasoner should infer.

<details>
<summary>Sample answer</summary>

**1. Chain axiom**

Manchester Syntax:
```manchester
ObjectProperty: supervisedBy
  SubPropertyChain: attendsWard o managedBy
```

Turtle:
```turtle
:supervisedBy  owl:propertyChainAxiom  ( :attendsWard  :managedBy ) .
```

**2. Asserted triples**
```turtle
:DrLee      :attendsWard   :CardiacWard .
:CardiacWard  :managedBy   :ProfSmith .
```

**3. Inferred triple**
```turtle
:DrLee  :supervisedBy  :ProfSmith .
```

A reasoner running over this graph derives the supervision link without it being explicitly stated. Any SPARQL query on `:supervisedBy` with inference enabled will return Dr Lee → Prof Smith.

**Extension to consider:** if you also chain `:supervisedBy o :supervisedBy → :supervisedBy` (making it transitive), a deputy consultant's consultants also inherit supervisory reach — useful, but verify it matches your hospital's actual reporting structure before enabling it.

</details>

---

## Think deeper

**Critical:** Property chains can produce *unexpected inferences* when the domain assumptions don't hold globally. In the supply chain example, if a factory has two headquarters in different countries, the chain generates two `:producedInCountry` values — which may cause contradictions if downstream rules assume exactly one country of origin. How would you detect and guard against this kind of over-generation?

**Creative:** Design a property chain for **knowledge provenance**: given properties `:citedIn` (paper A is cited in paper B) and `:publishedBy` (paper B is published by journal J), define a chain and any additional properties needed to infer `:reachesAudience` or a similar provenance relationship. What are the limits of this model for tracking the spread of ideas?

**Systems:** A transitive property (`owl:TransitiveProperty`) and a property chain of the form `( p  p )  ⊑  p` look equivalent but are treated differently by OWL reasoners. Transitivity is a built-in optimisation in most DL reasoners; chains are handled by a general rule engine. Explain how this distinction affects reasoning performance when the property has millions of asserted triples, and describe a strategy for choosing between them in a large-scale knowledge graph.
