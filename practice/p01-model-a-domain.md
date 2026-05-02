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
