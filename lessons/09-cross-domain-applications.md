# 09 — Cross-Domain Applications

## Core idea
An ontology is a *reusable model of reality*. The same conceptual machinery — classes, properties, axioms, reasoning — applies across radically different domains because the underlying questions are universal:

- What kinds of things exist here?
- How do they relate?
- What rules govern their behaviour?
- What can we infer from what we know?

This lesson is a survey of five domains with contrasting ontological challenges. The goal is to see the *shape* of the problem across domains, so you can transfer intuitions rather than re-learning from scratch each time.

---

## Domain 1: Biology — Gene Ontology (GO)

**Problem:** ~20 000 research labs worldwide annotate genes using different terms. No shared vocabulary → no cross-study comparison.

**Ontological solution:**
- Three orthogonal hierarchies: *Molecular Function*, *Biological Process*, *Cellular Component*
- A gene product can be annotated with terms from all three simultaneously (a polyhierarchy in application)
- Evidence codes (experimental, inferred, computational) are part of the annotation model

**Key insight:** Ontologies enable *meta-analysis at scale*. Without GO, you can't answer "what biological processes are enriched in cancer genes across 10 000 studies" — the heterogeneous labels block it.

---

## Domain 2: Law — Legal Knowledge Representation

**Problem:** Statutes in different jurisdictions use different terms for the same concept. A contract valid in New York may be void in Germany. Automated systems need to reason about equivalence and conflict.

**Ontological solution:**
- LegalRuleML: represents legal rules as deontic logic (obligations, permissions, prohibitions)
- LKIF: models legal concepts as OWL classes with temporal validity
- FIBO: models financial legal entities, contracts, and instruments

**Key insight:** Law is inherently *contextual* and *temporal*. An ontology for law must model not just what is true, but when it was true, under which jurisdiction, and with what exceptions. This is one of the hardest ontology engineering challenges.

---

## Domain 3: Medicine — Clinical Terminologies

**Problem:** A diagnosis in an EHR is coded one way; billing uses a different code; research uses a third. Integrating patient records across systems requires mapping all three.

**Major ontologies/terminologies:**
- **SNOMED CT** — clinical concepts (~350 000, full OWL DL)
- **ICD-11** — WHO's disease classification (~55 000, used for billing and mortality stats)
- **LOINC** — lab tests and clinical observations
- **RxNorm** — drug names and relationships

**SNOMED ↔ ICD mapping:** The SNOMED-ICD map exists, but it's not 1:1. "Fracture of neck of femur" (SNOMED) maps to multiple ICD codes depending on whether it's open/closed, displaced, pathological. The ontology encodes the *criteria* for which code applies.

**Key insight:** Clinical ontologies are a matter of patient safety. A wrong inference (misclassifying a drug interaction as safe) can kill. This raises the bar for formal verification far above most other domains.

---

## Domain 4: AI & Knowledge Graphs

**Problem:** LLMs have broad world knowledge but no formal structure — they can't reliably answer "what companies are subsidiaries of X" or "which drugs interact with Y" from internal weights alone. Knowledge graphs provide structured, verifiable facts.

**Architecture:**
```
LLM  ←→  Retrieval  ←→  Knowledge Graph (RDF/OWL)
```
- The LLM generates questions; the KG answers them with provenance
- The KG corrects hallucinations by providing grounded facts
- Ontology reasoning infers implicit facts the KG doesn't explicitly store

**Wikidata + Wikipedia:** Wikidata provides the structured spine; Wikipedia provides the textual context. Combining them is the foundation of most large-scale knowledge-graph-augmented LLM systems.

**Key insight:** Ontologies make AI *auditable*. A fact derived from an OWL axiom chain can be explained step-by-step. A fact from a neural network cannot. The combination of both is more powerful and more trustworthy than either alone.

---

## Domain 5: Enterprise Data — Data Mesh & Semantic Layer

**Problem:** A large company has hundreds of databases, each with local terminology. "Customer" means different things in CRM, billing, and logistics. Cross-department analytics are impossible without a shared model.

**Ontological solution:**
- A **corporate ontology** defines canonical terms: what is a Customer, what is a Product, what constitutes an Order
- Each database maps its local schema to the canonical ontology using **R2RML** (Relational-to-RDF mapping)
- Analytics queries run over the unified RDF view, with SPARQL or SPARQL-to-SQL translation

**Key insight:** The ontology becomes the *contract* between data producers and consumers — a semantically-rich schema that evolves through governance rather than by one team's decree.

---

## Practice

**Exercise — cross-domain transfer:**

1. Pick any two domains from the five above.
2. Identify one modelling challenge they share (same underlying problem, different surface form).
3. Describe how a solution developed in one domain could be adapted for the other.

<details>
<summary>Sample answer (Biology ↔ Law)</summary>

**Shared challenge:** Temporal validity. A gene annotation may be retracted when new evidence emerges (GO uses "obsolete" terms). A legal rule may be repealed or superseded (LKIF uses temporal intervals).

**Transfer:** GO's annotation model includes an *evidence code* and a *reference* (the paper that supports the annotation). This could be adapted for legal ontologies: every legal assertion could carry a `legalBasis` property (the statute or case that establishes it) and a `validFrom/validTo` interval. When a statute is amended, only assertions citing that statute need to be re-evaluated — the ontology's structure makes the impact local and traceable.

</details>

---

## Think deeper

**Critical:** Five of the most important ontologies (GO, SNOMED, FIBO, Wikidata, Schema.org) are each controlled by a different type of organisation (academic consortium, UK NHS/NLM, financial industry body, Wikimedia Foundation, W3C/tech companies). How does governance structure shape the ontology's design choices, update cadence, and bias?

**Creative:** Design a "meta-ontology" — an ontology that describes other ontologies. What properties would an ontology-as-an-entity have? How would you represent mappings, versions, governance bodies, and known limitations? What would you be able to reason about at this meta-level?

**Systems:** You are the Chief Data Officer of a hospital system merging with another hospital system. Each has its own clinical ontology (one SNOMED-based, one ICD-only). You have 18 months to achieve semantic interoperability before the IT systems merge. Design the programme — what do you do in months 1–3, 4–9, 10–18? What are the highest-risk failure points?
