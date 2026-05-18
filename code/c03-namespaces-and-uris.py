"""
c03 — Namespaces and URIs
=========================
INTUITION FIRST:
  What happens when two organisations both define a class called "Process"?
    - Linux kernel: Process = running program (has PID, memory map)
    - Law firm: Process = legal proceedings (has case number, judge)
    - Chemistry: Process = chemical reaction (has reactants, products)

  In a local system you'd rename one. But on the web, you can't rename
  someone else's term. The solution: every term lives in a *namespace*
  — a URI prefix that scopes it to its owner.

    http://linux.org/kernel#Process   ≠   http://legal.example.org#Process
    http://purl.obolibrary.org/obo/CHEBI_23367   (a specific chemical entity)

  This is why RDF uses full URIs, not short names.
  Namespaces are the collision-avoidance system for global knowledge.

REFERENCE:
  RDF namespaces: https://www.w3.org/TR/rdf11-concepts/#dfn-iri
  Common prefixes: https://prefix.cc
  OBO Foundry (biomedical namespace authority): https://obofoundry.org
"""

from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS, OWL, XSD, SKOS

# ── Standard namespaces everyone uses ────────────────────────────────────────
print("=== Standard W3C namespaces ===")
print(f"  RDF  base: {RDF}")
print(f"  RDFS base: {RDFS}")
print(f"  OWL  base: {OWL}")
print(f"  XSD  base: {XSD}")
print()

# ── Real-world namespaces from each domain ────────────────────────────────────
# These are the actual namespace URIs used by real ontologies
NAMESPACES = {
    "[OS/Linux]    FreeDesktop Desktop Entry":
        "https://specifications.freedesktop.org/desktop-entry-spec/",

    "[HW/Chip]     IEEE Std ontologies":
        "https://standards.ieee.org/",

    "[Legal]       EU Legislation (ELI)":
        "http://data.europa.eu/eli/ontology#",

    "[Legal]       LKIF Core":
        "http://www.estrellaproject.org/lkif-core/lkif-core.owl#",

    "[Math]        OMDoc / OpenMath":
        "http://www.openmath.org/cd/",

    "[Physics]     QUDT (Quantities, Units)":
        "http://qudt.org/schema/qudt/",

    "[Chemistry]   ChEBI":
        "http://purl.obolibrary.org/obo/CHEBI_",

    "[Chemistry]   RXNO (Reaction Ontology)":
        "http://purl.obolibrary.org/obo/RXNO_",

    "[Medical]     SNOMED CT":
        "http://snomed.info/id/",

    "[Medical]     ICD-11":
        "https://icd.who.int/browse11/l-m/en#/",

    "[Finance]     FIBO":
        "https://spec.edmcouncil.org/fibo/ontology/",

    "[HR/Workplace] HR Open Standards":
        "https://hropenstandards.org/schema/",

    "[KDE/Desktop] KDE Plasma":
        "https://invent.kde.org/plasma/",
}

for domain, uri in NAMESPACES.items():
    print(f"  {domain:45s} → {uri}")

# ── Build namespaces in rdflib ────────────────────────────────────────────────
print("\n=== Defining namespaces in rdflib ===\n")

# Each Namespace is a URI prefix you can use like a Python object
QUDT   = Namespace("http://qudt.org/schema/qudt/")
CHEBI  = Namespace("http://purl.obolibrary.org/obo/CHEBI_")
FIBO   = Namespace("https://spec.edmcouncil.org/fibo/ontology/FND/")
SNOMED = Namespace("http://snomed.info/id/")
EX     = Namespace("http://example.org/")

# Constructing a URI by appending to a namespace
water_uri   = CHEBI["15377"]        # ChEBI ID for water
glucose_uri = CHEBI["17234"]        # ChEBI ID for glucose
kelvin      = QUDT["Kelvin"]        # QUDT unit for temperature

print(f"  Water in ChEBI:   {water_uri}")
print(f"  Glucose in ChEBI: {glucose_uri}")
print(f"  Kelvin in QUDT:   {kelvin}")

# ── Namespace collision demo ──────────────────────────────────────────────────
print("\n=== Why namespaces prevent collision ===\n")

