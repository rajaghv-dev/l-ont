# Coding Track

Micro-step exercises using Python ontology tools. Each file teaches **one idea** through runnable code with examples drawn from 9 domains.

## Setup

```bash
# activate the venv (use .ont)
source ../.ont/bin/activate

# install dependencies (once)
pip install -r ../requirements.txt

# run any exercise
python c01-first-triple.py
```

## Tracks

### Beginner — rdflib: the atom of knowledge
| File | One idea | Time |
|---|---|---|
| [c01](c01-first-triple.py) | A fact is a triple: subject → predicate → object | 10 min |
| [c02](c02-build-a-graph.py) | A graph is a collection of triples; inspect it | 15 min |
| [c03](c03-namespaces-and-uris.py) | URIs are global names; namespaces prevent collisions | 15 min |
| [c04](c04-serialise-and-parse.py) | Same graph, three formats: Turtle / JSON-LD / RDF/XML | 15 min |
| [c05](c05-sparql-select.py) | SPARQL SELECT = pattern matching over a graph | 20 min |
| [c06](c06-sparql-filter-optional.py) | FILTER, OPTIONAL, UNION — conditional queries | 20 min |
| [c07](c07-sparql-aggregates.py) | GROUP BY, COUNT, HAVING — statistics over a graph | 20 min |

### Intermediate — OWL axioms + owlrl inference
| File | One idea | Time |
|---|---|---|
| [c08](c08-subclass-inference.py) | SubClassOf lets the reasoner derive types you never stated | 20 min |
| [c09](c09-property-characteristics.py) | Transitive / symmetric / functional — properties that reason | 20 min |
| [c10](c10-equivalent-class.py) | Equivalent class = auto-classification from conditions | 25 min |
| [c11](c11-disjointness.py) | Disjointness catches contradictions the reasoner finds | 20 min |
| [c12](c12-shacl-validation.py) | SHACL validates data; OWL infers facts — different tools | 25 min |

### Intermediate — Live data + visualisation
| File | One idea | Time |
|---|---|---|
| [c13](c13-wikidata-live.py) | Query 100 M real triples on Wikidata via SPARQLWrapper | 25 min |
| [c14](c14-property-paths.py) | Property paths: follow chains and transitive links | 20 min |
| [c15](c15-visualise-hierarchy.py) | Render a class hierarchy as an interactive graph | 20 min |

### Advanced — Alignment, reasoning, and DL theory
| File | One idea | Time |
|---|---|---|
| [c16](c16-named-graphs.py) | Named graphs (quads) let you track provenance and context | 25 min |
| [c17](c17-property-chains.py) | Property chains (owl:propertyChainAxiom) compose relations | 25 min |
| [c18](c18-reification.py) | Reification and singleton properties: when triples need metadata | 25 min |
| [c19](c19-ontology-alignment.py) | Ontology alignment: owl:equivalentClass / sameAs bridges two vocabularies | 30 min |
| [c20](c20-dl-profiles.py) | OWL 2 profiles (EL / QL / RL) and SROIQ expressivity trade-offs | 35 min |

## Domain key
Each exercise includes examples from these 9 domains (look for the domain header in comments):
`[OS/Linux]` `[HW/Chip]` `[Legal]` `[Math]` `[Physics]` `[Chemistry]` `[Medical]` `[Finance]` `[HR/Workplace]`

## References (global)
- rdflib docs: https://rdflib.readthedocs.io
- owlrl on PyPI: https://github.com/RDFLib/OWL-RL
- pyshacl: https://github.com/RDFLib/pySHACL
- SPARQLWrapper: https://sparqlwrapper.readthedocs.io
- Wikidata SPARQL: https://query.wikidata.org
- W3C OWL 2 Primer: https://www.w3.org/TR/owl2-primer/
- W3C SPARQL 1.1: https://www.w3.org/TR/sparql11-query/
- W3C SHACL: https://www.w3.org/TR/shacl/
