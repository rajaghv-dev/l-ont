# Practice 02 — Debug a Broken Ontology

**Covers:** Lessons 01–07 (identity, classes, properties, axioms, reasoning)

**Time estimate:** 30–45 minutes

---

## The scenario

You have inherited a "Product Catalogue Ontology" from a colleague who left the company. The SPARQL queries that drive the company's website are returning wrong results. Your job: find and fix the bugs.

---

## The ontology (Turtle notation)

```turtle
@prefix :    <http://shop.example.org/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:<http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

# --- Classes ---
:Product        a  owl:Class .
:PhysicalGood   a  owl:Class ;  rdfs:subClassOf  :Product .
:DigitalGood    a  owl:Class ;  rdfs:subClassOf  :Product .
:Subscription   a  owl:Class ;  rdfs:subClassOf  :Product .

# --- Properties ---
:hasWeight      a  owl:DatatypeProperty ;
                rdfs:domain  :Product ;         # BUG 1
                rdfs:range   xsd:string .        # BUG 2

:hasSKU         a  owl:DatatypeProperty ;
                rdfs:domain  :Product ;
                rdfs:range   xsd:string .

:hasSeller      a  owl:ObjectProperty ;
                rdfs:domain  :Product ;
                rdfs:range   :Seller .

:Seller         a  owl:Class .                   # defined after use — not a bug in OWL, just a style note

# --- Equivalent class axiom (supposed to define SaleItem) ---
:SaleItem       owl:equivalentClass  [
    a  owl:Restriction ;
    owl:onProperty   :hasDiscountRate ;
    owl:minCardinality  1                        # BUG 3
] .

:hasDiscountRate  a  owl:DatatypeProperty ;
                  rdfs:range  xsd:decimal .

# --- Individuals ---
:Widget_A   a  :PhysicalGood ;
            :hasWeight   "1.5kg" ;               # BUG 4
            :hasSKU      "WGT-001" ;
            :hasSeller   :SellerCorp .

:EbookXYZ   a  :DigitalGood ;
            :hasWeight   "0" ;                   # BUG 5
            :hasSKU      "EBK-042" .

:SellerCorp  a  :Seller ;
             :hasSKU     "CORP-01" .             # BUG 6

:PremiumPlan  a  :Subscription ;
              :hasDiscountRate  "0.15" .         # BUG 7
```

---

## Your task

For each bug number:
1. State what the bug is
2. Explain what goes wrong at runtime (wrong inference, wrong query result, or error)
3. Write the corrected triple(s)

<details>
<summary>Solutions</summary>

**BUG 1 — domain too broad for hasWeight:**  
`rdfs:domain :Product` means *any* product can have a weight. But digital goods and subscriptions have no physical weight. As an OWL domain axiom this won't cause an error, but it will let :EbookXYZ have a weight without a reasoner objecting. Fix: restrict domain to :PhysicalGood, or remove the domain axiom and use a SHACL constraint instead.

**BUG 2 — wrong range for hasWeight:**  
Weight is a decimal number, not a string. `rdfs:range xsd:string` means queries filtering `?weight > 1.0` will always fail (string comparison, not numeric).  
Fix: `rdfs:range xsd:decimal .`

**BUG 3 — minCardinality 1 is too weak:**  
`owl:minCardinality 1` means "has at least one discount rate" — but it doesn't say the value must be a valid rate. Also, using cardinality without a datatype restriction means even a nonsense value qualifies. Better: use `owl:someValuesFrom xsd:decimal` to require at least one *decimal* value.  
Fix:
```turtle
:SaleItem  owl:equivalentClass  [
    a  owl:Restriction ;
    owl:onProperty      :hasDiscountRate ;
    owl:someValuesFrom  xsd:decimal
] .
```

**BUG 4 — weight as a string with units embedded:**  
`:hasWeight "1.5kg"` stores the unit inside the string. This makes numeric comparison impossible.  
Fix: separate the number and the unit. Use `xsd:decimal` for the value and a separate property for the unit, or use the QUDT ontology for quantities.  
```turtle
:Widget_A  :hasWeight  "1.5"^^xsd:decimal ;
           :hasWeightUnit  :Kilogram .
```

