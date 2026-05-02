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
