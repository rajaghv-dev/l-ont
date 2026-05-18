"""
c06 — SPARQL: FILTER, OPTIONAL, UNION
======================================
INTUITION FIRST:
  Real data is messy:
    - Some records are missing fields (nullable joins)
    - You want rows that satisfy a CONDITION (not just a pattern)
    - You want results matching EITHER of two patterns

  OPTIONAL: like a SQL LEFT JOIN — return the row even if the sub-pattern
            has no match. The missing variable just stays unbound.

  FILTER: like SQL WHERE — prune results that don't pass a test.

  UNION: like SQL UNION — merge results from two different patterns.

  The key insight: in a graph, "missing data" and "data doesn't exist"
  are different. OPTIONAL lets you distinguish them.

REFERENCE:
  SPARQL OPTIONAL: https://www.w3.org/TR/sparql11-query/#optionals
  SPARQL FILTER:   https://www.w3.org/TR/sparql11-query/#filtering
  SPARQL UNION:    https://www.w3.org/TR/sparql11-query/#alternatives
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL

EX = Namespace("http://example.org/")
g = Graph()
g.bind("ex", EX)

# [HR/Workplace] Employees — some have salary, some don't (contractors)
employees = [
    (EX.Alice,   "Alice Chen",    "Engineering",  95000,  "permanent"),
    (EX.Bob,     "Bob Kumar",     "Engineering",  None,   "contractor"),  # no salary
    (EX.Carol,   "Carol Wu",      "Legal",        110000, "permanent"),
    (EX.David,   "David Osei",    "Legal",        None,   "contractor"),
    (EX.Eve,     "Eve Petrov",    "Finance",      88000,  "permanent"),
    (EX.Frank,   "Frank Ndiaye",  "Finance",      72000,  "permanent"),
]
for uri, name, dept, salary, contract_type in employees:
    g.add((uri, RDF.type,         EX.Employee))
    g.add((uri, EX.name,          Literal(name)))
    g.add((uri, EX.worksIn,       EX[dept]))
    g.add((uri, EX.contractType,  Literal(contract_type)))
    if salary:
        g.add((uri, EX.salaryUSD, Literal(salary, datatype=XSD.integer)))

# [Medical] Patients — some have diagnoses, some only have symptoms
patients = [
    (EX.Patient1, "Type2Diabetes",    "Metformin"),
    (EX.Patient2, None,               "Aspirin"),    # symptom, no diagnosis yet
    (EX.Patient3, "Hypertension",     "Lisinopril"),
    (EX.Patient4, None,               None),          # admitted, not yet assessed
]
for p_uri, diagnosis, drug in patients:
    g.add((p_uri, RDF.type, EX.Patient))
    if diagnosis:
        g.add((p_uri, EX.hasDiagnosis, EX[diagnosis]))
    if drug:
        g.add((p_uri, EX.prescribedDrug, EX[drug]))

print(f"Graph: {len(g)} triples\n")

# ── OPTIONAL: list all employees with salary where available ─────────────────
print("=== OPTIONAL: all employees + salary if available ===")
q_optional = """
PREFIX ex: <http://example.org/>
SELECT ?name ?salary ?ctype WHERE {
    ?emp  a           ex:Employee ;
          ex:name     ?name ;
          ex:contractType ?ctype .
    OPTIONAL { ?emp ex:salaryUSD ?salary . }
}
ORDER BY ?name
"""
for row in g.query(q_optional):
    sal = f"${row.salary}" if row.salary else "(no salary on record)"
    print(f"  {str(row.name):15s} [{row.ctype:12s}]  {sal}")

# ── FILTER: only permanent employees earning over 90k ────────────────────────
print("\n=== FILTER: permanent employees with salary > 90k ===")
q_filter = """
PREFIX ex:  <http://example.org/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?name ?salary WHERE {
    ?emp  a               ex:Employee ;
          ex:name         ?name ;
          ex:contractType "permanent" ;
          ex:salaryUSD    ?salary .
    FILTER (?salary > 90000)
}
ORDER BY DESC(?salary)
"""
for row in g.query(q_filter):
    print(f"  {str(row.name):15s}  ${row.salary}")

# ── FILTER NOT EXISTS: employees with no salary data ────────────────────────
print("\n=== FILTER NOT EXISTS: employees with no salary record ===")
q_missing = """
PREFIX ex: <http://example.org/>
SELECT ?name WHERE {
    ?emp  a        ex:Employee ;
          ex:name  ?name .
    FILTER NOT EXISTS { ?emp ex:salaryUSD ?s . }
}
"""
for row in g.query(q_missing):
    print(f"  {row.name} — no salary on record")

# ── UNION: patients with EITHER a diagnosis OR a prescription ─────────────────
print("\n=== UNION: patients who have a diagnosis OR a prescription ===")
q_union = """
PREFIX ex: <http://example.org/>
SELECT DISTINCT ?patient ?detail WHERE {
    { ?patient ex:hasDiagnosis    ?detail }
    UNION
    { ?patient ex:prescribedDrug  ?detail }
}
ORDER BY ?patient
"""
for row in g.query(q_union):
    p = str(row.patient).split('/')[-1]
    d = str(row.detail).split('/')[-1]
    print(f"  {p:12s}  {d}")

# ── BIND + string functions: compute a derived value ─────────────────────────
print("\n=== BIND: compute dept + name display string ===")
q_bind = """
PREFIX ex: <http://example.org/>
SELECT ?display ?dept WHERE {
    ?emp  a          ex:Employee ;
          ex:name    ?name ;
          ex:worksIn ?dept_uri .
    BIND (CONCAT(?name, " @ ", STRAFTER(STR(?dept_uri), "org/")) AS ?display)
    BIND (STRAFTER(STR(?dept_uri), "org/") AS ?dept)
}
ORDER BY ?dept
"""
for row in g.query(q_bind):
    print(f"  {row.display}")

# ── Domain insight: why OPTIONAL matters by domain ────────────────────────────
print("""
=== Why OPTIONAL matters by domain ===

  [Medical]    A patient may not have a diagnosis yet. OPTIONAL lets you
               still return them in a "patients needing assessment" list.

  [Legal]      A contract may not yet have a signatory. OPTIONAL returns
               unsigned contracts without excluding them from the query.

  [HW/Chip]    A chip spec may be missing thermal dissipation data for
               early samples. OPTIONAL returns what's known, flags gaps.

  [Finance]    A security may not have a credit rating yet.
               OPTIONAL + FILTER NOT EXISTS finds unrated instruments.

  [OS/Linux]   A process may not have a ppid if it's PID 1 (init/systemd).
               OPTIONAL handles orphan processes gracefully.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: [HR] Add a "managerOf" property for Alice (she manages Engineering).
        Write a query using OPTIONAL that returns all employees PLUS their
        manager's name if the employee is managed by someone.

