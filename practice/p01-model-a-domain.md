# Practice 01 — Model a Domain from Scratch

**Covers:** Lessons 00–05 (entities, classes, properties, relations, hierarchies)

**Time estimate:** 45–60 minutes

---

## The challenge

Choose **one** of the domains below and build a small but coherent ontology for it. Do not look at any existing ontology for the domain until after you finish.

**Domains (pick one):**
- A recipe website
- A city's public transit network
- A software repository (like GitHub)
- A hospital ward
- A music venue's event booking system

---

## What to produce

Work through these steps in order. Write your answers in plain English first, then in pseudo-Turtle (informal notation is fine).

### Step 1 — Scope statement (5 min)
Write 2–3 sentences: what questions should this ontology be able to answer? What is *out of scope*?

### Step 2 — Entity inventory (10 min)
List 8–12 key entities (things that exist in this domain). Separate them into:
- **Continuants** — things that persist through time (people, objects, locations)
- **Occurrents** — things that happen or unfold (events, processes, states)

### Step 3 — Class hierarchy (15 min)
Organise your entities into a 2–4 level class hierarchy. Identify:
- At least one place where multiple inheritance is appropriate
- At least one is-a vs. is-part-of distinction you need to get right

### Step 4 — Properties (10 min)
Define:
- 3 object properties (with domain, range, and any characteristics)
- 2 datatype properties (with datatype)

### Step 5 — Axioms (10 min)
Write:
- 1 equivalent-class definition (necessary and sufficient conditions)
- 1 disjointness axiom
- 1 cardinality constraint

### Step 6 — Sample individuals (5 min)
Instantiate 3–4 individuals with enough properties that a reasoner could classify at least one of them automatically.

### Step 7 — Reflection (10 min)
Answer:
1. What was the hardest modelling decision you made? What were the alternatives?
2. What assumption does your hierarchy encode that you weren't sure about?
3. Which question from your scope statement would be hardest to answer with a SPARQL query over your ontology, and why?

---

## Scoring yourself

After finishing, check your work against these criteria:

| Criterion | Check |
|---|---|
| Scope is specific enough to guide design choices | |
| Is-a and is-part-of are not confused | |
| Object and datatype properties are distinct | |
| At least one equivalent-class axiom enables inference | |
| Sample individuals could be auto-classified by a reasoner | |
| Reflection identifies a genuine design tension, not just a summary | |

---

## Solution

**Domain chosen: Recipe Website**

The recipe domain turns out to be rich enough: it straddles tangible objects (ingredients, kitchen tools), abstract plans (recipes as instructions), and processes (cooking steps). It also has interesting multiple-inheritance opportunities (a `SeasonedDish` is both a `Dish` and has property overlap with `Condiment`) and real cardinality puzzles.

Namespace prefixes used throughout:

```
@prefix rcp:  <http://example.org/recipe#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
```

---

### Step 1 — Scope statement

This ontology represents the knowledge needed to **browse, search, and compare recipes on a cooking website**. It should answer questions like: *Which recipes can I make with eggs and no dairy? What is the preparation time for all vegan pasta dishes? Which chef published more than ten dessert recipes?*

Out of scope: nutritional biochemistry (macro/micro-nutrient metabolism), supply chain provenance of ingredients, restaurant ordering, and user account management beyond author identity.

---

### Step 2 — Entity inventory

**Continuants** (persist through time; exist wholly at any snapshot):

| Entity | Notes |
|---|---|
| `Recipe` | The abstract plan/document — persists as a published artifact |
| `Ingredient` | A food substance used in recipes (e.g., "all-purpose flour") |
| `Dish` | The physical food item that results from executing a recipe |
| `CookingTool` | Persistent equipment: pan, oven, blender |
| `Author` | A person or organization that publishes recipes |
| `DietaryTag` | A reusable classification label (Vegan, Gluten-Free, …) |
| `MeasurementUnit` | Persistent unit type (gram, cup, teaspoon) |

**Occurrents** (unfold over time; only exist as processes or events):

| Entity | Notes |
|---|---|
| `CookingStep` | One instruction within a recipe — an ordered action |
| `CookingSession` | An actual execution of a recipe by a real person at a real time |
| `PreparationPhase` | A sub-process within a CookingSession (prep vs. cook vs. rest) |
| `PublicationEvent` | The event of posting/updating a recipe on the site |

Total: 11 entities (7 continuants, 4 occurrents).

