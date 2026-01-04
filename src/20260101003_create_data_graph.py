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
def visualize(g, output_path="ontology_graph.png"):
    """Render the RDF graph to a PNG file for offline viewing."""
    stream = io.StringIO()
    rdf2dot(g, stream)
    dg = pydotplus.graph_from_dot_data(stream.getvalue())
    dg.write_png(output_path)
    print(f"Graph written to {output_path}")


####################################################################################
dir_out = r"C:\Users\Catherine\OneDrive - Erasmus MC\PhD\Histogenomics\20251001_KG\data"

output_data_ttl = os.path.join(dir_out, "data.ttl")
output_data_png = os.path.join(dir_out, "plt_data_graph.png")

####################################################################################
# TBox - Ontology/Schema Definition
####################################################################################

# Define namespace for WSI ontology
WSI = Namespace("http://example.org/onto_wsi#")

####################################################################################
# ABox - Instance Data Graph
####################################################################################

g_data = Graph()
g_data.bind("wsi", WSI)
g_data.bind("rdfs", RDFS)
g_data.bind("xsd", XSD)
g_data.bind("prov", PROV)


# Create WSI instances
wsi1 = WSI["wsi_001"]
g_data.add((wsi1, RDF.type, WSI.WholeSlideImage))
g_data.add((wsi1, RDFS.label, Literal("Sample WSI 001", datatype=XSD.string)))

wsi2 = WSI["wsi_002"]
g_data.add((wsi2, RDF.type, WSI.WholeSlideImage))
g_data.add((wsi2, RDFS.label, Literal("Sample WSI 002", datatype=XSD.string)))

# Create Patch instances for wsi1 and wsi2
patch1 = WSI["patch_001"]
g_data.add((patch1, RDF.type, WSI.Patch))
g_data.add((patch1, RDFS.label, Literal("Patch 001", datatype=XSD.string)))
g_data.add((patch1, WSI.isPatchOf, wsi1))
g_data.add((patch1, WSI.rowIndex, Literal(0, datatype=XSD.integer)))
g_data.add((wsi1, WSI.hasPatch, patch1))

patch2 = WSI["patch_002"]
g_data.add((patch2, RDF.type, WSI.Patch))
g_data.add((patch2, RDFS.label, Literal("Patch 002", datatype=XSD.string)))
g_data.add((patch2, WSI.isPatchOf, wsi1))
g_data.add((patch2, WSI.rowIndex, Literal(1, datatype=XSD.integer)))
g_data.add((wsi1, WSI.hasPatch, patch2))

patch3 = WSI["patch_003"]
g_data.add((patch3, RDF.type, WSI.Patch))
g_data.add((patch3, RDFS.label, Literal("Patch 003", datatype=XSD.string)))
g_data.add((patch3, WSI.isPatchOf, wsi2))
g_data.add((patch3, WSI.rowIndex, Literal(0, datatype=XSD.integer)))
g_data.add((wsi2, WSI.hasPatch, patch3))

# Create Annotation instances
annot1 = WSI["annotation_001"]
g_data.add((annot1, RDF.type, WSI.Annotation))
g_data.add((annot1, RDFS.label, Literal("Tumor annotation", datatype=XSD.string)))
g_data.add((patch1, WSI.hasAnnotation, annot1))

annot2 = WSI["annotation_002"]
g_data.add((annot2, RDF.type, WSI.Annotation))
g_data.add((annot2, RDFS.label, Literal("Normal tissue annotation", datatype=XSD.string)))
g_data.add((patch2, WSI.hasAnnotation, annot2))

# Create FeatureStore instances
store1 = WSI["featurestore_001"]
g_data.add((store1, RDF.type, WSI.FeatureStore))
g_data.add((store1, RDFS.label, Literal("Feature Store H5", datatype=XSD.string)))
g_data.add((store1, WSI.featureType, Literal("embedding", datatype=XSD.string)))
g_data.add((store1, WSI.embeddingDim, Literal(768, datatype=XSD.integer)))
g_data.add((store1, WSI.logicalResource, Literal("features.h5", datatype=XSD.string)))

# Link patches to feature store
g_data.add((patch1, WSI.storedIn, store1))
g_data.add((patch2, WSI.storedIn, store1))
g_data.add((patch3, WSI.storedIn, store1))

# Create Provenance instances
activity1 = WSI["activity_001"]
g_data.add((activity1, RDF.type, PROV.Activity))
g_data.add((activity1, RDFS.label, Literal("Feature extraction", datatype=XSD.string)))
g_data.add((store1, PROV.wasGeneratedBy, activity1))
g_data.add((activity1, PROV.used, wsi1))
g_data.add((activity1, PROV.used, wsi2))

# Serialize the instance data to a Turtle file
g_data.serialize(destination=output_data_ttl, format='turtle')
print(f"Instance data written to {output_data_ttl}")

# Visualize the data graph using pydotplus and graphviz
visualize(g_data, output_path=output_data_png)
