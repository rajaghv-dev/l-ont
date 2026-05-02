# SPARQL 1.1 Cheat Sheet

---

## Prefixes

```sparql
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl:  <http://www.w3.org/2002/07/owl#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
PREFIX :     <http://example.org/>
```

---

## Query forms

```sparql
# SELECT — return a table
SELECT ?var1 ?var2 WHERE { ... }

# SELECT DISTINCT — deduplicate rows
SELECT DISTINCT ?x WHERE { ... }

# ASK — boolean: does any match exist?
ASK { :Alice a :Employee . }

# CONSTRUCT — return a new graph
CONSTRUCT { ?s :label ?name } WHERE { ?s rdfs:label ?name }

# DESCRIBE — return all triples about a resource
DESCRIBE :Alice
```

---

## WHERE clause patterns

```sparql
WHERE {
    # Basic triple pattern
    ?person  a          :Employee ;
             :worksFor   ?org .

    # OPTIONAL (left join — return even if block doesn't match)
    OPTIONAL { ?person :salary ?sal . }

    # FILTER
    FILTER (?sal > 50000)
    FILTER (lang(?label) = "en")
    FILTER regex(?name, "^A", "i")

    # UNION
    { ?p a :Manager } UNION { ?p a :Director }

    # NOT EXISTS
    FILTER NOT EXISTS { ?person :hasDisciplinaryRecord ?r }

    # EXISTS
    FILTER EXISTS { ?person :manages ?team }

    # BIND — assign a variable
    BIND (CONCAT(?first, " ", ?last) AS ?fullName)

    # VALUES — inline data
    VALUES ?type { :Manager :Director :VP }
}
```

---

## Aggregates and GROUP BY

```sparql
SELECT ?org (COUNT(?emp) AS ?empCount) (AVG(?sal) AS ?avgSalary)
WHERE {
    ?emp  :worksFor  ?org ;
          :salary    ?sal .
}
GROUP BY ?org
HAVING (COUNT(?emp) > 10)
ORDER BY DESC(?avgSalary)
LIMIT 20
OFFSET 0
```

---

## Property paths

```sparql
# Direct property
?a :worksFor ?b

# One or more (transitive+)
?a :locatedIn+ ?region

# Zero or more (transitive*)
?a :locatedIn* ?region       # includes ?a itself

# Zero or one (optional step)
?a :locatedIn? ?region

# Sequence
?a (:worksFor/:locatedIn) ?country

# Alternation
?a (:worksFor|:contractsWith) ?org

# Inverse
?b ^:worksFor ?a             # same as ?a :worksFor ?b

# Negated property set
?a !(rdf:type|rdfs:label) ?b   # any property except rdf:type and rdfs:label
```

---

## SPARQL Update (SPARQL 1.1)

```sparql
# INSERT data
INSERT DATA {
    :Alice  :salary  75000 .
}

# DELETE data
DELETE DATA {
    :Alice  :salary  70000 .
}

# DELETE/INSERT (update)
DELETE { ?p :salary ?old }
INSERT { ?p :salary ?new }
WHERE  {
    ?p  :salary  ?old .
    BIND (?old * 1.1 AS ?new)
}

# CLEAR graph
CLEAR GRAPH <http://example.org/graph1>
```

---

## Named graphs

```sparql
# Query a specific named graph
SELECT * FROM <http://example.org/graph1> WHERE { ?s ?p ?o }

# Query across all graphs
SELECT * FROM NAMED <http://example.org/graph1>
             FROM NAMED <http://example.org/graph2>
WHERE {
    GRAPH ?g { ?s :worksFor ?o }
}
```

---

## Useful functions

| Function | Description |
|---|---|
| `STR(?x)` | Literal string value |
| `LANG(?x)` | Language tag of a literal |
| `DATATYPE(?x)` | Datatype IRI of a literal |
| `IRI(?str)` | Construct an IRI from a string |
| `CONCAT(?a, ?b)` | String concatenation |
| `STRLEN(?s)` | String length |
| `SUBSTR(?s, start, len)` | Substring |
| `UCASE(?s)` / `LCASE(?s)` | Case conversion |
| `regex(?s, pattern)` | Regex match |
| `NOW()` | Current datetime |
| `YEAR(?d)` / `MONTH(?d)` / `DAY(?d)` | Date parts |
| `ABS(?n)` / `ROUND(?n)` / `CEIL(?n)` / `FLOOR(?n)` | Numeric |
| `COALESCE(?a, ?b, ...)` | First non-null value |
| `IF(cond, then, else)` | Conditional |
| `isIRI(?x)` / `isLiteral(?x)` / `isBlank(?x)` | Type tests |

---

## Public endpoints

| Dataset | Endpoint |
|---|---|
| Wikidata | `https://query.wikidata.org/sparql` |
| DBpedia | `https://dbpedia.org/sparql` |
| UniProt | `https://sparql.uniprot.org/sparql` |
| LinkedGeoData | `http://linkedgeodata.org/sparql` |
