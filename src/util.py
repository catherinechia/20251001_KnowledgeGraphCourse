#!/usr/bin/env python3

# Libraries
import io
from rdflib.tools.rdf2dot import rdf2dot
import pydotplus
import graphviz

# Set os.environ["PATH"] for graphviz. C:\Users\Catherine\AppData\Local\Programs\Python\Python312\Lib\site-packages\pydotplus\graphviz.py
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin" 


####################################################################################
# Visualization of graph using pydotplus and graphviz
def visualize(g, output_path="ontology_graph.png"):
    """Render the RDF graph to a PNG file for offline viewing."""
    stream = io.StringIO()
    rdf2dot(g, stream)
    dg = pydotplus.graph_from_dot_data(stream.getvalue())
    dg.write_png(output_path)
    print(f"Graph written to {output_path}")