---

### Step 3 — Class hierarchy

```
owl:Thing
├── rcp:InformationArtifact                    # abstract descriptions
│   └── rcp:Recipe                             # is-a InformationArtifact
│       ├── rcp:SingleServingRecipe            # is-a Recipe (yield = 1)
│       └── rcp:BatchRecipe                   # is-a Recipe (yield > 1)
│
├── rcp:PhysicalSubstance
│   └── rcp:Ingredient                        # is-a PhysicalSubstance
│       ├── rcp:Spice                          # is-a Ingredient
│       ├── rcp:Produce                        # is-a Ingredient (fruit/veg)
│       └── rcp:DairyProduct                  # is-a Ingredient
│
├── rcp:PhysicalObject
│   ├── rcp:CookingTool                        # is-a PhysicalObject
│   │   ├── rcp:HeatSource                     # is-a CookingTool (oven, hob)
│   │   └── rcp:HandTool                       # is-a CookingTool (knife, whisk)
│   └── rcp:Dish                               # is-a PhysicalObject
│       ├── rcp:BakedGood                      # is-a Dish
│       └── rcp:Sauce                          # is-a Dish
│
├── rcp:Agent
│   └── rcp:Author                             # is-a Agent
│
├── rcp:DescriptorConcept
│   ├── rcp:DietaryTag                         # is-a DescriptorConcept
│   └── rcp:MeasurementUnit                    # is-a DescriptorConcept
│
└── rcp:Process                                # occurrents
    ├── rcp:CookingSession                     # is-a Process
    │   └── rcp:PreparationPhase              # is-part-of CookingSession (not is-a!)
    ├── rcp:CookingStep                        # is-a Process
    └── rcp:PublicationEvent                  # is-a Process
```

**Multiple inheritance example:**
`rcp:SpicedSauce` is-a `rcp:Sauce` AND is-a `rcp:Spice`-containing dish. Rather than force this into a single branch, a `SpicedSauce` individual can be typed as both `rcp:Sauce` and carry a `rcp:usesIngredient` restriction on `rcp:Spice`. If we wanted a named class: `SpicedSauce ≡ Sauce ⊓ (∃ usesIngredient.Spice)` — that is multiple-inheritance through intersection.

**is-a vs. is-part-of distinction:**
A `CookingStep` is-part-of a `Recipe` (the step only makes sense relative to that recipe plan; remove the recipe and the step has no identity). It is NOT is-a Recipe. Similarly, `PreparationPhase` is-part-of `CookingSession`, not a subclass of it.

---

### Step 4 — Properties

**Object properties:**

| Property | Domain | Range | Characteristics |
|---|---|---|---|
| `rcp:hasIngredient` | `rcp:Recipe` | `rcp:Ingredient` | — (not functional; a recipe uses many ingredients) |
| `rcp:authoredBy` | `rcp:Recipe` | `rcp:Author` | Functional (each recipe has exactly one canonical author on this site); Inverse: `rcp:authored` |
| `rcp:realises` | `rcp:CookingSession` | `rcp:Recipe` | Functional (a session executes one recipe at a time) |

**Datatype properties:**

| Property | Domain | Datatype | Notes |
|---|---|---|---|
| `rcp:prepTimeMinutes` | `rcp:Recipe` | `xsd:nonNegativeInteger` | Total preparation time in minutes |
| `rcp:servingYield` | `rcp:Recipe` | `xsd:positiveInteger` | Number of servings the recipe produces |

---

### Step 5 — Axioms

**Equivalent-class definition (necessary and sufficient conditions):**

A `VeganRecipe` is exactly a Recipe that uses only ingredients which are not animal-derived. We encode this by stipulating that every ingredient is tagged with dietary status, and `VeganIngredient` is a defined class:

```manchester
Class: rcp:VeganRecipe
  EquivalentTo:
    rcp:Recipe
    and (rcp:hasIngredient only rcp:VeganIngredient)
```

This lets a reasoner automatically classify any Recipe whose `hasIngredient` values all belong to `VeganIngredient` as a `VeganRecipe` — inference without manual tagging.

**Disjointness axiom:**

`BakedGood` and `Sauce` are disjoint subclasses of `Dish`. No individual can be both a finished baked good and a sauce.

```turtle
rcp:BakedGood owl:disjointWith rcp:Sauce .
```

(A recipe *for* bread sauce is a `Recipe` that produces a `Sauce`; the sauce product is not also a `BakedGood`.)

