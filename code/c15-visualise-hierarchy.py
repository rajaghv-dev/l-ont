"""
c15 — Visualise a Class Hierarchy
===================================
INTUITION FIRST:
  A hierarchy is a graph. Humans understand graphs visually.
  Reading 300 lines of Turtle is much harder than seeing the tree.

  Visualisation is not decoration — it is a debugging tool.
  When you render your ontology, you immediately see:
    - Classes that have too many or too few children
    - Missing connections you forgot to add
    - Cycles that shouldn't be there
    - Isolated nodes (things you defined but never connected)

  This exercise extracts the class structure from an RDF graph
  and renders it as an interactive HTML page using pyvis.

REFERENCE:
  pyvis docs: https://pyvis.readthedocs.io
  networkx docs: https://networkx.org/documentation/stable/
  rdflib + networkx: https://rdflib.readthedocs.io/en/stable/utilities.html
"""

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, XSD, OWL
import networkx as nx

EX = Namespace("http://example.org/")

# ── Build a multi-domain ontology to visualise ───────────────────────────────
g = Graph()
g.bind("ex", EX)

hierarchies = {
    # [Medical] Drug hierarchy
    "Drug":             None,
    "Antibiotic":       "Drug",
    "Antiviral":        "Drug",
    "Analgesic":        "Drug",
    "BetaLactam":       "Antibiotic",
    "Penicillin":       "BetaLactam",
    "Cephalosporin":    "BetaLactam",
    "Fluoroquinolone":  "Antibiotic",

    # [Finance] Instrument hierarchy
    "FinancialInstrument": None,
    "Equity":           "FinancialInstrument",
    "CommonStock":      "Equity",
    "PreferredStock":   "Equity",
    "Debt":             "FinancialInstrument",
    "Bond":             "Debt",
    "CorporateBond":    "Bond",
    "GovernmentBond":   "Bond",
    "Derivative":       "FinancialInstrument",

    # [OS/Linux] File system objects
    "FSObject":         None,
    "File":             "FSObject",
    "RegularFile":      "File",
    "ExecutableFile":   "RegularFile",
    "SharedLibrary":    "ExecutableFile",
    "Directory":        "FSObject",
    "SymLink":          "FSObject",
    "SpecialFile":      "File",
    "BlockDevice":      "SpecialFile",
    "CharDevice":       "SpecialFile",
}

for cls, parent in hierarchies.items():
    g.add((EX[cls], RDF.type, OWL.Class))
    if parent:
        g.add((EX[cls], RDFS.subClassOf, EX[parent]))

# ── Extract to networkx DiGraph ───────────────────────────────────────────────
def rdf_to_nx(rdf_graph, relation=RDFS.subClassOf):
    """Extract a directed graph from rdflib using the given property."""
    nx_graph = nx.DiGraph()
    for s, p, o in rdf_graph.triples((None, relation, None)):
        s_label = str(s).split('/')[-1]
        o_label = str(o).split('/')[-1]
        nx_graph.add_node(s_label)
        nx_graph.add_node(o_label)
        nx_graph.add_edge(s_label, o_label, label="subClassOf")
    return nx_graph

nxg = rdf_to_nx(g)
print(f"NetworkX graph: {nxg.number_of_nodes()} nodes, {nxg.number_of_edges()} edges")

# ── Basic stats with networkx ─────────────────────────────────────────────────
print("\n=== Hierarchy statistics ===")
roots = [n for n in nxg.nodes if nxg.in_degree(n) == 0]
leaves = [n for n in nxg.nodes if nxg.out_degree(n) == 0]
print(f"  Root classes (no parent):  {sorted(roots)}")
print(f"  Leaf classes (no children): {sorted(leaves)[:5]} ... ({len(leaves)} total)")
print(f"  Max depth: {nx.dag_longest_path_length(nxg) if nx.is_directed_acyclic_graph(nxg) else 'N/A (has cycle!)'}")

# Nodes with most children
children_count = [(n, nxg.in_degree(n)) for n in nxg.nodes]
children_count.sort(key=lambda x: -x[1])
print(f"\n  Most subclasses:")
for name, count in children_count[:5]:
    if count > 0:
        print(f"    {name:25s}  ← {count} direct subclasses")

