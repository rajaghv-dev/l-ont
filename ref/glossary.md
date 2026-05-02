# Glossary

Core terms, defined precisely but briefly. Use this as a quick lookup.

---

## A

**Axiom** — a logical statement that is always true in a given ontology. Axioms enable inference; violating them makes an ontology inconsistent. (Compare: constraint.)

**ABox** — the "Assertional Box": the set of facts about individuals (instances) in an ontology. Paired with TBox.

## B

**BFO (Basic Formal Ontology)** — a top-level (upper) ontology from University at Buffalo. Divides reality into continuants and occurrents. Used as a foundation in biomedical ontologies (OBO Foundry).

## C

**Class** — a named set of individuals sharing a common description. Classes are defined by necessary conditions (subClassOf) or necessary and sufficient conditions (equivalentClass).

**Closed World Assumption (CWA)** — if a fact is not stated, it is false. Default in relational databases. Contrast: Open World Assumption.

**Constraint** — a rule that data must satisfy, checked by a validator (e.g., SHACL). Does not enable inference. (Compare: axiom.)

**Continuant** — a thing that exists entirely at any point in time (a person, a rock). Contrasts with occurrent. Formalised in BFO.

## D

**Datatype property** — a property whose value is a literal (string, integer, date, etc.), not an individual. Contrasts with object property.

**Description Logic (DL)** — the family of formal logics underlying OWL. Balances expressivity and decidability. OWL DL corresponds to SROIQ(D).

**DOLCE (Descriptive Ontology for Linguistic and Cognitive Engineering)** — an upper ontology focused on cognitive categories. Provides rigorous distinctions for endurants, perdurants, qualities, and regions.

## E

**Equivalent class** — two classes with identical membership. `A ≡ B` means A and B are defined by the same conditions. Enables bidirectional inference.

**Entity** — a discrete, identifiable thing in a domain. Can be physical, abstract, or social.

## I

**Individual** — a specific, named instance of one or more classes. The atomic unit in OWL's ABox.

**Inference** — deriving new facts logically entailed by existing facts and axioms, without asserting them explicitly.

**IRI (Internationalised Resource Identifier)** — the global, URI-based identifier for every named entity in RDF/OWL. Prevents naming conflicts across organisations.

## K

**Knowledge graph** — a graph-structured knowledge base combining RDF triples (data) with OWL axioms (semantics). Examples: Wikidata, Google Knowledge Graph, DBpedia.

## M

**Mereology** — the study of part-whole relations. Key properties: `partOf` (transitive), `hasPart`. Distinct from the subClassOf relation.

## N

**Namespace** — the URI prefix that scopes a set of terms to prevent name collisions. E.g., `http://schema.org/` is Schema.org's namespace.

## O

**Object property** — a property whose value is another individual (a named entity in the graph). Contrasts with datatype property.

**Occurrent** — a thing that unfolds over time (an event, a process). Contrasts with continuant. Formalised in BFO.

**OWA (Open World Assumption)** — if a fact is not stated, it may still be true. Default in OWL. Contrasts with Closed World Assumption.

**OWL (Web Ontology Language)** — the W3C standard for writing ontologies. Built on RDF. Profiles: OWL 2 Full, DL, EL, QL, RL.

## P

**Polyhierarchy** — a hierarchy where a class can have more than one parent. Enables a concept to be classified from multiple perspectives simultaneously.

**Property** — a relation between two entities (object property) or between an entity and a value (datatype property). Properties have domain, range, and optional characteristics.

**Punning** — treating the same IRI as both a class and an individual in OWL 2. Allows a class (e.g., `Dog`) to also be an individual (e.g., a member of `Species`). Can cause confusion.

## R

**RDF (Resource Description Framework)** — the W3C data model for the web. All knowledge is expressed as subject–predicate–object triples. Foundation of the semantic web stack.

**Reasoner** — software that applies DL inference rules to an ontology to derive implicit facts, check consistency, and classify. Examples: Pellet, HermiT, ELK.

**Reification** — turning a relation into an individual so that metadata (time, context, certainty) can be attached to it. Required for n-ary relations in OWL.

**Role** — what an individual *plays* in a specific relational context, distinct from its intrinsic type. A Person plays the role of Employee in an employment relation.

## S

**SHACL (Shapes Constraint Language)** — a W3C language for validating RDF data against constraints. Complements OWL (axioms for inference; SHACL for validation).

**SPARQL** — the W3C query language for RDF. Supports SELECT, CONSTRUCT, ASK, DESCRIBE, and UPDATE forms. Pattern-matches over triples.

**Subclass (rdfs:subClassOf)** — a necessary condition: every member of A is a member of B. Gives A all of B's inferred properties. Does not imply that A and B are equivalent.

## T

**TBox** — the "Terminological Box": the set of class definitions and axioms in an ontology. Describes the domain vocabulary. Paired with ABox.

**Taxonomy** — a hierarchical classification using only subClassOf (is-a) relations. A tree (or lattice if multiple parents are allowed). A simplified ontology.

**Turtle** — a compact, human-readable syntax for writing RDF triples. File extension `.ttl`.

## U

**UNA (Unique Name Assumption)** — different names always refer to different individuals. Default in databases. NOT the default in OWL (you must assert `owl:differentFrom` to guarantee distinctness).

**Upper ontology (foundational ontology)** — an ontology of the most general concepts (thing, event, property, relation) used as a shared backbone for domain ontologies. Examples: BFO, DOLCE, SUMO.

## W

**Wikidata** — a free, collaborative knowledge graph maintained by Wikimedia Foundation. ~100 M items, RDF-accessible via a public SPARQL endpoint. Each entity has a stable QID (e.g., Q42 = Douglas Adams).
