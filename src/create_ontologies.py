#!/usr/bin/env python3
####################################################################################
# Lindman, K., Rose, J. F., Lindvall, M., Lundström, C., & Treanor, D. (2019). Annotations, Ontologies, and Whole Slide Images - Development of an Annotated Ontology-Driven Whole Slide Image Library of Normal and Abnormal Human Tissue. Journal of pathology informatics, 10, 22. https://doi.org/10.4103/jpi.jpi_81_18
# https://browser.ihtsdotools.org/?&acceptLicense=true

## Dependencies
# pip install pydotplus
# pip install graphviz, install https://www.graphviz.org/download/

####################################################################################
# Libraries
#from rdflib import Graph, Namespace, URIRef, BNode, Literal

from rdflib import Graph, Namespace, RDF, RDFS, Literal
from rdflib.namespace import XSD
from rdflib.tools.rdf2dot import rdf2dot
from rdflib.extras.external_graph_libs import rdflib_to_networkx_graph
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import os
import io
import pydotplus
import graphviz

# Set os.environ["PATH"] for graphviz. C:\Users\Catherine\AppData\Local\Programs\Python\Python312\Lib\site-packages\pydotplus\graphviz.py
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin" 


####################################################################################
path_classes = r"C:\Users\Catherine\OneDrive - Erasmus MC\PhD\Histogenomics\20251001_KG\data\snomed_ct_codes.csv"
dir_out = r"C:\Users\Catherine\OneDrive - Erasmus MC\PhD\Histogenomics\20251001_KG\data"

output_ontology_ttl = os.path.join(dir_out, "skin_ontology.ttl")
output_graph_png = os.path.join(dir_out, "skin_ontology_graph.png")

####################################################################################
#TBox
#The graph is the container for all ontology triples.
g = Graph()

SKIN = Namespace("http://example.org/ontology#")
g.bind("skin", SKIN)
g.bind("rdfs", RDFS)
g.bind("xsd", XSD)

##############################################
# Read csv
df_class = pd.read_csv(path_classes)

#Create a new column "class_uri" by lowercasing the values in the "class" column and replacing spaces with underscores
df_class['class_uri'] = df_class['class'].str.lower().str.replace(' ', '_')

# Add classes to the graph
for index, row in df_class.iterrows():
    class_uri = SKIN[row['class_uri']]
    g.add((class_uri, RDF.type, RDFS.Class))
    g.add((class_uri, RDFS.label, Literal(row['class'], datatype=XSD.string)))
    g.add((class_uri, SKIN.snomed_ct_code, Literal(row['code'], datatype=XSD.string)))

# Column "child" contains subclass codes. Define hierachies based on these codes.
for index, row in df_class.iterrows():
    if pd.notna(row['child']):
        parent_code = row['code']
        child_codes = str(row['child']).split(',')
        # If child_code == ['-1'], skip
        if child_codes == ['-1']:
            continue
        #print(f"Parent code: {parent_code}, Child codes: {child_codes}")
        parent_uri = SKIN[df_class.loc[df_class['code'] == parent_code, 'class_uri'].values[0]]
        for child_code in child_codes:
            child_uri = SKIN[df_class.loc[df_class['code'] == float(child_code.strip()), 'class_uri'].values[0]]
            g.add((child_uri, RDFS.subClassOf, parent_uri))

# Serialize the graph to a Turtle file
g.serialize(destination=output_ontology_ttl, format='turtle')

# Visualization of graph using pydotplus and graphviz
def visualize(g, output_path="ontology_graph.png"):
    """Render the RDF graph to a PNG file for offline viewing."""
    stream = io.StringIO()
    rdf2dot(g, stream)
    dg = pydotplus.graph_from_dot_data(stream.getvalue())
    dg.write_png(output_path)
    print(f"Graph written to {output_path}")

visualize(g, output_path=output_graph_png)

# Visualization of graph using networkx
#https://colab.research.google.com/github/descepolo/rdf-network-analysis/blob/master/rdf-network-analysis.ipynb#scrollTo=M6BCp5-ix1wI
# Conversion of rdflib.Graph to networkx.Graph
g_networkx = rdflib_to_networkx_graph(g)

plt.plot()
nx.draw(g_networkx, with_labels=True, font_size=4, node_size=10, node_color="lightblue", font_color="black", arrows=True)
plt.show()