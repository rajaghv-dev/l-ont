# OWL 2 Cheat Sheet

Quick reference for OWL axioms and constructs. All examples in Turtle syntax.

---

## Prefixes (always include these)

```turtle
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix :     <http://example.org/> .
```

---

## Classes

```turtle
:MyClass         a  owl:Class .
:Sub             rdfs:subClassOf      :Super .
:A               owl:equivalentClass  :B .          # A ≡ B (same members)
:A               owl:disjointWith     :B .          # A ∩ B = ∅

# All disjoint at once
[]  a  owl:AllDisjointClasses ;
    owl:members  ( :A :B :C ) .
```

---

## Properties

```turtle
# Object property
:p  a  owl:ObjectProperty ;
    rdfs:domain  :DomainClass ;
    rdfs:range   :RangeClass .

# Datatype property
:q  a  owl:DatatypeProperty ;
    rdfs:domain  :DomainClass ;
    rdfs:range   xsd:integer .

# Property characteristics
:p  a  owl:FunctionalProperty .          # at most 1 value per subject
:p  a  owl:InverseFunctionalProperty .   # at most 1 subject per value
:p  a  owl:TransitiveProperty .          # A→B, B→C ⊢ A→C
:p  a  owl:SymmetricProperty .           # A→B ⊢ B→A
:p  a  owl:AsymmetricProperty .          # A→B ⊢ NOT B→A
:p  a  owl:ReflexiveProperty .           # everything relates to itself
:p  a  owl:IrreflexiveProperty .         # nothing relates to itself

# Inverse
:hasChild  owl:inverseOf  :hasParent .

# Subproperty
:hasMother  rdfs:subPropertyOf  :hasParent .
```

---

## Class expressions (restrictions)

```turtle
# someValuesFrom — ∃p.C — has at least one value from C
[ owl:onProperty :p ;  owl:someValuesFrom  :C ]

# allValuesFrom — ∀p.C — all values from C
[ owl:onProperty :p ;  owl:allValuesFrom   :C ]

# hasValue — specific individual
[ owl:onProperty :p ;  owl:hasValue  :specificThing ]

# minCardinality
[ owl:onProperty :p ;  owl:minCardinality  2 ]

# maxCardinality
[ owl:onProperty :p ;  owl:maxCardinality  1 ]

# exactCardinality
[ owl:onProperty :p ;  owl:qualifiedCardinality  1 ;
                       owl:onClass  :C ]

# intersection (AND)
[ owl:intersectionOf  ( :A :B ) ]

# union (OR)
[ owl:unionOf  ( :A :B ) ]

# complement (NOT)
[ owl:complementOf  :A ]
```

---

## Equivalent class (necessary and sufficient)

```turtle
:Parent  owl:equivalentClass  [
    owl:intersectionOf  (
        :Person
        [ owl:onProperty     :hasChild ;
          owl:someValuesFrom  :Person ]
    )
] .
```

---

## Individuals

```turtle
:Alice  a  :Person ;
        :name  "Alice" ;
        :age   34 ;
        :worksFor  :AcmeCorp .

:Alice   owl:sameAs       :DrAlice .    # same individual, different names
:Alice   owl:differentFrom  :Bob .      # guaranteed distinct

[]  a  owl:AllDifferent ;
    owl:distinctMembers  ( :Alice :Bob :Carol ) .
```

---

## Property chains

```turtle
:hasUncle  owl:propertyChainAxiom  ( :hasParent :hasBrother ) .
# X hasParent Y AND Y hasBrother Z ⊢ X hasUncle Z
```

---

## OWL 2 profiles — when to use which

| Profile | Key restriction | Max scale | Best for |
|---|---|---|---|
| OWL 2 Full | None | Low | Research, small ontologies |
| OWL 2 DL | No metaclasses, role boxes | Medium | Enterprise, Protégé |
| OWL 2 EL | No universal restrictions, no negation | Very high | Biomedical (GO, SNOMED) |
| OWL 2 QL | Lightweight roles | Very high | Query over large DBs |
| OWL 2 RL | Rule-based fragment | High | Rule engines (Jena, RDFox) |

---

## Common mistakes

| Mistake | Effect | Fix |
|---|---|---|
| `rdfs:domain` used as a type constraint | Unexpected type inference | Use SHACL for validation; accept inference or remove domain |
| Unique Name Assumption expected | Different names treated as different individuals | Explicitly assert `owl:differentFrom` |
| Open World Assumption ignored | Query returning 0 = "nothing exists" | Separate closed queries from open-world ontology |
| is-a vs. is-part-of confused | Hierarchy nonsense (Heart subClassOf Chest) | Use `partOf` / `hasPart` for mereology |
| Role collapsed into type | Person typed as Doctor permanently | Use role + reification pattern |
| Cardinality without `onClass` | Counts *all* values, not just those of a type | Use `owl:qualifiedCardinality` + `owl:onClass` |