TODO 2: [Chemistry] Add 5 chemical compounds with molecularWeight and
        boilingPointC. Some compounds have unknown boiling points.
        Use FILTER + OPTIONAL to find: compounds heavier than 50 g/mol
        where boiling point is either unknown OR above 100°C.

TODO 3: [OS] Add Linux system calls to the graph: each has a name,
        a syscall number, and optionally a "deprecated" flag.
        Use FILTER NOT EXISTS to find all non-deprecated system calls.
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
# Alice is managerOf Engineering; all Engineering employees are managed by her.
g.add((EX.Alice, EX.managerOf, EX.Engineering))
# Reverse link: employees worksIn Engineering get a managedBy edge
for uri, name, dept, salary, contract_type in employees:
    if dept == "Engineering":
        g.add((uri, EX.managedBy, EX.Alice))

q_todo1 = """
PREFIX ex: <http://example.org/>
SELECT ?empName ?managerName WHERE {
    ?emp  a        ex:Employee ;
          ex:name  ?empName .
    OPTIONAL {
        ?emp      ex:managedBy  ?mgr .
        ?mgr      ex:name       ?managerName .
    }
}
ORDER BY ?empName
"""
print("\n=== TODO 1: all employees + manager if managed ===")
for row in g.query(q_todo1):
    mgr = str(row.managerName) if row.managerName else "(no manager on record)"
    print(f"  {str(row.empName):15s}  manager: {mgr}")

# TODO 2:
# Five compounds: water, ethanol, chloroform, acetic acid, benzene
compounds = [
    (EX.Water,       "Water",        18.015,  100.0),
    (EX.Ethanol,     "Ethanol",      46.068,  78.37),
    (EX.Chloroform,  "Chloroform",   119.38,  61.2),
    (EX.AceticAcid,  "AceticAcid",   60.052,  None),   # unknown boiling point
    (EX.Glucose,     "Glucose",      180.16,  None),   # decomposes, no bp
]
for uri, label, mw, bp in compounds:
    g.add((uri, RDF.type,              EX.Compound))
    g.add((uri, EX.name,               Literal(label)))
    g.add((uri, EX.molecularWeightGPM, Literal(mw, datatype=XSD.decimal)))
    if bp is not None:
        g.add((uri, EX.boilingPointC, Literal(bp, datatype=XSD.decimal)))

q_todo2 = """
PREFIX ex:  <http://example.org/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?name ?mw ?bp WHERE {
    ?c  a              ex:Compound ;
        ex:name        ?name ;
        ex:molecularWeightGPM ?mw .
    OPTIONAL { ?c ex:boilingPointC ?bp . }
    FILTER (?mw > 50)
    FILTER (!BOUND(?bp) || ?bp > 100)
}
ORDER BY ?name
"""
print("\n=== TODO 2: compounds > 50 g/mol with unknown OR boiling > 100°C ===")
for row in g.query(q_todo2):
    bp_str = f"{row.bp}°C" if row.bp else "unknown"
    print(f"  {str(row.name):15s}  MW={row.mw} g/mol  bp={bp_str}")

# TODO 3:
# Linux syscalls: name, number, optional deprecated flag
syscalls = [
    (EX.sys_read,    "read",    0,  False),
    (EX.sys_write,   "write",   1,  False),
    (EX.sys_open,    "open",    2,  False),
    (EX.sys_close,   "close",   3,  False),
    (EX.sys_oldstat, "oldstat", 18, True),   # deprecated
    (EX.sys_oldfstat,"oldfstat",28, True),   # deprecated
    (EX.sys_mmap,    "mmap",    9,  False),
]
for uri, sc_name, sc_num, deprecated in syscalls:
    g.add((uri, RDF.type,        EX.Syscall))
    g.add((uri, EX.syscallName,  Literal(sc_name)))
    g.add((uri, EX.syscallNumber,Literal(sc_num, datatype=XSD.integer)))
    if deprecated:
        g.add((uri, EX.deprecated, Literal(True, datatype=XSD.boolean)))

q_todo3 = """
PREFIX ex: <http://example.org/>
SELECT ?name ?num WHERE {
    ?sc  a               ex:Syscall ;
         ex:syscallName  ?name ;
         ex:syscallNumber ?num .
    FILTER NOT EXISTS { ?sc ex:deprecated ?d . }
}
ORDER BY ?num
"""
print("\n=== TODO 3: non-deprecated Linux syscalls ===")
for row in g.query(q_todo3):
    print(f"  syscall {row.num:3}  {row.name}")