g = Graph()
g.bind("qudt",   QUDT)
g.bind("chebi",  CHEBI)
g.bind("ex",     EX)

# Both "Process" concepts coexist without collision
LINUX_NS = Namespace("http://linux.kernel.org/ontology/")
LEGAL_NS = Namespace("http://legal.example.org/ontology/")
CHEM_NS  = Namespace("http://purl.obolibrary.org/obo/CHEBI_process/")

g.bind("linux", LINUX_NS)
g.bind("legal", LEGAL_NS)
g.bind("chem",  CHEM_NS)

g.add((LINUX_NS.Process, RDFS.label,   Literal("A running program with PID and memory map")))
g.add((LINUX_NS.Process, RDFS.comment, Literal("kernel/sched.h struct task_struct")))

g.add((LEGAL_NS.Process, RDFS.label,   Literal("Legal proceedings in a court")))
g.add((LEGAL_NS.Process, RDFS.comment, Literal("Governed by Civil Procedure Rules")))

g.add((CHEM_NS.Process,  RDFS.label,   Literal("A chemical reaction or transformation")))
g.add((CHEM_NS.Process,  RDFS.comment, Literal("Described by reactants, products, conditions")))

# Are they the same?
g.add((LINUX_NS.Process, OWL.disjointWith, LEGAL_NS.Process))
g.add((LINUX_NS.Process, OWL.disjointWith, CHEM_NS.Process))

print(g.serialize(format="turtle"))

# ── SKOS: linking terms across namespaces ─────────────────────────────────────
print("=== SKOS: relate terms across vocabularies without merging them ===\n")
# SKOS (Simple Knowledge Organization System) lets you say
# "our term X is close to their term Y" without asserting they're identical

g3 = Graph()
g3.bind("skos", SKOS)
g3.bind("linux", LINUX_NS)
g3.bind("chem",  CHEM_NS)

g3.add((LINUX_NS.Process, SKOS.broadMatch, CHEM_NS.Process))
# "Linux Process is loosely related to Chemical Process — both are 'processes'"
# — but we're NOT saying they're the same thing

print(g3.serialize(format="turtle"))

