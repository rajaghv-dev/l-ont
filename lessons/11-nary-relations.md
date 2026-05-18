# 11 — N-ary Relations

## Core idea
Every RDF triple encodes a **binary relation**: one subject, one predicate, one object.  
Real-world facts are often **n-ary** — they involve more than two participants.

"Alice sold a painting to Bob for €5 000 on 12 March" has five participants: seller, painting, buyer, price, date. You cannot squeeze this into a single triple. If you try, you lose information or conflate distinct facts.

An **n-ary relation pattern** is a disciplined way to lift a higher-arity fact into RDF's binary world, usually by introducing an intermediate *reification node* — a named thing that represents the event or situation, and attaches all its participants as properties.

---

## Intuition pump
A plain invoice says "Alice → sold → painting." But the full transaction needs a *receipt* — a document that records every detail: who, what, to whom, for how much, when. The receipt is the intermediate node: it gives all the participants somewhere to hang their roles. N-ary patterns do exactly this in an ontology.

---

## Formal view

Four standard patterns exist. Each has trade-offs:

**Pattern 1 — Intermediate node (OWL / W3C best practice)**  
Introduce a new class to represent the relationship as an individual.

```turtle
:sale42  a  :SaleEvent ;
    :seller   :alice ;
    :buyer    :bob ;
    :item     :painting7 ;
    :price    "5000"^^xsd:decimal ;
    :currency :EUR ;
    :date     "2024-03-12"^^xsd:date .
```

`SaleEvent` carries all participants as standard properties. Clean OWL; queryable with SPARQL; supports subclassing.

---

**Pattern 2 — rdf:Statement reification**  
The built-in RDF reification vocabulary turns any triple into a named resource.

```turtle
:stmt1  a  rdf:Statement ;
    rdf:subject   :alice ;
    rdf:predicate :sold ;
    rdf:object    :painting7 ;
    :price        "5000"^^xsd:decimal ;
    :date         "2024-03-12"^^xsd:date .
```

Works without custom classes. Verbose (4 triples per reified statement). Widely supported but adds significant overhead in large graphs.

---

**Pattern 3 — Named graphs**  
Wrap a set of triples in a named graph and annotate the graph itself.

```turtle
# In graph :txn42
:alice  :sold   :painting7 .

# Graph-level metadata
:txn42  a      :Transaction ;
    :buyer  :bob ;
    :price  "5000"^^xsd:decimal ;
    :date   "2024-03-12"^^xsd:date .
```

Natural fit for provenance (who asserted this graph, when). Requires TriG or N-Quads serialisation. Not natively an OWL construct; SPARQL 1.1 queries named graphs with `GRAPH` keyword.

---

**Pattern 4 — RDF-star (RDF 1.2)**  
RDF-star lets you use a triple itself as the subject of another triple.

```turtle
<<  :alice  :sold  :painting7  >>
    :buyer   :bob ;
    :price   "5000"^^xsd:decimal ;
    :date    "2024-03-12"^^xsd:date .
```

Syntactically compact. Eliminates the need for a reification resource. Supported in recent versions of Apache Jena, GraphDB, and Oxigraph. OWL semantics for RDF-star are still being formalised (as of 2025).

---

**Pattern comparison:**

| Pattern | Verbosity | OWL compatibility | Query complexity | Provenance support |
|---|---|---|---|---|
| Intermediate node | Medium | Full | Simple SPARQL | Good |
| rdf:Statement | High | Partial | Complex | Moderate |
| Named graphs | Low–medium | Partial | Requires GRAPH | Excellent |
| RDF-star | Low | Emerging | Simple | Good |

---

## Cross-domain

**Legal — contracts**  
A contract is inherently n-ary: it involves multiple parties (obligor, obligee, guarantor), a subject matter, a governing jurisdiction, effective date, and termination conditions. The LKIF (Legal Knowledge Interchange Format) and Contract Ontology use intermediate node classes like `:ContractualObligation`, which attach all participants as typed properties. This enables querying — "find all contracts where the obligor is in default and the jurisdiction is EU" — with standard SPARQL, and allows subclassing (`:LicenceAgreement rdfs:subClassOf :Contract`).