**BUG 5 — digital good has a weight:**  
Conceptually wrong. If `hasWeight` had domain `:PhysicalGood` (Bug 1 fix), this would trigger an unintended inference that :EbookXYZ is a PhysicalGood. Remove the triple.

**BUG 6 — Seller has a SKU:**  
A Seller is not a Product; giving it a SKU is a data quality error. `hasSKU` has domain `:Product`, so a reasoner will *infer* that `:SellerCorp` is a Product — silently corrupting the type hierarchy.  
Fix: remove `:SellerCorp :hasSKU "CORP-01"` and model the seller's identifier with a different property (e.g., `:hasVendorID`).

**BUG 7 — discount rate as an untyped string:**  
`:hasDiscountRate "0.15"` stores "0.15" as a plain literal (xsd:string by default), not a decimal. The SaleItem equivalentClass axiom requires a decimal value, so the reasoner will NOT classify :PremiumPlan as a SaleItem.  
Fix: `:hasDiscountRate "0.15"^^xsd:decimal .`

</details>

---

## Reflection

After finding all 7 bugs, answer:

1. Which bug category was most common (range errors, domain errors, typing errors, cardinality errors)?
2. Which bugs would be caught at load time by a reasoner, and which would only manifest at query time?
3. What tooling or process would prevent these bugs from being introduced in the first place?

---

## Solution

### Bug 1 — Domain too broad for `:hasWeight`

**What's wrong:** `rdfs:domain :Product` allows any product — including `:DigitalGood` and `:Subscription` — to have a weight. Weight is only meaningful for physical objects.

**Impact (query time):** No error is raised; digital goods and subscriptions can carry weight values without the reasoner objecting. Worse, if a reasoner encounters a subject using `:hasWeight`, it *infers* that subject is a `:Product` — not a `:PhysicalGood` — so no type-narrowing occurs. Downstream SPARQL queries filtering `?p a :PhysicalGood` will miss goods identified only via their weight triple.

**Incorrect line:**
```turtle
rdfs:domain  :Product ;
```
**Fix:**
```turtle
:hasWeight  a  owl:DatatypeProperty ;
            rdfs:domain  :PhysicalGood ;
            rdfs:range   xsd:decimal .
```

---

### Bug 2 — Wrong range for `:hasWeight`

**What's wrong:** `rdfs:range xsd:string` declares weight as a text value. Weight is a numeric quantity and should be `xsd:decimal`.

**Impact (query time):** Any SPARQL filter using numeric comparison (`FILTER(?w > 1.0)`) will silently fail or return wrong results because string lexicographic ordering is applied instead of numeric ordering. The reasoner will not flag typed literals like `"1.5"^^xsd:decimal` as range violations; it will instead infer they are both `xsd:decimal` and `xsd:string`, producing an inconsistency in a strict DL reasoner.

**Incorrect line:**
```turtle
rdfs:range   xsd:string .
```
**Fix:**
```turtle
rdfs:range   xsd:decimal .
```

---

### Bug 3 — Cardinality restriction instead of existential restriction

**What's wrong:** `owl:minCardinality 1` is a cardinality restriction, not a value restriction. It says "has at least one `:hasDiscountRate` triple" but places no constraint on the *type* of that value. An individual with `:hasDiscountRate "banana"` would still satisfy it. It also requires attaching `owl:onDataRange` or `owl:onClass` to be meaningful in OWL 2.

**Impact (reasoning time):** The equivalentClass axiom is too weak. Individuals that should qualify as `:SaleItem` may not be classified correctly if the reasoner interprets bare `owl:minCardinality` without a typed range restriction. The intended semantics ("must have at least one decimal discount rate") is not actually expressed.

