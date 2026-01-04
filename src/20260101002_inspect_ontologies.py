#!/usr/bin/env python3
####################################################################################
# Inspect ontologies using rdflib and visualize with pydotplus and graphviz

####################################################################################
# Libraries
#from rdflib import Graph, Namespace, URIRef, BNode, Literal

from rdflib import Graph, Namespace, RDF, RDFS, Literal
from rdflib.namespace import XSD
from rdflib.tools.rdf2dot import rdf2dot
from rdflib.extras.external_graph_libs import rdflib_to_networkx_graph
from rdflib.namespace import PROV
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import os
import io
import pydotplus
import graphviz

# Set os.environ["PATH"] for graphviz. C:\Users\Catherine\AppData\Local\Programs\Python\Python312\Lib\site-packages\pydotplus\graphviz.py
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin" 

# Visualization function
def visualize(g, path="ontology_graph.png"):
    """Render the RDF graph to a PNG file for offline viewing."""
    stream = io.StringIO()
    rdf2dot(g, stream)
    dg = pydotplus.graph_from_dot_data(stream.getvalue())
    dg.write_png(path)
    print(f"Graph written to {path}")


####################################################################################
dir_out = r"C:\Users\Catherine\OneDrive - Erasmus MC\PhD\Histogenomics\20251001_KG\data"

onto_upper_ttl = os.path.join(dir_out, 'onto', "uppero.ttl")
onto_skin_ttl = os.path.join(dir_out, 'onto', "smo.ttl")
onto_wsi_ttl = os.path.join(dir_out, 'onto', "wsio.ttl")
onto_patch_ttl = os.path.join(dir_out, 'onto', "po.ttl")
onto_feat_ttl = os.path.join(dir_out, 'onto', "fo.ttl")
onto_anno_ttl = os.path.join(dir_out, 'onto', "ao.ttl")

output_plt_uppero_png = os.path.join(dir_out, 'fig', "plt_uppero.png")
output_plt_smo_png = os.path.join(dir_out, 'fig', "plt_smo.png")
output_plt_wsio_png = os.path.join(dir_out, 'fig', "plt_wsio.png")
output_plt_po_png = os.path.join(dir_out, 'fig', "plt_po.png")
output_plt_fo_png = os.path.join(dir_out, 'fig', "plt_fo.png")
output_plt_ao_png = os.path.join(dir_out, 'fig', "plt_ao.png")

output_combined_except_smo_png = os.path.join(dir_out, 'fig', "plt_combined_except_smo.png")
output_combined_except_smo_cleaned_png = os.path.join(dir_out, 'fig', "plt_combined_except_smo_cleaned.png")
output_combined_classes_png = os.path.join(dir_out, 'fig', "plt_combined_classes.png")

output_combined_ttl = os.path.join(dir_out, 'onto', "combined.ttl")
output_combined_except_smo_ttl = os.path.join(dir_out, 'onto', "combined_except_smo.ttl")
####################################################################################
# Load ontologies
g_upper = Graph()
g_upper.parse(onto_upper_ttl, format="turtle")

g_smo = Graph()
g_smo.parse(onto_skin_ttl, format="turtle")

g_wsio = Graph()
g_wsio.parse(onto_wsi_ttl, format="turtle")

g_po = Graph()
g_po.parse(onto_patch_ttl, format="turtle")

g_fo = Graph()
g_fo.parse(onto_feat_ttl, format="turtle")

g_anno = Graph()
g_anno.parse(onto_anno_ttl, format="turtle")

####################################################################################

# Visualize the data graph
visualize(g_upper, path=output_plt_uppero_png)
visualize(g_smo, path=output_plt_smo_png)
visualize(g_wsio, path=output_plt_wsio_png) 
visualize(g_po, path=output_plt_po_png)
visualize(g_fo, path=output_plt_fo_png)
visualize(g_anno, path=output_plt_ao_png)

# Combine all except SMO for a clearer overview
g_all = g_upper + g_smo + g_wsio + g_po + g_fo + g_anno
g_combined = g_upper + g_wsio + g_po + g_fo + g_anno
visualize(g_combined, path=output_combined_except_smo_png)

# Export combined ontologies
g_all.serialize(destination=output_combined_ttl, format="turtle")
g_combined.serialize(destination=output_combined_except_smo_ttl, format="turtle")

# In each ontology, keep only triples where https://catherinechia.github.io is in the string, and where prov is in the predicate
# Exclude global OWL/RDF type definitions (Class, ObjectProperty, DatatypeProperty, etc.)
g_combined_cleaned = Graph()
for s, p, o in g_combined:
    # Skip rdf:type triples pointing to OWL/RDF meta-classes
    if p == RDF.type and (o in [OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology, RDF.Property]):
        continue
    #
    #if "catherinechia.github.io" in str(s) or "catherinechia.github.io" in str(o) or str(p).startswith(str(PROV)):
    print(s, p, o)
    g_combined_cleaned.add((s, p, o))
    
visualize(g_combined_cleaned, path=output_combined_except_smo_cleaned_png)

# Visualize only classes and their subclass relationships, no properties
g_combined_classes = Graph()
for s, p, o in g_combined:
    # Skip rdf:type triples pointing to OWL/RDF meta-classes
    if p == RDF.type and (o in [OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology, RDF.Property]):
        continue
    if p == RDFS.subClassOf:
        g_combined_classes.add((s, p, o))

visualize(g_combined_classes, path=output_combined_classes_png)
