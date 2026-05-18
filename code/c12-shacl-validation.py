"""
c12 — SHACL Validation: Constraints vs. Axioms
================================================
INTUITION FIRST:
  OWL axioms and SHACL constraints look similar — both are rules.
  But they work in opposite directions:

  OWL axiom:  "Every Parent has at least one child."
              → if you add a 'parent' flag, the reasoner INFERS children exist.
              → reasoning DERIVES new facts.

  SHACL shape: "Every Person's age must be an integer between 0 and 150."
              → if you add age=300, the validator REPORTS a violation.
              → validation CATCHES bad data.

  You need both:
    OWL  = the semantics of your domain (what SHOULD be true)
    SHACL = the quality of your data   (what IS actually true, within bounds)

  Real-world analogy:
    OWL = the laws of physics (immutable, always inferred)
    SHACL = a building inspection checklist (checks actual construction)

REFERENCE:
  W3C SHACL spec: https://www.w3.org/TR/shacl/
  pyshacl docs: https://github.com/RDFLib/pySHACL
  SHACL playground: https://shacl.org/playground/
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL
import pyshacl

EX   = Namespace("http://example.org/")
SH   = Namespace("http://www.w3.org/ns/shacl#")

def validate(data_graph, shapes_graph, label):
    """Run pyshacl and print a clean summary."""
    conforms, results_graph, results_text = pyshacl.validate(
        data_graph,
        shacl_graph=shapes_graph,
        inference="rdfs",
        abort_on_first=False,
    )
    print(f"\n  [{label}] Conforms: {conforms}")
    if not conforms:
        # Extract violation messages from results graph
        for _, _, msg in results_graph.triples((None, SH.resultMessage, None)):
            print(f"    VIOLATION: {msg}")
        for _, _, path in results_graph.triples((None, SH.resultPath, None)):
            path_label = str(path).split('/')[-1].split('#')[-1]
            print(f"    On path:   {path_label}")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [HR/Workplace] — Employee data quality
# ═══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("[HR/Workplace] Employee record validation")
print("=" * 60)

# SHACL shapes graph
shapes_hr = Graph()
shapes_hr.bind("sh", SH)
shapes_hr.bind("ex", EX)

shapes_hr.parse(data="""
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix ex:  <http://example.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:EmployeeShape  a  sh:NodeShape ;
    sh:targetClass  ex:Employee ;

    # name is required, must be a string
    sh:property [
        sh:path        ex:name ;
        sh:datatype    xsd:string ;
        sh:minCount    1 ;
        sh:maxCount    1 ;
        sh:message     "Employee must have exactly one name (string)" ;
    ] ;

    # salary must be a positive integer (if present)
    sh:property [
        sh:path            ex:salaryUSD ;
        sh:datatype        xsd:integer ;
        sh:minInclusive    1 ;
        sh:maxInclusive    10000000 ;
        sh:message         "Salary must be a positive integer ≤ 10M" ;
    ] ;

    # yearsExperience: 0–60 if present
    sh:property [
        sh:path            ex:yearsExperience ;
        sh:datatype        xsd:integer ;
        sh:minInclusive    0 ;
        sh:maxInclusive    60 ;
        sh:message         "Years experience must be 0–60" ;
    ] .
""", format="turtle")

# Data graph — some valid, some broken
data_hr = Graph()
data_hr.bind("ex", EX)
# Valid employee
data_hr.add((EX.Alice, RDF.type,            EX.Employee))
data_hr.add((EX.Alice, EX.name,             Literal("Alice Chen", datatype=XSD.string)))
data_hr.add((EX.Alice, EX.salaryUSD,        Literal(95000, datatype=XSD.integer)))
data_hr.add((EX.Alice, EX.yearsExperience,  Literal(8, datatype=XSD.integer)))

# Invalid: Bob has no name, negative salary, implausible experience
data_hr.add((EX.Bob, RDF.type,           EX.Employee))
data_hr.add((EX.Bob, EX.salaryUSD,       Literal(-5000, datatype=XSD.integer)))  # negative!
data_hr.add((EX.Bob, EX.yearsExperience, Literal(99, datatype=XSD.integer)))     # too high

validate(data_hr, shapes_hr, "HR employee records")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [Medical] — Clinical record validation
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[Medical] Clinical record validation")
print("=" * 60)

shapes_med = Graph()
shapes_med.parse(data="""
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix ex:  <http://example.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:PatientShape  a  sh:NodeShape ;
    sh:targetClass  ex:Patient ;

    sh:property [
        sh:path         ex:patientID ;
        sh:datatype     xsd:string ;
        sh:minCount     1 ;
        sh:maxCount     1 ;
        sh:message      "Patient must have exactly one ID" ;
    ] ;

    sh:property [
        sh:path            ex:ageYears ;
        sh:datatype        xsd:integer ;
        sh:minInclusive    0 ;
        sh:maxInclusive    130 ;
        sh:message         "Patient age must be 0–130 years" ;
    ] ;

    sh:property [
        sh:path            ex:weightKg ;
        sh:datatype        xsd:decimal ;
        sh:minExclusive    0 ;
        sh:maxInclusive    600 ;
        sh:message         "Patient weight must be > 0 and ≤ 600 kg" ;
    ] .