print("""
KEY INSIGHT:
  URIs are to knowledge what IP addresses are to computers.
  Namespaces are like domain names — they scope ownership.
  SKOS mappings are like DNS aliases — they say "these names are related"
  without forcing a merge.

  In chip design: JEDEC, ARM, and Intel all define "register" differently.
  Namespaces let all three definitions coexist in the same graph.
  SKOS mappings let you say "ARM's 'CPSR' is a close match to RISC-V's 'mstatus'."
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: Look up the real ChEBI IDs for:
        - Aspirin  (search: https://www.ebi.ac.uk/chebi/)
        - Caffeine
        - Ethanol
        Add triples to a graph using those real URIs as subjects.

TODO 2: [HW/Chip] Two chip vendors both define "CoreCount".
        Intel uses it for physical cores; AMD counts logical threads.
        Create two namespaces, add both definitions, then add a SKOS
        skos:relatedMatch link between them. What would skos:exactMatch mean?
        Would you use it here? Why or why not?

TODO 3: Find the real SNOMED CT concept ID for "Pneumonia" and "Influenza".
        (Use https://browser.ihtsdotools.org/ — search and note the SCTID.)
        Build URIs using the SNOMED namespace above. How does having a
        stable URI for "Pneumonia" help a hospital that integrates records
        from three different EHR systems?
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1:
# Real ChEBI IDs (from https://www.ebi.ac.uk/chebi/):
#   Aspirin   → CHEBI:15365
#   Caffeine  → CHEBI:27732
#   Ethanol   → CHEBI:16236

g_chem = Graph()
g_chem.bind("chebi", CHEBI)
g_chem.bind("rdfs",  RDFS)

aspirin  = CHEBI["15365"]
caffeine = CHEBI["27732"]
ethanol  = CHEBI["16236"]

g_chem.add((aspirin,  RDFS.label, Literal("Aspirin")))
g_chem.add((aspirin,  RDFS.comment, Literal("Analgesic/anti-inflammatory; inhibits COX-1 and COX-2")))

g_chem.add((caffeine, RDFS.label, Literal("Caffeine")))
g_chem.add((caffeine, RDFS.comment, Literal("Xanthine alkaloid; adenosine receptor antagonist")))

g_chem.add((ethanol,  RDFS.label, Literal("Ethanol")))
g_chem.add((ethanol,  RDFS.comment, Literal("Primary alcohol; two carbon chain with hydroxyl group")))

print("\n=== TODO 1: Real ChEBI molecules ===")
for s, p, o in g_chem:
    s_l = str(s)
    p_l = str(p).split('#')[-1]
    print(f"  <{s_l}>  {p_l}: {o}")

# TODO 2:
# [HW/Chip] Intel defines CoreCount as physical cores;
# AMD uses it for logical threads (i.e., includes SMT/hyperthreading).

INTEL_NS = Namespace("http://ontology.intel.com/chip/")
AMD_NS   = Namespace("http://ontology.amd.com/chip/")

g_chip = Graph()
g_chip.bind("intel", INTEL_NS)
g_chip.bind("amd",   AMD_NS)
g_chip.bind("skos",  SKOS)
g_chip.bind("rdfs",  RDFS)

g_chip.add((INTEL_NS.CoreCount, RDFS.label,
            Literal("CoreCount (Intel)")))
g_chip.add((INTEL_NS.CoreCount, RDFS.comment,
            Literal("Number of physical processor cores on the die.")))

g_chip.add((AMD_NS.CoreCount, RDFS.label,
            Literal("CoreCount (AMD)")))
g_chip.add((AMD_NS.CoreCount, RDFS.comment,
            Literal("Total logical thread count including SMT threads.")))

# skos:relatedMatch — they are about the same general concept but NOT identical
g_chip.add((INTEL_NS.CoreCount, SKOS.relatedMatch, AMD_NS.CoreCount))

print("\n=== TODO 2: Chip vendor namespace collision + SKOS link ===")
print(g_chip.serialize(format="turtle"))

# Would skos:exactMatch be appropriate?
# No. skos:exactMatch asserts the concepts are interchangeable in all contexts.
# Intel's CoreCount (physical) ≠ AMD's CoreCount (logical+SMT).
# A benchmark comparing "CoreCount" across vendors would give wrong results
# if you treat them as exact matches. skos:relatedMatch (or skos:closeMatch)
# is the right choice — it signals similarity without claiming equivalence.

# TODO 3:
# Real SNOMED CT concept IDs (from https://browser.ihtsdotools.org/):
#   Pneumonia  → SCTID: 233604007   (Pneumonia, NOS)
#   Influenza  → SCTID: 6142004     (Influenza)

pneumonia_uri  = SNOMED["233604007"]
influenza_uri  = SNOMED["6142004"]

g_med = Graph()
g_med.bind("snomed", SNOMED)
g_med.bind("rdfs",   RDFS)

g_med.add((pneumonia_uri, RDFS.label,   Literal("Pneumonia")))
g_med.add((pneumonia_uri, RDFS.comment, Literal("Inflammation of lung parenchyma, SCTID 233604007")))

g_med.add((influenza_uri, RDFS.label,   Literal("Influenza")))
g_med.add((influenza_uri, RDFS.comment, Literal("Acute viral respiratory infection, SCTID 6142004")))

print("\n=== TODO 3: SNOMED CT URIs for Pneumonia and Influenza ===")
print(f"  Pneumonia URI: {pneumonia_uri}")
print(f"  Influenza URI: {influenza_uri}")
print(g_med.serialize(format="turtle"))

# How does a stable URI for "Pneumonia" help cross-EHR integration?
#
# Each EHR system may store the same diagnosis under a different local code:
#   - EHR-A: ICD-10 code "J18.9"   (Unspecified pneumonia)
#   - EHR-B: free text "pneumonia"
#   - EHR-C: local code "PNEU-003"
#
# Without a shared identity, merging patient records requires fragile string
# matching and code mapping tables that break whenever a vendor updates their
# system. With the SNOMED URI http://snomed.info/id/233604007:
#   1. All three EHRs map their local code → the same stable URI once.
#   2. Any downstream query using that URI automatically spans all three systems.
#   3. When ICD-10 updates codes, the SNOMED URI stays the same — no re-mapping.
#   4. Clinical decision support, billing, and research queries become portable.
