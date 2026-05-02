# 04 — Relations and Roles

## Core idea
A **relation** is a typed link between entities.  
A **role** is what an entity *plays* in a relation — the same entity can play different roles in different contexts.

The role concept solves a recurring problem: a Person is not "a Doctor" in some essential way — they play the *role* of Doctor when they are at work, and the role of Parent when they are home. Conflating the role with the entity's identity causes brittle models.

---

## Intuition pump
In a play, "Hamlet" is a role. Different actors play it. The actor and the role are distinct: the actor has a real birthday, the role has a fictional age. When the curtain falls, the actor stops being Hamlet — but they're still themselves.

In ontology: a Person *plays* the role of Employee in a specific employment relation with a specific Organisation at a specific time. The relation is the stage.

---

## Formal view

The naive model collapses roles into types:
```turtle
:Alice  a  :Doctor .     # wrong: Alice IS-A Doctor forever
```

The role-aware model separates them:
```turtle
:Alice         a       :Person .
:AliceEmployment  a    :Employment ;
               :player   :Alice ;
               :role     :DoctorRole ;
               :employer :CityHospital ;
               :startDate "2018-03-01"^^xsd:date .
```

This is the **Reified Relation** pattern — the relation itself becomes an individual so you can attach metadata (time, context, certainty) to it.

**n-ary relations** — when more than two participants are involved:
```
buys(Buyer, Seller, Product, Price, Date)
```
OWL only has binary properties. To represent n-ary relations you reify: create an intermediate node `:Transaction` with separate binary properties for each participant.

**Foundational Ontology support:** BFO (Basic Formal Ontology) and DOLCE provide top-level categories for roles (`bfo:Role`), functions, and dispositions that make role modelling principled rather than ad-hoc.

---

## Cross-domain

**Healthcare (HL7 FHIR)** — A Patient is not a class — it's a role played by a Person in a healthcare encounter. A physician can be both a Patient (at their own GP) and a Practitioner (at their clinic). FHIR's ontological design reflects this: `Patient` and `Practitioner` are roles, not types.

**Supply chains** — The same physical company can be a `Supplier`, a `Buyer`, and a `Distributor` in different transactions in the same week. A supply-chain ontology that types companies with a single fixed role breaks the moment a company starts backward-integrating.

---

## Practice

**Exercise:** A university has staff members who can simultaneously be:
- An employee (paid by the university)
- A student (enrolled in a PhD programme)
- A supervisor (responsible for other students)

1. Draw or describe the role-aware model. What are the roles? What is the underlying entity?
2. What properties belong to the *person*, what belongs to the *role*, and what belongs to the *relation*?
3. Write one axiom that prevents a student from supervising themselves.

<details>
<summary>Sample answer</summary>

**Underlying entity:** Person

**Roles:** Employee, Student, Supervisor (each is a role class, not a person class)

**Modelling:**
```
:AlisonReed  a  :Person .

:AlisonsEmployment  a  :Employment ;
    :player  :AlisonReed ;  :employer  :MIT .

:AlisonsEnrolment  a  :Enrolment ;
    :student  :AlisonReed ;  :programme  :PhDCS .

:AlisonsSupervision  a  :SupervisionRelation ;
    :supervisor  :AlisonReed ;  :supervisee  :BobLee .
```

**Ownership:**
- Person: name, dateOfBirth
- Role context (Employment): salary, contractType
- Role context (Enrolment): startYear, thesis topic
- Relation (Supervision): startDate, meetingFrequency

**Axiom preventing self-supervision (OWL property):**
```turtle
:supervises  a  owl:IrreflexiveProperty .
```
This declares that no individual can supervise themselves.

</details>

---

## Think deeper

**Critical:** Many real-world ontologies collapse roles into types (Person subclasses: Doctor, Patient, Employee). What technical and political forces push designers toward this simpler but flawed model? When does the simplification break catastrophically?

**Creative:** Design a "role ontology for a marketplace" where the same account can be buyer, seller, affiliate, and moderator simultaneously. What conflict-of-interest axioms would you add? How would you model trust levels that differ per role?

**Systems:** Role-aware models require reification, which makes queries more complex and graphs larger. At what scale does the added complexity of proper role modelling pay off over the naive type-based approach? What monitoring would tell you that you've crossed that threshold?