""", format="turtle")

data_med = Graph()
data_med.add((EX.P001, RDF.type,       EX.Patient))
data_med.add((EX.P001, EX.patientID,   Literal("P001", datatype=XSD.string)))
data_med.add((EX.P001, EX.ageYears,    Literal(45, datatype=XSD.integer)))
data_med.add((EX.P001, EX.weightKg,    Literal("78.5", datatype=XSD.decimal)))

data_med.add((EX.P002, RDF.type,       EX.Patient))
# P002: no ID, age=200 (impossible), weight=-5 (negative)
data_med.add((EX.P002, EX.ageYears,    Literal(200, datatype=XSD.integer)))
data_med.add((EX.P002, EX.weightKg,    Literal("-5", datatype=XSD.decimal)))

validate(data_med, shapes_med, "Medical patient records")

# ═══════════════════════════════════════════════════════════════════════════════
# DOMAIN: [Finance] — Trade report validation
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("[Finance] Trade report validation (MiFID II style)")
print("=" * 60)

shapes_fin = Graph()
shapes_fin.parse(data="""
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix ex:  <http://example.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:TradeShape  a  sh:NodeShape ;
    sh:targetClass  ex:Trade ;

    sh:property [
        sh:path         ex:tradeID ;
        sh:datatype     xsd:string ;
        sh:minCount     1 ;
        sh:maxCount     1 ;
        sh:minLength    10 ;
        sh:message      "Trade ID required, minimum 10 chars" ;
    ] ;

    sh:property [
        sh:path             ex:notionalUSD ;
        sh:datatype         xsd:decimal ;
        sh:minExclusive     0 ;
        sh:message          "Notional must be positive" ;
    ] ;

    sh:property [
        sh:path         ex:tradeDate ;
        sh:datatype     xsd:date ;
        sh:minCount     1 ;
        sh:message      "Trade date is required" ;
    ] .
""", format="turtle")

data_fin = Graph()
data_fin.add((EX.T001, RDF.type,          EX.Trade))
data_fin.add((EX.T001, EX.tradeID,        Literal("TRD-2024-001", datatype=XSD.string)))
data_fin.add((EX.T001, EX.notionalUSD,    Literal("1500000.00", datatype=XSD.decimal)))
data_fin.add((EX.T001, EX.tradeDate,      Literal("2024-03-15", datatype=XSD.date)))

data_fin.add((EX.T002, RDF.type,          EX.Trade))
data_fin.add((EX.T002, EX.tradeID,        Literal("TRD", datatype=XSD.string)))  # too short
data_fin.add((EX.T002, EX.notionalUSD,    Literal("-500", datatype=XSD.decimal)))  # negative!
# missing tradeDate

validate(data_fin, shapes_fin, "Finance trade reports")

print("""
KEY INSIGHT — OWL vs SHACL by domain:

  [Medical]  OWL axiom: "DiabetesType2 ≡ Patient ∧ highBloodSugar"  (inference)
             SHACL shape: "age must be 0–130"                         (validation)

  [Finance]  OWL axiom: "Bond subClassOf FixedIncomeInstrument"       (inference)
             SHACL shape: "notional must be positive decimal"          (validation)

  [OS/Linux] OWL axiom: "ZombieProcess ≡ Process ∧ state = 'Z'"      (inference)
             SHACL shape: "PID must be integer 1–32768"               (validation)

  Rule of thumb:
    Use OWL when you want the computer to THINK.
    Use SHACL when you want the computer to INSPECT.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: [HW/Chip] Write a SHACL shape for a ChipSpec node:
        - tdpWatts: decimal, 0–1000
        - coreCount: integer, 1–256
        - clockGhz: decimal, 0.1–10.0
        - manufacturerNm: integer (process node), allowed values: 3, 4, 5, 7, 10
        Test with a valid chip (e.g., AMD Ryzen 9) and one with impossible values.

