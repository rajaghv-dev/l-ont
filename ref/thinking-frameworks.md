# Thinking Frameworks for Ontology

These are lenses for examining any ontological problem from three distinct angles. Apply all three before finalising a design decision.

---

## 1. Critical Thinking

Ask: **"What assumptions is this model making — and are they justified?"**

### Questions to ask
- What is *not* represented? What is invisible to this model?
- Whose perspective does this classification reflect? Whose is excluded?
- What would break if an assumption changed?
- Is this an empirical claim or a definitional choice? Have I confused the two?
- Who benefits from this categorisation, and who does it disadvantage?

### Ontology-specific checks
| Question | Why it matters |
|---|---|
| Is this subClassOf or partOf? | Confusing them produces nonsense hierarchies |
| Is this a necessary or sufficient condition? | Determines direction of inference |
| Is this a type or a role? | Roles change; types rarely should |
| Is the Open or Closed World Assumption in play? | Determines what "no data" means |
| Who maintains this ontology, and what are their incentives? | Shapes what gets included |

### Red flags
- "Obviously X is a subclass of Y" — the word "obviously" hides an assumption worth examining
- Hierarchies that perfectly match the org chart — often political, not conceptual
- Classes with no disjointness — possibly lazy, possibly hiding a conflict
- Every property has domain = owl:Thing — the designer avoided committing

---

## 2. Creative Thinking

Ask: **"What would it look like if we modelled this differently?"**

### Provocations
- **Invert the hierarchy** — what if the "superclass" were actually the instance?
- **Remove a class** — what would break? Maybe the class wasn't load-bearing.
- **Add a new dimension** — what if you added a temporal axis, a certainty axis, a perspective axis?
- **Change the granularity** — what if you went one level finer? One level coarser?
- **Borrow from another domain** — how does law model this? How does biology?

### Generative patterns
| Pattern | Description |
|---|---|
| **Reification** | Turn a relation into a node — gives it attributes and makes it queryable |
| **Faceted classification** | Multiple orthogonal hierarchies instead of one tree |
| **Prototype + variant** | One canonical individual; others are derived by modification |
| **Context as a class** | Model "context" (legal jurisdiction, time period, perspective) as a first-class entity |
| **Event sourcing** | Model only *events* (immutable facts); derive current state by reasoning forward |
| **Negative space** | Define a class by what it *excludes* (owl:complementOf + disjointness) |

---

## 3. Systems Thinking

Ask: **"How does this model interact with the larger system over time?"**

### Feedback loops to watch
- **Adoption loop** — the more systems adopt an ontology, the more expensive it is to change → it ossifies
- **Granularity creep** — adding more and more fine-grained classes to handle edge cases → the hierarchy becomes unmaintainable
- **Axiom debt** — every axiom added today creates inference overhead forever → reasoning slows as the ontology grows
- **Mapping lag** — when the ontology changes, downstream mappings break silently until the next sync

### System-level questions
| Question | Implication |
|---|---|
| Who is downstream of this ontology? | Every change propagates to them |
| What is the update cadence? | Frequent updates → versioning is critical |
| How are conflicts resolved? | No process → divergent forks |
| What happens when two ontologies are merged? | Whose axioms "win"? |
| How is the ontology queried at scale? | Expressivity decisions affect query performance |

### Leverage points in an ontology system
1. **Equivalence axioms** — high leverage: enable cross-system inference without data movement
2. **Disjointness** — underused: catches more bugs than most validation rules
3. **Property characteristics** — transitivity especially: enables queries that would otherwise require recursive SQL
4. **Named graph provenance** — low adoption, high value: know *where* every triple came from
5. **Reasoning profile choice** — determines the ceiling on both expressivity and scalability

---

## Applying all three — worked example

**Problem:** You are designing an ontology for a ride-sharing service. Should `Driver` be a subclass of `Person`, or a role?

| Lens | Analysis |
|---|---|
| **Critical** | "Driver subClassOf Person" assumes a person is *always* a driver. But an autonomous vehicle has no person-driver. Also: a Driver in one city may have different legal status than in another jurisdiction. The model hides these distinctions. |
| **Creative** | What if `Driving` were an **event** (an occurrent) and `Driver` were the **role** played by an agent (human or autonomous) in that event? This separates the role from the entity, handles autonomous vehicles, and allows a person to be a Passenger in one trip and a Driver in another. |
| **Systems** | If Driver is typed permanently, the system can cache it. If it's a role, every query must join against active trip records. At 10 M trips/day, this performance difference is real. A hybrid: materialise a `has_active_driver_role` flag for the hot query path, while keeping the ontologically correct role model as the source of truth. |

**Conclusion:** Use the role model as the ontological foundation; materialise for performance. Don't let the cache become the model.
