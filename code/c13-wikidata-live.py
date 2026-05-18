"""
c13 — Querying Wikidata Live
=============================
INTUITION FIRST:
  Everything you have built in c01–c12 was LOCAL — your own graphs.
  Wikidata is the WORLD'S graph: ~100 million items, publicly queryable.

  The same SPARQL you learned runs against real data.
  Every query here touches actual knowledge about the real world.

  This is where ontology meets practice at scale:
  - Real URIs (Q-IDs like Q42 = Douglas Adams)
  - Real properties (P-IDs like P31 = "instance of")
  - Real inference — subclass chains over millions of items

  SPARQL property paths (covered fully in c14) are essential here:
  wdt:P31/wdt:P279* means "instance of, then follow subclassOf any number of times"
  — the transitive superclass chain, live on 100M items.

REFERENCE:
  Wikidata SPARQL endpoint: https://query.wikidata.org/sparql
  Wikidata property list: https://www.wikidata.org/wiki/Wikidata:List_of_properties
  Wikidata SPARQL examples: https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service/queries/examples
  SPARQLWrapper docs: https://sparqlwrapper.readthedocs.io/en/latest/
"""

from SPARQLWrapper import SPARQLWrapper, JSON
import json, sys

WIKIDATA_ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "OntologyLearningRepo/1.0 (educational; contact: learner@example.org)"

def run_query(sparql_str, label, limit=10):
    """Execute a SPARQL query against Wikidata and print results."""
    print(f"\n=== {label} ===")
    try:
        sparql = SPARQLWrapper(WIKIDATA_ENDPOINT)
        sparql.addCustomHttpHeader("User-Agent", USER_AGENT)
        sparql.setQuery(sparql_str)
        sparql.setReturnFormat(JSON)
        results = sparql.query().convert()
        bindings = results["results"]["bindings"]
        if not bindings:
            print("  (no results)")
            return []
        # Print header
        vars_ = results["head"]["vars"]
        header = "  " + "  ".join(f"{v:25s}" for v in vars_)
        print(header)
        print("  " + "-" * (len(header) - 2))
        for row in bindings[:limit]:
            vals = []
            for v in vars_:
                val = row.get(v, {}).get("value", "—")
                # shorten Wikidata URIs
                val = val.replace("http://www.wikidata.org/entity/", "wd:")
                val = val.replace("http://www.wikidata.org/prop/direct/", "wdt:")
                vals.append(f"{str(val)[:25]:25s}")
            print("  " + "  ".join(vals))
        if len(bindings) > limit:
            print(f"  ... ({len(bindings)} total, showing first {limit})")
        return bindings
    except Exception as e:
        print(f"  ERROR: {e}")
        print("  (Check your internet connection or try at query.wikidata.org)")
        return []

# ── QUERY 1: [Physics] Nobel Prize winners in Physics after 2000 ──────────────
q1 = """
SELECT ?person ?personLabel ?year WHERE {
  ?person  wdt:P31    wd:Q5 ;                    # instance of human
           wdt:P166   wd:Q38104 ;                # award: Nobel Physics Prize
           wdt:P585   ?year .                    # point in time (award year)
  FILTER (YEAR(?year) > 2000)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
ORDER BY DESC(?year)
LIMIT 10
"""
run_query(q1, "[Physics] Nobel Physics laureates after 2000")

# ── QUERY 2: [Chemistry] Chemical elements by period and group ───────────────
q2 = """
SELECT ?element ?elementLabel ?period ?group ?atomicNumber WHERE {
  ?element  wdt:P31    wd:Q11344 ;           # instance of chemical element
            wdt:P1148  ?atomicNumber ;        # atomic number
            wdt:P216   ?period ;              # period
            wdt:P1145  ?group .               # group
  FILTER (?period <= 3)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
ORDER BY ?period ?group
LIMIT 18
"""
run_query(q2, "[Chemistry] Elements in periods 1–3")

# ── QUERY 3: [Medical] Diseases subclasses of 'infectious disease' ────────────
q3 = """
SELECT ?disease ?diseaseLabel WHERE {
  ?disease  wdt:P279*  wd:Q18123741 .        # subclass* of infectious disease
  ?disease  wdt:P31    wd:Q12136 .           # instance of disease
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
LIMIT 15
"""
run_query(q3, "[Medical] Infectious disease subtypes (via subclassOf* path)")

# ── QUERY 4: [Finance] Stock exchanges and their countries ───────────────────
q4 = """
SELECT ?exchange ?exchangeLabel ?country ?countryLabel WHERE {
  ?exchange  wdt:P31   wd:Q11691 ;          # instance of stock exchange
             wdt:P17   ?country .            # country
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
ORDER BY ?countryLabel
LIMIT 15
"""
run_query(q4, "[Finance] Stock exchanges by country")

# ── QUERY 5: [Legal] Countries that have a written constitution ──────────────
q5 = """
SELECT ?country ?countryLabel ?constitutionDate WHERE {
  ?country  wdt:P31   wd:Q3624078 ;         # sovereign state
            wdt:P35   ?head .                # has head of state (proxy for being active)
  OPTIONAL { ?country wdt:P2761 ?constitutionDate . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
ORDER BY ?constitutionDate
LIMIT 12
"""
run_query(q5, "[Legal] Countries with constitution dates")

