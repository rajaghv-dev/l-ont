# 01 — Entities and Identity

## Core idea
Before you can say *what* exists, you have to answer: **what makes two things the same thing?**

This is the identity problem. It's not obvious:
- Is the ship that has had every plank replaced still the same ship?
- Is the person you were at age 5 the same person as you now?
- Is `user_id=42` in the production database the same entity as `user_id=42` in the staging database?

Ontologies encode identity criteria: rules that decide whether two descriptions refer to the **same individual** or **different ones**.

---

## Intuition pump
Think of a person's identity across documents: passport, driver's licence, tax record, medical file. Each document has different fields, different IDs. They all refer to *one real person* — but the link is implicit. An ontology makes it explicit via **owl:sameAs** (same individual) or **owl:differentFrom** (definitively distinct).

---

## Formal view

In OWL (Web Ontology Language), every specific thing is an **individual** (also called an *instance*). Classes are sets; individuals are members of those sets.

```turtle
:JohnSmith  a  :Person ;
            :hasPassportNumber  "GB123456" .

:DrJohnSmith  a  :Person ;
              :worksAt  :OxfordHospital .

# Are these the same person?
:JohnSmith  owl:sameAs  :DrJohnSmith .   # yes, assert it explicitly
```

**Unique Name Assumption (UNA):** In databases, different names = different things. In OWL, different names do *not* automatically mean different things — you must assert `owl:differentFrom` to guarantee they're distinct. This is a major source of confusion when moving between paradigms.

**Open World Assumption (OWA):** If you haven't stated something is false, it may still be true. Databases default to Closed World (if it's not in the table, it doesn't exist). Ontologies default to Open World (absence of a statement is not proof of absence).

---

## Cross-domain

**Law** — Legal identity matters for liability. Is the subsidiary the same legal entity as the parent company? Ontologies in contract law encode when two legal persons can be treated as one (piercing the corporate veil).

**Knowledge graphs** — Wikidata assigns every entity a **QID** (e.g., Q42 = Douglas Adams). owl:sameAs links QIDs to DBpedia URIs, Freebase IDs, VIAF author identifiers. This is entity resolution at global scale — the practical face of the identity problem.

---

## Practice

**Exercise:** You are building an ontology for a library system. Two records exist:
- Record A: title="Thinking, Fast and Slow", author="Kahneman, D.", ISBN=9780374533557
- Record B: title="Thinking Fast and Slow", author="Daniel Kahneman", ISBN=9780374533557

1. Under Unique Name Assumption, are these the same book? Same physical copy?
2. Under Open World Assumption, what additional assertion do you need to merge them?
3. Write the owl:sameAs triple (you can use informal notation).

<details>
<summary>Sample answer</summary>

1. Under UNA: different names → different records — a system would count them as two books. They are not automatically the same physical copy either (same ISBN suggests same edition, but still different records).
2. Under OWA: the system doesn't know they're the same until you assert it. You need: `RecordA owl:sameAs RecordB`.
3. `:LibRecord_A  owl:sameAs  :LibRecord_B .`

In practice this is what library deduplication pipelines do — they compute candidate pairs by ISBN, then confirm with fuzzy title/author matching, then emit the sameAs triple.

</details>

---

## Think deeper

**Critical:** owl:sameAs is transitive — if A=B and B=C, then A=C. What could go wrong if two organisations independently assert sameAs links and their assertions contradict each other?

**Creative:** Design an "identity score" (0–1) for two records describing a person. What signals would you use? How would you handle legal name changes or aliases?

**Systems:** The Open World Assumption makes ontologies more expressive but harder to query (you can never be sure you have *all* the facts). The Closed World Assumption is computationally simpler but brittle at integration boundaries. When would you deliberately choose one over the other, and what does that choice reveal about your system's purpose?