TODO 2: [Legal] Write a SHACL shape for a Contract:
        - must have exactly one contractID
        - effectiveDate must be an xsd:date
        - partyA and partyB must each be present (minCount 1)
        - penaltyAmount: decimal, ≥ 0
        Test with a valid and an invalid contract.

TODO 3: What is the difference between sh:minCount and sh:minInclusive?
        When would you use each? Write one example of each applied to
        the same property (e.g., ex:numberOfEmployees) to demonstrate
        the distinction in practice.
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1: [HW/Chip] ChipSpec SHACL shape
print("\n" + "=" * 60)
print("[HW/Chip] ChipSpec validation")
print("=" * 60)

shapes_chip = Graph()
shapes_chip.parse(data="""
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix ex:  <http://example.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:ChipSpecShape  a  sh:NodeShape ;
    sh:targetClass  ex:ChipSpec ;

    sh:property [
        sh:path            ex:tdpWatts ;
        sh:datatype        xsd:decimal ;
        sh:minInclusive    0 ;
        sh:maxInclusive    1000 ;
        sh:message         "TDP must be 0–1000 W" ;
    ] ;

    sh:property [
        sh:path            ex:coreCount ;
        sh:datatype        xsd:integer ;
        sh:minInclusive    1 ;
        sh:maxInclusive    256 ;
        sh:message         "Core count must be 1–256" ;
    ] ;

    sh:property [
        sh:path            ex:clockGhz ;
        sh:datatype        xsd:decimal ;
        sh:minInclusive    "0.1"^^xsd:decimal ;
        sh:maxInclusive    "10.0"^^xsd:decimal ;
        sh:message         "Clock speed must be 0.1–10.0 GHz" ;
    ] ;

    sh:property [
        sh:path         ex:manufacturerNm ;
        sh:datatype     xsd:integer ;
        sh:in           ( 3 4 5 7 10 ) ;
        sh:message      "Process node must be one of: 3, 4, 5, 7, 10 nm" ;
    ] .
""", format="turtle")

data_chip = Graph()
data_chip.bind("ex", EX)

# Valid: AMD Ryzen 9 7950X (approx specs)
data_chip.add((EX.Ryzen9_7950X, RDF.type,          EX.ChipSpec))
data_chip.add((EX.Ryzen9_7950X, EX.tdpWatts,       Literal("170", datatype=XSD.decimal)))
data_chip.add((EX.Ryzen9_7950X, EX.coreCount,      Literal(16, datatype=XSD.integer)))
data_chip.add((EX.Ryzen9_7950X, EX.clockGhz,       Literal("4.5", datatype=XSD.decimal)))
data_chip.add((EX.Ryzen9_7950X, EX.manufacturerNm, Literal(5, datatype=XSD.integer)))

# Invalid chip: impossible values
data_chip.add((EX.BogusChip, RDF.type,          EX.ChipSpec))
data_chip.add((EX.BogusChip, EX.tdpWatts,       Literal("9999", datatype=XSD.decimal)))  # > 1000 W
data_chip.add((EX.BogusChip, EX.coreCount,      Literal(1024, datatype=XSD.integer)))    # > 256
data_chip.add((EX.BogusChip, EX.clockGhz,       Literal("0.001", datatype=XSD.decimal)))# < 0.1
data_chip.add((EX.BogusChip, EX.manufacturerNm, Literal(8, datatype=XSD.integer)))       # not in list

validate(data_chip, shapes_chip, "HW/Chip ChipSpec records")

# TODO 2: [Legal] Contract SHACL shape
print("\n" + "=" * 60)
print("[Legal] Contract validation")
print("=" * 60)