# ── QUERY 6: [HW/Chip] Microprocessor families ───────────────────────────────
q6 = """
SELECT ?chip ?chipLabel ?manufacturer ?manufacturerLabel ?year WHERE {
  ?chip  wdt:P279   wd:Q5765820 .          # subclass of microprocessor
  OPTIONAL { ?chip  wdt:P176  ?manufacturer . }
  OPTIONAL { ?chip  wdt:P571  ?year . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
LIMIT 15
"""
run_query(q6, "[HW/Chip] Microprocessor families")

# ── QUERY 7: [OS/Linux] Linux distributions and their base ───────────────────
q7 = """
SELECT ?distro ?distroLabel ?baseLabel WHERE {
  ?distro  wdt:P31  wd:Q131379 .            # instance of Linux distribution
  OPTIONAL { ?distro wdt:P144 ?base . }     # based on
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
ORDER BY ?distroLabel
LIMIT 20
"""
run_query(q7, "[OS/Linux] Linux distributions and their bases")

# ── QUERY 8: [Math] Mathematicians born before 1700 ─────────────────────────
q8 = """
SELECT ?person ?personLabel ?birthYear WHERE {
  ?person  wdt:P31    wd:Q5 ;
           wdt:P106   wd:Q170790 ;           # occupation: mathematician
           wdt:P569   ?birthDate .
  BIND (YEAR(?birthDate) AS ?birthYear)
  FILTER (?birthYear < 1700)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
ORDER BY ?birthYear
LIMIT 10
"""
run_query(q8, "[Math] Early mathematicians (born before 1700)")

print("""
=== Try it yourself ===
  1. Open https://query.wikidata.org
  2. Paste any query above
  3. Hit Ctrl+Enter to run
  4. Toggle the graph/map/chart view for visual output

KEY INSIGHT:
  Wikidata is an ontology in production at planetary scale.
  Every P-ID is a property with a domain and range.
  Every Q-ID is an individual or a class.
  wdt:P279* is a SPARQL property path traversing the subclassOf chain.

  The queries you ran on your 50-triple local graph
  are structurally identical to these Wikidata queries.
  Scale changes; the concepts don't.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: [HR/Workplace] Find the Wikidata Q-IDs for 3 large corporations.
        Write a SPARQL query that returns their CEO, founding date, and
        number of employees (wdt:P1128).

TODO 2: [Physics] Find all particles that are subclasses of 'hadron' (wd:Q186439)
        using the wdt:P279* path. How many are there?
        Compare: how many would you get without the * (just one level)?

TODO 3: Write a query that finds all Nobel Prize categories (not just Physics)
        and for each, the country with the most laureates.
        Hint: use GROUP BY + COUNT, and follow wdt:P27 (country of citizenship).
"""

# ── SOLUTIONS ─────────────────────────────────────────────────────────────────

# TODO 1: [HR/Workplace] CEOs, founding dates, and employee counts for large corporations
# Wikidata Q-IDs used:
#   Q380       = Google (Alphabet)
#   Q312       = Apple Inc.
#   Q117       = Microsoft
# Properties:
#   P169       = chief executive officer
#   P571       = inception (founding date)
#   P1128      = number of employees

todo1_q = """
SELECT ?corp ?corpLabel ?ceoLabel ?founded ?employees WHERE {
  VALUES ?corp { wd:Q380 wd:Q312 wd:Q117 }
  OPTIONAL { ?corp wdt:P169 ?ceo . }
  OPTIONAL { ?corp wdt:P571 ?founded . }
  OPTIONAL { ?corp wdt:P1128 ?employees . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
"""
run_query(todo1_q, "[HR/Workplace] Google / Apple / Microsoft — CEO, founding date, employees")

# TODO 2: [Physics] Hadron subclasses — one level vs transitive closure
todo2_one_level = """
SELECT (COUNT(DISTINCT ?particle) AS ?count) WHERE {
  ?particle wdt:P279 wd:Q186439 .   # direct subclass of hadron only
}
"""
todo2_transitive = """
SELECT (COUNT(DISTINCT ?particle) AS ?count) WHERE {
  ?particle wdt:P279+ wd:Q186439 .  # all transitive subclasses of hadron
}
"""
run_query(todo2_one_level,  "[Physics] Direct subclasses of hadron (1 level, no *)")
run_query(todo2_transitive, "[Physics] All transitive subclasses of hadron (P279+)")
# Explanation: P279+ (one or more) traverses the full subclass tree.
# Typically you'll see a much larger count with + because meson, baryon,
# quark-level particles etc. are nested several levels deep.

# TODO 3: Nobel Prize categories and the country with the most laureates per category
# Strategy: for each Nobel prize type, count laureates grouped by country of citizenship,
# then keep the maximum per prize.  Wikidata lacks a single-step "top country per prize"
# aggregation, so we count (prize, country, #laureates) and let the caller inspect.
# A full "top-1 per group" needs a sub-SELECT or VALUES trick; we return the ranked list.

todo3_q = """
SELECT ?prizeLabel ?countryLabel (COUNT(DISTINCT ?person) AS ?laureateCount) WHERE {
  ?person  wdt:P31  wd:Q5 ;               # human
           wdt:P166 ?prize ;              # award
           wdt:P27  ?country .            # country of citizenship
  ?prize   wdt:P31  wd:Q7191 .           # prize is a Nobel Prize
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en" }
}
GROUP BY ?prize ?prizeLabel ?country ?countryLabel
ORDER BY ?prizeLabel DESC(?laureateCount)
LIMIT 30
"""
run_query(todo3_q, "[Nobel] Prize categories × country laureate counts (top 30 rows)")