**Incorrect block:**
```turtle
:SaleItem  owl:equivalentClass  [
    a  owl:Restriction ;
    owl:onProperty   :hasDiscountRate ;
    owl:minCardinality  1
] .
```
**Fix:**
```turtle
:SaleItem  owl:equivalentClass  [
    a  owl:Restriction ;
    owl:onProperty      :hasDiscountRate ;
    owl:someValuesFrom  xsd:decimal
] .
```

---

### Bug 4 — Weight stored as a string with an embedded unit

**What's wrong:** `:hasWeight "1.5kg"` bundles the number and unit into one string literal. The range declared (after fixing Bug 2) is `xsd:decimal`; this literal is `xsd:string`, so a strict reasoner will flag a range violation. Even without a reasoner, numeric queries are impossible.

**Impact (load time + query time):** A strict OWL reasoner reports a range violation because `"1.5kg"` is not `xsd:decimal`. Queries like `FILTER(?w > 1.0)` fail; string matching (`FILTER(?w = "1.5kg")`) is fragile and locale-dependent.

**Incorrect lines:**
```turtle
:Widget_A  :hasWeight  "1.5kg" ;
```
**Fix:** Separate value from unit.
```turtle
:Widget_A  :hasWeight      "1.5"^^xsd:decimal ;
           :hasWeightUnit  :Kilogram .
```
(Define `:hasWeightUnit a owl:ObjectProperty ; rdfs:domain :PhysicalGood ; rdfs:range :UnitOfMass .` and `:Kilogram a :UnitOfMass .` alongside.)

---

### Bug 5 — Digital good assigned a weight

**What's wrong:** `:EbookXYZ a :DigitalGood` but it carries `:hasWeight "0"`. A digital good has no physical weight; giving it one is a modelling error.

**Impact (reasoning time):** After applying the Bug 1 fix (domain of `:hasWeight` is `:PhysicalGood`), a reasoner will infer `:EbookXYZ a :PhysicalGood`. Since `:PhysicalGood` and `:DigitalGood` are both subclasses of `:Product` but not declared disjoint yet, no inconsistency is raised unless you add `owl:disjointWith`. However, the implicit type pollution corrupts queries that rely on `:EbookXYZ` being only a `:DigitalGood`.

**Incorrect lines:**
```turtle
:EbookXYZ  a  :DigitalGood ;
           :hasWeight  "0" ;
```
**Fix:** Remove the weight triple entirely.
```turtle
:EbookXYZ  a       :DigitalGood ;
           :hasSKU  "EBK-042" .
```

---

### Bug 6 — Seller assigned a SKU (domain violation)

**What's wrong:** `:hasSKU` has `rdfs:domain :Product`. Assigning it to `:SellerCorp a :Seller` forces the reasoner to infer `:SellerCorp a :Product`. A seller is not a product; this silently pollutes the type hierarchy.

**Impact (reasoning time + query time):** The reasoner infers `:SellerCorp a :Product`. Queries for all products (`?p a :Product`) will now return `:SellerCorp`. Aggregations (counting products, listing SKUs) will be wrong. No error is thrown — it's a silent semantic corruption.

**Incorrect line:**
```turtle
:SellerCorp  a  :Seller ;
             :hasSKU  "CORP-01" .
```
**Fix:** Use a seller-specific identifier property.
```turtle
:hasVendorID  a  owl:DatatypeProperty ;
              rdfs:domain  :Seller ;
              rdfs:range   xsd:string .

:SellerCorp  a             :Seller ;
             :hasVendorID  "CORP-01" .
```

---

### Bug 7 — Discount rate stored as an untyped (string) literal

**What's wrong:** `:hasDiscountRate "0.15"` writes a plain literal, which defaults to `xsd:string`. The range of `:hasDiscountRate` is `xsd:decimal`, and the `:SaleItem` equivalentClass restriction requires `owl:someValuesFrom xsd:decimal`. A plain string literal does not satisfy that restriction.