shapes_legal = Graph()
shapes_legal.parse(data="""
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix ex:  <http://example.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:ContractShape  a  sh:NodeShape ;
    sh:targetClass  ex:Contract ;

    sh:property [
        sh:path       ex:contractID ;
        sh:datatype   xsd:string ;
        sh:minCount   1 ;
        sh:maxCount   1 ;
        sh:message    "Contract must have exactly one contractID" ;
    ] ;

    sh:property [
        sh:path       ex:effectiveDate ;
        sh:datatype   xsd:date ;
        sh:minCount   1 ;
        sh:message    "Contract must have an effectiveDate (xsd:date)" ;
    ] ;

    sh:property [
        sh:path       ex:partyA ;
        sh:minCount   1 ;
        sh:message    "Contract must name at least one partyA" ;
    ] ;

    sh:property [
        sh:path       ex:partyB ;
        sh:minCount   1 ;
        sh:message    "Contract must name at least one partyB" ;
    ] ;

    sh:property [
        sh:path            ex:penaltyAmount ;
        sh:datatype        xsd:decimal ;
        sh:minInclusive    0 ;
        sh:message         "Penalty amount must be >= 0" ;
    ] .
""", format="turtle")

data_legal = Graph()
data_legal.bind("ex", EX)

# Valid contract
data_legal.add((EX.C001, RDF.type,          EX.Contract))
data_legal.add((EX.C001, EX.contractID,     Literal("MSA-2024-001", datatype=XSD.string)))
data_legal.add((EX.C001, EX.effectiveDate,  Literal("2024-01-01", datatype=XSD.date)))
data_legal.add((EX.C001, EX.partyA,         EX.AcmeCorp))
data_legal.add((EX.C001, EX.partyB,         EX.BetaLtd))
data_legal.add((EX.C001, EX.penaltyAmount,  Literal("50000.00", datatype=XSD.decimal)))

# Invalid: no ID, no partyB, negative penalty, wrong date type
data_legal.add((EX.C002, RDF.type,          EX.Contract))
data_legal.add((EX.C002, EX.effectiveDate,  Literal("not-a-date", datatype=XSD.string)))  # wrong type
data_legal.add((EX.C002, EX.partyA,         EX.GammaCo))
# missing partyB
data_legal.add((EX.C002, EX.penaltyAmount,  Literal("-1000", datatype=XSD.decimal)))  # negative

validate(data_legal, shapes_legal, "Legal contract records")

# TODO 3: sh:minCount vs sh:minInclusive — conceptual distinction
# Answer:
#
#   sh:minCount   — controls CARDINALITY: "how many values must this property have?"
#                   It asks: does the triple even EXIST?
#                   Example: sh:minCount 1  means the property must appear at least once.
#
#   sh:minInclusive — controls VALUE RANGE: "what is the minimum numeric value allowed?"
#                   It asks: given the triple exists, is the VALUE in range?
#                   Example: sh:minInclusive 0  means the number must be ≥ 0.
#
#   Applied to the same property ex:numberOfEmployees:
#
#   sh:minCount 1          → the node MUST have at least one ex:numberOfEmployees triple
#   sh:minInclusive 0      → if a value is present, it must be >= 0 (can't be negative)
#
#   Combining both:
#     sh:minCount 1        ← "must be recorded"
#     sh:minInclusive 0    ← "if recorded, must be non-negative"
#
#   Demonstration:
print("\n" + "=" * 60)
print("[Concept] sh:minCount vs sh:minInclusive on numberOfEmployees")
print("=" * 60)

shapes_demo = Graph()
shapes_demo.parse(data="""
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix ex:  <http://example.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:OrgShape  a  sh:NodeShape ;
    sh:targetClass  ex:Organisation ;

    sh:property [
        sh:path            ex:numberOfEmployees ;
        sh:datatype        xsd:integer ;
        sh:minCount        1 ;           # the property MUST exist
        sh:minInclusive    0 ;           # the value MUST be >= 0
        sh:message         "numberOfEmployees must be present and >= 0" ;
    ] .
""", format="turtle")

data_demo = Graph()
# Fails minCount (property missing entirely)
data_demo.add((EX.Org_NoEmpField,     RDF.type, EX.Organisation))
# Fails minInclusive (property present but value is negative)
data_demo.add((EX.Org_NegativeEmps,   RDF.type, EX.Organisation))
data_demo.add((EX.Org_NegativeEmps,   EX.numberOfEmployees, Literal(-10, datatype=XSD.integer)))
# Valid
data_demo.add((EX.Org_Valid,          RDF.type, EX.Organisation))
data_demo.add((EX.Org_Valid,          EX.numberOfEmployees, Literal(250, datatype=XSD.integer)))

validate(data_demo, shapes_demo, "minCount vs minInclusive demo")
