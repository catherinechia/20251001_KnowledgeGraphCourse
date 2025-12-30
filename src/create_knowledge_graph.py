#!/usr/bin/env python3

####################################################################################
# Libraries
from rdflib import Namespace
# from rdflib.namespace import CSVW, DC, DCAT, DCTERMS, DOAP, FOAF, ODRL2, ORG, OWL, \
#                            PROF, PROV, RDF, RDFS, SDO, SH, SKOS, SOSA, SSN, TIME, \
#                            VOID, XMLNS, XSD
from rdflib import URIRef, BNode, Literal # BNode is for blank nodes, Literal is for literal values, URIRef is for predicates and some subjects/objects where URI is known


####################################################################################
n = Namespace("http://digital_pathology.org/")

def create_namespaces():