# ── Colour-code by domain ──────────────────────────────────────────────────────
domain_colors = {
    # Medical — green
    "Drug": "#4CAF50", "Antibiotic": "#66BB6A", "Antiviral": "#66BB6A",
    "Analgesic": "#66BB6A", "BetaLactam": "#81C784", "Penicillin": "#A5D6A7",
    "Cephalosporin": "#A5D6A7", "Fluoroquinolone": "#A5D6A7",
    # Finance — blue
    "FinancialInstrument": "#2196F3", "Equity": "#42A5F5", "CommonStock": "#64B5F6",
    "PreferredStock": "#64B5F6", "Debt": "#42A5F5", "Bond": "#64B5F6",
    "CorporateBond": "#90CAF9", "GovernmentBond": "#90CAF9",
    "Derivative": "#42A5F5",
    # OS — orange
    "FSObject": "#FF9800", "File": "#FFA726", "RegularFile": "#FFB74D",
    "ExecutableFile": "#FFCC80", "SharedLibrary": "#FFE0B2",
    "Directory": "#FFA726", "SymLink": "#FFA726",
    "SpecialFile": "#FFB74D", "BlockDevice": "#FFCC80", "CharDevice": "#FFCC80",
}

# ── Render with pyvis ─────────────────────────────────────────────────────────
try:
    from pyvis.network import Network

    net = Network(
        height="750px",
        width="100%",
        directed=True,
        bgcolor="#1a1a2e",
        font_color="#eee",
        notebook=False,
    )
    net.set_options("""
    {
      "physics": {
        "hierarchicalRepulsion": {
          "centralGravity": 0.1,
          "springLength": 120,
          "nodeDistance": 160
        },
        "solver": "hierarchicalRepulsion"
      },
      "layout": {
        "hierarchical": {
          "enabled": true,
          "direction": "UD",
          "sortMethod": "directed"
        }
      }
    }
    """)

    for node in nxg.nodes:
        color = domain_colors.get(node, "#9E9E9E")
        net.add_node(
            node,
            label=node,
            color=color,
            size=20 + nxg.in_degree(node) * 5,  # bigger = more subclasses
            title=f"{node}\n{nxg.in_degree(node)} subclasses / {nxg.out_degree(node)} parent(s)",
        )
    for src, tgt in nxg.edges:
        net.add_edge(src, tgt, color="#555", arrows="to")

    output_file = "hierarchy.html"
    net.write_html(output_file)
    print(f"\n  Rendered to {output_file} — open in a browser.")
    print("  Green = Medical  |  Blue = Finance  |  Orange = OS/Linux")
    print("  Node size = number of subclasses")

except ImportError:
    print("\n  pyvis not installed — showing text tree instead.\n")
    # Fallback: ASCII tree
    def print_tree(graph, node, prefix="", visited=None):
        if visited is None:
            visited = set()
        if node in visited:
            return
        visited.add(node)
        children = sorted([s for s, t in graph.edges if t == node])
        print(f"{prefix}{node}")
        for i, child in enumerate(children):
            connector = "└── " if i == len(children) - 1 else "├── "
            print_tree(graph, child, prefix + ("    " if i == len(children) - 1 else "│   ") + connector[:-4], visited)

    for root in sorted(roots):
        print(f"\n{'='*30}\n{root}")
        print_tree(nxg, root, "  ")

# ── Compute metrics useful for ontology quality ───────────────────────────────
print("\n=== Ontology quality metrics ===")
print(f"  Breadth (leaf/root ratio):     {len(leaves)}/{len(roots)} = {len(leaves)/max(len(roots),1):.1f}")
print(f"  Average branching factor:      {nxg.number_of_edges()/max(nxg.number_of_nodes(),1):.2f}")
is_dag = nx.is_directed_acyclic_graph(nxg)
print(f"  Is a DAG (no cycles):          {is_dag}")
if not is_dag:
    cycles = list(nx.simple_cycles(nxg))
    print(f"  Cycles detected: {cycles[:3]}")

print("""
KEY INSIGHT:
  Visualisation reveals structure that text hides.
  When you render your ontology and see:
    - A class with 30 children and no axioms → probably too vague
    - A long chain A→B→C→D→E with no branches → probably over-engineered
    - An isolated node → you defined it but never connected it
    - A cycle (A subClassOf B, B subClassOf A) → logical contradiction

  Always visualise before declaring an ontology "done".
  The human eye is the best ontology debugger.
""")

# ── TODO exercises ────────────────────────────────────────────────────────────
"""
TODO 1: Add a [Physics] particle hierarchy to the graph
        (Particle > Fermion/Boson > Quark/Lepton/Gauge Boson > specific particles).
        Regenerate the visualisation. Does it still look balanced?

TODO 2: Deliberately add a cycle (ex:A subClassOf ex:B, ex:B subClassOf ex:A).
        The code already detects it. What does a cycle mean ontologically?
        Fix it and re-render.

TODO 3: [HW/Chip] Add an ARM CPU hierarchy (ARMCore > Cortex-A/M/R > specific models).
        Colour them differently from the other domains.
        Use networkx to compute the longest path from the root to any leaf
        in the chip hierarchy — what does that depth tell you about
        the level of granularity of your model?
"""
