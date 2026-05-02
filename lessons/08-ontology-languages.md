# 08 — Ontology Languages: RDF, OWL, SPARQL

## Core idea
Ontologies need *syntax* — a format for writing them down so machines can read them.  
The W3C stack has three layers, each building on the last:

```
SPARQL  ──── query language (ask questions)
  OWL   ──── ontology language (define axioms)
  RDF   ──── data model (represent triples)
```

You cannot skip layers: OWL axioms are expressed in RDF; SPARQL queries run over RDF graphs that may contain OWL ontologies.

---

## Intuition pump
**RDF** is the paper. Every fact is a sentence with exactly three parts: subject–predicate–object. All knowledge is a collection of these sentences.  
**OWL** is the grammar book. It tells you what kinds of sentences are meaningful and what you can conclude from them.  
**SPARQL** is the question you ask. It pattern-matches against the paper to find answers.

---

## Formal view

### RDF — the triple model

Every statement is a triple: `(subject, predicate, object)`

```turtle
# Turtle syntax — the most readable RDF format
@prefix :  <http://example.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:Alice  :name     "Alice Chen" ;
        :age      34 ;
        :worksFor :Acme .

:Acme   :name     "Acme Corp" ;
        :founded  "1995"^^xsd:gYear .
```

Everything is a **URI** or a **literal**. URIs are global identifiers — they prevent naming conflicts across organisations.

### OWL — axioms in RDF

OWL is just a vocabulary of RDF predicates with formal semantics:

```turtle
:Employee  a  owl:Class ;
           rdfs:subClassOf  :Person ;
           rdfs:subClassOf  [
               owl:onProperty  :worksFor ;
               owl:someValuesFrom  :Organisation
           ] .
```

**OWL serialisations:** Turtle (readable), RDF/XML (legacy), JSON-LD (web-friendly), OWL/XML (verbose but unambiguous), Manchester Syntax (human-readable, used in Protégé).

### SPARQL — pattern matching over graphs

```sparql
PREFIX : <http://example.org/>

SELECT ?person ?company WHERE {
    ?person  a         :Employee ;
             :worksFor  ?company .
    ?company a         :Organisation .
    FILTER NOT EXISTS { ?person :salary ?s . FILTER(?s < 0) }
}
```

Key clauses:
- `SELECT` — what to return
- `WHERE` — graph pattern to match
- `FILTER` — conditions on matched values
- `OPTIONAL` — left join (return even if the pattern doesn't match)
- `UNION` — combine patterns
- `CONSTRUCT` — return a new graph, not a table
- `ASK` — boolean: does any match exist?
- `INSERT/DELETE` — SPARQL Update (modify the graph)

---

## Cross-domain

**Linked Open Data (DBpedia, Wikidata)** — Wikidata exposes ~100 million triples as RDF. A SPARQL query can ask: "Give me all Nobel Prize winners in physics who were born in Europe after 1950 and are still alive." No relational database needed — just graph pattern matching over a public SPARQL endpoint.

**Enterprise data integration (Pharma)** — Large pharmaceutical companies (Roche, Pfizer) use RDF/OWL as a semantic layer over their heterogeneous databases. Instead of ETL pipelines between each pair of systems, each system maps its data to a shared RDF model, and SPARQL queries traverse the unified graph. The ontology is the integration contract.

---

## Practice

**Exercise:** Write SPARQL queries for a university knowledge graph. Assume these triples exist (write them first as RDF Turtle, then write the queries):

1. Find all students enrolled in more than 3 courses.
2. Find all professors who teach a course that Alice is enrolled in.
3. Find any student who is also listed as a professor (a data quality check).

<details>
<summary>Sample answer</summary>

**RDF data (sample):**
```turtle
:Alice  a  :Student ;  :enrolledIn  :CS101, :CS102, :MATH201, :PHIL101 .
:Bob    a  :Student ;  :enrolledIn  :CS101 .
:Prof_Smith  a  :Professor ;  :teaches  :CS101 .
```

**Query 1 — students in more than 3 courses:**
```sparql
SELECT ?student (COUNT(?course) AS ?count) WHERE {
    ?student  a          :Student ;
              :enrolledIn  ?course .
} GROUP BY ?student
HAVING (COUNT(?course) > 3)
```

**Query 2 — professors teaching Alice's courses:**
```sparql
SELECT DISTINCT ?professor WHERE {
    :Alice       :enrolledIn  ?course .
    ?professor   :teaches      ?course ;
                 a             :Professor .
}
```

**Query 3 — student who is also a professor (data quality):**
```sparql
SELECT ?person WHERE {
    ?person  a  :Student ;
             a  :Professor .
}
```
(Returns results only if someone is typed as both — a data anomaly to investigate.)

</details>

---

## Think deeper

**Critical:** URIs are global but HTTP-resolvable URIs depend on servers staying up. When an ontology's URI namespace goes offline (the organisation shuts down, the domain expires), all links to it break. What does this mean for the long-term reliability of linked data infrastructure?

**Creative:** JSON-LD lets you embed RDF semantics in ordinary JSON by adding a `@context`. Design a `@context` for a restaurant reservation API response so that the same JSON can be consumed both by a JS frontend (ignoring context) and by a semantic reasoner (reading context). What are the design tensions?

**Systems:** A SPARQL endpoint over a large graph (billions of triples) can be slow for complex joins. Design a tiered query architecture: what queries should be answered by cached materialized views, what by a graph database index, and what by the full SPARQL engine? What signals tell you a query belongs in which tier?