**Cardinality constraint:**

Every `Recipe` must have at least two `CookingStep`s (a single-step recipe is a trivial wrapper, not a real recipe on this site) and at most 40.

```manchester
Class: rcp:Recipe
  SubClassOf:
    rcp:hasCookingStep min 2 rcp:CookingStep,
    rcp:hasCookingStep max 40 rcp:CookingStep
```

---

### Step 6 — Sample individuals

```turtle
# ── Authors ──────────────────────────────────────────────────────────────────

rcp:author_Yuki
    a rcp:Author ;
    rdfs:label "Yuki Tanaka" .

# ── Ingredients ──────────────────────────────────────────────────────────────

rcp:ingr_SesameOil
    a rcp:Spice, rcp:VeganIngredient ;
    rdfs:label "Sesame oil" .

rcp:ingr_Tofu
    a rcp:Ingredient, rcp:VeganIngredient ;
    rdfs:label "Firm tofu" .

rcp:ingr_Honey
    a rcp:Ingredient ;               # NOT VeganIngredient — animal product
    rdfs:label "Honey" .

# ── Recipes ──────────────────────────────────────────────────────────────────

rcp:recipe_MisoGlazedTofu
    a rcp:Recipe ;
    rdfs:label "Miso-glazed tofu" ;
    rcp:authoredBy rcp:author_Yuki ;
    rcp:hasIngredient rcp:ingr_SesameOil, rcp:ingr_Tofu ;
    rcp:prepTimeMinutes 20 ;
    rcp:servingYield 2 .

# A reasoner can infer rcp:recipe_MisoGlazedTofu a rcp:VeganRecipe
# because every hasIngredient value belongs to rcp:VeganIngredient.

rcp:recipe_HoneyGlazedSalmon
    a rcp:Recipe ;
    rdfs:label "Honey-glazed salmon" ;
    rcp:authoredBy rcp:author_Yuki ;
    rcp:hasIngredient rcp:ingr_Honey ;   # includes non-vegan ingredient
    rcp:prepTimeMinutes 35 ;
    rcp:servingYield 4 .

# A reasoner will NOT classify this as VeganRecipe — correct.
```

---

### Step 7 — Reflection

**1. Hardest modelling decision: Recipe as document vs. Recipe as plan vs. Recipe as dish**

The word "recipe" conflates three distinct things:
- The *document* (text + images on a web page — an `InformationArtifact`)
- The *plan* (the abstract procedure, independent of any particular web page)
- The *dish* that results from executing the plan

I chose to model `Recipe` as an `InformationArtifact` (the published web page/document), with `Dish` as the physical product and `CookingSession` as the execution event. The alternative was a FRBR-style decomposition (Work / Expression / Manifestation / Item) which is more principled but far too heavy for a recipe site. The main cost of my choice: two recipes that are "the same dish" (e.g., a US and a UK version of carbonara) are modelled as separate `Recipe` instances with no explicit link between them — I'd need a `rcp:sameAs` or `rcp:variantOf` property to represent that relationship.

**2. Questionable assumption encoded in the hierarchy**

I placed `MeasurementUnit` under `DescriptorConcept` and kept it separate from `Ingredient`. This assumes that a unit (e.g., "cup") is a reusable descriptor, not a property of an ingredient. In practice, "1 cup of flour" is a composite: an ingredient + a quantity + a unit. The cleaner model uses a **QuantifiedIngredient** reification class (blank node or named individual: `_:qi1 a rcp:QuantifiedIngredient; rcp:ofIngredient rcp:ingr_Flour; rcp:amount 1; rcp:unit rcp:unit_Cup`). I skipped this because it doubles the entity count, but it means my current ontology cannot represent *how much* of an ingredient a recipe uses — only *which* ingredients it uses.

**3. Hardest scope question to answer with SPARQL**

> "Which recipes can I make given only the ingredients currently in my fridge?"

This requires **closed-world reasoning** (assume the fridge list is complete) over a **set-containment check** (the recipe's ingredient set ⊆ the fridge set). SPARQL under OWA cannot directly express "this recipe uses NO ingredient outside the given set." You'd need a SPARQL NOT EXISTS correlated subquery, and it only works correctly if all `hasIngredient` assertions are exhaustively stated — which conflicts with OWL's open-world assumption. In practice, sites solve this at the application layer, not via SPARQL over an OWL ontology.