**Chemistry — reactions**  
A chemical reaction involves reactants, products, a catalyst, solvent, temperature, and pressure. ChEBI and the RXNO (Reaction Ontology) model reactions as intermediate nodes of class `:ChemicalReaction`:
```turtle
:rxn_001  a  :ChemicalReaction ;
    :hasReactant  :ethanol, :aceticAcid ;
    :hasProduct   :ethylAcetate, :water ;
    :hasCatalyst  :sulfuricAcid ;
    :temperature  "60"^^xsd:integer ;
    :temperatureUnit  :Celsius .
```
Without the intermediate node, you could only say "ethanol participates in a reaction" — losing all context about the specific transformation. The intermediate node preserves the reaction as a queryable, reusable entity.

---

## Practice

**Exercise:** Model the following fact using the **intermediate node pattern** in Turtle:

> "The GDPR was enacted by the EU Parliament in 2018 with a 2-year transition period."

Your model should capture: the legislation, the enacting body, the year of enactment, the transition period duration, and the unit of that duration.

Define any classes and properties you introduce. Keep the Turtle valid and self-contained.

<details>
<summary>Sample answer</summary>

```turtle
@prefix :     <http://example.org/legislation#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

# Classes
:LegislativeAct   a  rdfs:Class .
:EnactmentEvent   a  rdfs:Class .
:LegislativeBody  a  rdfs:Class .

# Properties
:concerns          rdfs:domain  :EnactmentEvent ;  rdfs:range  :LegislativeAct .
:enactedBy         rdfs:domain  :EnactmentEvent ;  rdfs:range  :LegislativeBody .
:enactmentYear     rdfs:domain  :EnactmentEvent ;  rdfs:range  xsd:gYear .
:transitionPeriod  rdfs:domain  :EnactmentEvent ;  rdfs:range  xsd:integer .
:periodUnit        rdfs:domain  :EnactmentEvent ;  rdfs:range  rdfs:Literal .

# Individuals
:GDPR  a  :LegislativeAct ;
    rdfs:label  "General Data Protection Regulation (EU) 2016/679" .

:EUParliament  a  :LegislativeBody ;
    rdfs:label  "European Parliament" .

# The n-ary event node
:gdprEnactment  a  :EnactmentEvent ;
    :concerns          :GDPR ;
    :enactedBy         :EUParliament ;
    :enactmentYear     "2018"^^xsd:gYear ;
    :transitionPeriod  2 ;
    :periodUnit        "years" .
```

Key decisions:
- `:EnactmentEvent` is the intermediate node; it separates *the law* from *the act of passing it*.
- `transitionPeriod` + `periodUnit` avoids a unit-conflating literal like `"2 years"^^xsd:string`.
- The pattern is fully compatible with OWL and SPARQL — no special syntax needed.

</details>

---

## Think deeper

**Critical:** Each n-ary pattern has query trade-offs. With intermediate nodes, a SPARQL query that used to be one triple pattern (`?seller :sold ?item`) now requires a join through the event node. At scale — millions of transactions — this join is expensive. How do you decide whether the expressivity gain of an n-ary model is worth the query performance cost? What indexes would you build?

**Creative:** Can you eliminate the intermediate node entirely using property chains (lesson 10)? Sketch a design where a binary `sold` property, combined with auxiliary properties and chains, recovers some of the information an n-ary model would capture — without a reification node. Where does this break down, and what information is unrecoverable?

**Systems:** Named graphs are a natural fit for tracking provenance at scale (who said what, when). But if every n-ary fact lives in its own named graph, a dataset of 10 million facts spawns 10 million named graphs, each with its own metadata. Describe the storage and indexing implications in a triplestore like Apache Jena TDB2 or Oxigraph, and outline a graph-batching strategy that preserves provenance without creating one graph per fact.