**Impact (reasoning time):** `:PremiumPlan` will NOT be classified as a `:SaleItem` by the reasoner because `"0.15"` (string) ≠ `"0.15"^^xsd:decimal`. The bug is invisible in data dumps but breaks all automated classification and any SPARQL query relying on `:PremiumPlan a :SaleItem`.

**Incorrect line:**
```turtle
:PremiumPlan  :hasDiscountRate  "0.15" .
```
**Fix:**
```turtle
:PremiumPlan  a                :Subscription ;
              :hasDiscountRate  "0.15"^^xsd:decimal .
```

---

### Reflection answers

**1. Which bug category was most common?**

Typing errors dominate: Bugs 2, 4, 5, and 7 are all about incorrect or missing literal datatypes (`xsd:string` where `xsd:decimal` is required, plain literals where typed literals are needed, units embedded in strings). That is 4 out of 7 bugs. Domain errors are the second category (Bugs 1 and 6). Cardinality/restriction errors account for one bug (Bug 3).

Pattern: most ontology bugs in practice are datatype mismatches. They are easy to introduce because Turtle accepts any string literal without complaint, and hard to find because SPARQL queries silently return empty results rather than throwing errors.

**2. Load-time vs. query-time detection**

| Bug | When caught | Why |
|-----|-------------|-----|
| Bug 1 (domain too broad) | Query time | OWL domain axioms are not integrity constraints; they add inferences, not errors. A reasoner only complains if the inference creates an inconsistency. |
| Bug 2 (wrong range xsd:string) | Reasoning/query time | If literals are typed `xsd:decimal`, a strict DL reasoner raises a range violation; if they are also strings, it may infer a clash. Untyped string data passes silently. |
| Bug 3 (minCardinality instead of someValuesFrom) | Reasoning time | No error; the axiom is syntactically valid. The wrong classification only surfaces when you ask the reasoner to classify `:SaleItem` members. |
| Bug 4 (unit in string, e.g. "1.5kg") | Load/reasoning time | A strict OWL 2 reasoner that checks range against `xsd:decimal` will flag `"1.5kg"` as a range violation on load or during consistency check. |
| Bug 5 (digital good has weight) | Reasoning time | Only detectable after the Bug 1 fix adds `rdfs:domain :PhysicalGood`; then the reasoner infers an unintended type. Without disjointness axioms, no inconsistency is flagged. |
| Bug 6 (Seller has SKU) | Reasoning time | Reasoner silently infers `:SellerCorp a :Product`. Only caught by querying and noticing the seller in product lists. |
| Bug 7 (untyped decimal) | Reasoning time | Reasoner does not classify `:PremiumPlan` as `:SaleItem`. No error; just missing classification. |

**Summary:** None of these bugs crash a Turtle parser. Bugs 4 (if strictly typed) may surface during consistency checking. All others appear only at query time — wrong results, missing classifications, or corrupted type hierarchies — which is why they are dangerous in production.

**3. Tooling and process to prevent these bugs**

- **SHACL shapes** (not OWL axioms alone): OWL domain/range axioms *infer*; SHACL shapes *validate* and reject. A `sh:datatype xsd:decimal` constraint on `:hasWeight` would reject `"1.5kg"` at write time.
- **SPARQL CONSTRUCT / unit test suite**: Write a small set of SPARQL ASK queries that must return `true` (e.g., "all instances of `:hasWeight` have `xsd:decimal` values") and run them in CI on every ontology commit.
- **OWL reasoner in CI** (HermiT or Pellet): Run a full consistency check and classification on every commit. Bug 4 would surface as a range violation, Bug 6 as an unexpected inferred type.
- **Typed literals by convention**: Adopt a team rule: no bare string literals for numeric or date properties. A linter (e.g., `rdf-validate-shacl`, `pyshacl`) can enforce this automatically.
- **Disjointness axioms**: Declare `owl:disjointWith` between `:PhysicalGood`, `:DigitalGood`, and `:Subscription`. This turns the Bug 5 inference into a hard inconsistency that a reasoner will catch immediately.
