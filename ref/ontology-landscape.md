# The Ontology Landscape

A map of major ontologies, tools, and standards. Use this to orient yourself and find entry points for different domains.

---

## Upper (Foundational) Ontologies

These provide the most general concepts — the "physics layer" that domain ontologies sit on.

| Ontology | Organisation | Key distinctions | Best for |
|---|---|---|---|
| **BFO** (Basic Formal Ontology) | Univ. at Buffalo | continuant/occurrent, independent/dependent | Scientific, biomedical |
| **DOLCE** | LOA-ISTC CNR | endurant/perdurant, quality/region | Cognitive, linguistic |
| **SUMO** (Suggested Upper Merged) | Teknowledge / IEEE | 1000+ top concepts, links to WordNet | General-purpose NLP |
| **UFO** (Unified Foundational) | Univ. of Campinas | rigorous role/type separation | Enterprise modelling |
| **GFO** (General Formal Ontology) | Univ. Leipzig | levels of reality, time | Scientific knowledge |

---

## Biomedical Ontologies

| Ontology | Scope | Size | Format |
|---|---|---|---|
| **GO** (Gene Ontology) | Gene functions, processes, cellular components | ~40 000 terms | OBO / OWL |
| **SNOMED CT** | Clinical concepts, diagnoses, procedures | ~350 000 concepts | OWL EL |
| **ICD-11** | Disease classification (WHO) | ~55 000 codes | OWL / JSON |
| **LOINC** | Lab tests, clinical observations | ~90 000 terms | CSV / OWL |
| **RxNorm** | Drug names, ingredients, relationships | ~100 000 concepts | OWL / RRF |
| **ChEBI** | Chemical entities of biological interest | ~60 000 entities | OBO / OWL |
| **FMA** (Foundational Model of Anatomy) | Human anatomy | ~75 000 classes | OWL |
| **HPO** (Human Phenotype Ontology) | Phenotypic abnormalities | ~17 000 terms | OBO / OWL |

All above (except SNOMED, ICD) are part of the **OBO Foundry** — an open-access, BFO-aligned collection.

---

## Legal & Financial Ontologies

| Ontology | Scope | Maintained by |
|---|---|---|
| **FIBO** | Financial instruments, entities, contracts | EDM Council |
| **LKIF** | Legal knowledge, norms, rules | ESTRELLA project |
| **LegalRuleML** | Deontic logic for legal rules | OASIS |
| **GLEIF LEI** | Legal Entity Identifiers as RDF | GLEIF |

---

## General-Purpose Knowledge Graphs

| Resource | Scale | Access | Key use |
|---|---|---|---|
| **Wikidata** | ~100 M items | SPARQL endpoint, API | Broad factual knowledge |
| **DBpedia** | ~5 M entities | SPARQL endpoint | Wikipedia as RDF |
| **Schema.org** | ~800 types, ~1500 properties | Embedded JSON-LD | Web markup |
| **Cyc / OpenCyc** | ~300 000 concepts | API | Common-sense reasoning |

---

## Domain Ontologies (sample)

| Domain | Ontology | Notes |
|---|---|---|
| Geospatial | **GeoSPARQL**, **GeoNames** | Topological relations |
| Time | **OWL-Time** (W3C) | Intervals, instants, durations |
| Provenance | **PROV-O** (W3C) | Who created/used/derived what |
| Events | **LODE**, **Event Ontology** | Occurrents on the web |
| Music | **Music Ontology** | Works, performances, releases |
| Food | **FoodOn** (OBO Foundry) | Food products, processes |
| Science | **IAO** (Information Artefact Ontology) | Documents, data, evidence |
| E-commerce | **GoodRelations**, **Schema.org/Product** | Products, offers, prices |

---

## Tools

### Ontology editors
| Tool | Language | Best for |
|---|---|---|
| **Protégé** (Stanford) | Java, desktop | Full OWL 2 authoring, reasoning |
| **TopBraid Composer** | Java, desktop | Enterprise, SHACL |
| **Fluent Editor** | Desktop | Natural-language-like Manchester syntax |
| **WebProtégé** | Web | Collaborative editing |

### Reasoners
| Reasoner | Profile | Speed | Notes |
|---|---|---|---|
| **HermiT** | OWL 2 DL | Medium | Ships with Protégé |
| **Pellet** | OWL 2 DL | Medium | Incremental reasoning |
| **FaCT++** | OWL 2 DL | Fast | C++ implementation |
| **ELK** | OWL 2 EL | Very fast | For SNOMED-scale |
| **Whelk** | OWL 2 EL | Fast | JVM, incremental |

### Triple stores (graph databases)
| Store | Scale | Notes |
|---|---|---|
| **Apache Jena / Fuseki** | Medium | Open source, SPARQL server |
| **GraphDB** (Ontotext) | Large | Commercial + free tier |
| **Stardog** | Large | Enterprise, SHACL, reasoning |
| **Blazegraph** | Very large | Powers Wikidata's SPARQL |
| **Virtuoso** | Very large | Powers DBpedia |
| **Amazon Neptune** | Cloud | AWS managed |
| **Oxigraph** | Small-Medium | Rust, embeddable |

### Mapping & integration
| Tool | Purpose |
|---|---|
| **R2RML / RML** | Map relational databases to RDF |
| **YARRRML** | Human-friendly RML syntax |
| **ROBOT** | OBO ontology building pipeline |
| **SSSOM** | Simple Standard for Sharing Ontological Mappings |

---

## Standards timeline

```
1999  RDF 1.0 (W3C)
2001  OWL 1.0 (W3C)
2004  OWL 1.0 finalised
2008  SPARQL 1.0 (W3C)
2009  OWL 2 (W3C) — adds profiles EL/QL/RL, property chains
2012  SPARQL 1.1 (W3C) — aggregates, update, federation
2014  RDF 1.1 (W3C) — datasets, Turtle finalised
2017  SHACL (W3C) — constraint validation
2019  SPARQL-star / RDF-star (community draft)
2023  RDF 1.2 / OWL 2.1 (in progress)
```
