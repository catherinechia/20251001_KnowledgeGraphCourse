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

output_onto_skin_ttl = os.path.join(dir_out, "ontology_skin.ttl")
output_onto_wsi_ttl = os.path.join(dir_out, "ontology_wsi.ttl")
output_onto_skin_wsi_ttl = os.path.join(dir_out, "ontology_skin_wsi.ttl")
output_graph_png = os.path.join(dir_out, "ontology_skin_graph.png")

####################################################################################
#TBoxes
####################################################################################
# Create ontology_skin.ttl
#The graph is the container for all ontology triples.
g_skin = Graph()

SKIN = Namespace("http://example.org/onto_skin#")
g_skin.bind("skin", SKIN)
g_skin.bind("rdfs", RDFS)
g_skin.bind("xsd", XSD)

##############################################
# Read csv
df_class = pd.read_csv(path_classes)

#Create a new column "class_uri" by lowercasing the values in the "class" column and replacing spaces with underscores
df_class['class_uri'] = df_class['class'].str.lower().str.replace(' ', '_')

##############################################
# Add classes to the graph
for index, row in df_class.iterrows():
    class_uri = SKIN[row['class_uri']]
    g_skin.add((class_uri, RDF.type, RDFS.Class))
    g_skin.add((class_uri, RDFS.label, Literal(row['class'], datatype=XSD.string)))
    g_skin.add((class_uri, SKIN.snomed_ct_code, Literal(row['code'], datatype=XSD.string)))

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
            g_skin.add((child_uri, RDFS.subClassOf, parent_uri))

##############################################
# Serialize the graph to a Turtle file
g_skin.serialize(destination=output_onto_skin_ttl, format='turtle')

# Visualization of graph using pydotplus and graphviz
def visualize(g, output_path="ontology_graph.png"):
    """Render the RDF graph to a PNG file for offline viewing."""
    stream = io.StringIO()
    rdf2dot(g, stream)
    dg = pydotplus.graph_from_dot_data(stream.getvalue())
    dg.write_png(output_path)
    print(f"Graph written to {output_path}")

visualize(g_skin, output_path=output_graph_png)

# Visualization of graph using networkx
#https://colab.research.google.com/github/descepolo/rdf-network-analysis/blob/master/rdf-network-analysis.ipynb#scrollTo=M6BCp5-ix1wI
# Conversion of rdflib.Graph to networkx.Graph
g_networkx = rdflib_to_networkx_graph(g_skin)

plt.plot()
nx.draw(g_networkx, with_labels=True, font_size=4, node_size=10, node_color="lightblue", font_color="black", arrows=True)
plt.show()


##############################################
# Create ontology_wsi.ttl
# Create a new graph for WSI ontology
g_wsi = Graph()

WSI = Namespace("http://example.org/onto_wsi#")
g_wsi.bind("wsi", WSI)
g_wsi.bind("rdfs", RDFS)
g_wsi.bind("xsd", XSD)

# Define WSI classes
wsi_classes = {
    'WholeSlideImage': 'Whole Slide Image',
    'SlideID': 'Slide Identifier',
    'Stain': 'Staining Method',
    'SlideLabel': 'Slide Label',
    'Patch': 'Image Patch',
    'PatchSize': 'Patch Size',
    'PatchMPP': 'Patch Microns Per Pixel',
    'PatchAnnotation': 'Patch Annotation',
    'PatchEmbeddings': 'Patch Embeddings',
    'Encoder': 'Encoder Model'
}

# Add classes to the WSI graph
for class_name, label in wsi_classes.items():
    class_uri = WSI[class_name]
    g_wsi.add((class_uri, RDF.type, RDFS.Class))
    g_wsi.add((class_uri, RDFS.label, Literal(label, datatype=XSD.string)))

# Define hierarchies
# WholeSlideImage children: SlideID, Stain, SlideLabel, Patch
g_wsi.add((WSI.SlideID, RDFS.subClassOf, WSI.WholeSlideImage))
g_wsi.add((WSI.Stain, RDFS.subClassOf, WSI.WholeSlideImage))
g_wsi.add((WSI.SlideLabel, RDFS.subClassOf, WSI.WholeSlideImage))
g_wsi.add((WSI.Patch, RDFS.subClassOf, WSI.WholeSlideImage))

# Patch children: PatchSize, PatchMPP, PatchAnnotation, PatchEmbeddings, Encoder
g_wsi.add((WSI.PatchSize, RDFS.subClassOf, WSI.Patch))
g_wsi.add((WSI.PatchMPP, RDFS.subClassOf, WSI.Patch))
g_wsi.add((WSI.PatchAnnotation, RDFS.subClassOf, WSI.Patch))
g_wsi.add((WSI.PatchEmbeddings, RDFS.subClassOf, WSI.Patch))
g_wsi.add((WSI.Encoder, RDFS.subClassOf, WSI.Patch))

# Serialize the WSI graph to a Turtle file
g_wsi.serialize(destination=output_onto_wsi_ttl, format='turtle')
print(f"WSI ontology written to {output_onto_wsi_ttl}")

# Visualization of WSI graph
visualize(g_wsi, output_path=os.path.join(dir_out, "ontology_wsi_graph.png"))

##############################################
# Create ontology_skin_wsi.ttl - Bridge skin and WSI ontologies via imports
# Create a combined graph that imports both ontologies and adds linking properties
from rdflib.namespace import OWL

g_combined = Graph()

# Define the bridge namespace as the main ontology namespace
BRIDGE = Namespace("http://example.org/onto_skin_wsi#")

# Bind namespaces for the combined graph
g_combined.bind("bridge", BRIDGE)
g_combined.bind("skin", SKIN)
g_combined.bind("wsi", WSI)
g_combined.bind("owl", OWL)
g_combined.bind("rdfs", RDFS)
g_combined.bind("xsd", XSD)

# Define this as an OWL Ontology that imports the other two
ontology_uri = BRIDGE[""]
g_combined.add((ontology_uri, RDF.type, OWL.Ontology))
g_combined.add((ontology_uri, OWL.imports, SKIN[""])) 
g_combined.add((ontology_uri, OWL.imports, WSI[""]))

# Bridge PatchAnnotation with skin classes that have snomed_ct_code
# Create a property to link PatchAnnotation instances to skin diagnosis classes
g_combined.add((BRIDGE.hasAnnotationClass, RDF.type, OWL.ObjectProperty))
g_combined.add((BRIDGE.hasAnnotationClass, RDFS.label, Literal("has annotation class", datatype=XSD.string)))
g_combined.add((BRIDGE.hasAnnotationClass, RDFS.domain, WSI.PatchAnnotation))
g_combined.add((BRIDGE.hasAnnotationClass, RDFS.range, SKIN.snomed_ct_concept))
g_combined.add((BRIDGE.hasAnnotationClass, RDFS.comment, 
                Literal("Links a patch annotation to a SNOMED CT concept from the skin ontology, enabling pathology diagnoses to be associated with image patches.", 
                        datatype=XSD.string)))

# Serialize the combined graph to a Turtle file
g_combined.serialize(destination=output_onto_skin_wsi_ttl, format='turtle')
print(f"Combined skin-WSI ontology written to {output_onto_skin_wsi_ttl}")

##############################################
# Visualize the combined graph using networkx
g_combined_networkx = rdflib_to_networkx_graph(g_combined)
plt.plot()
nx.draw(g_combined_networkx, with_labels=True, font_size=4, node_size=10, node_color="lightgreen", font_color="black", arrows=True)
plt.show()
##############################################