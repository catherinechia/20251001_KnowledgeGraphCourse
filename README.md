## Project Title

Personal hackathon - skin knowledge graph

## Description

This repository stores and showcases a knowledge graph of skin H&E images, and its application in patch segmentation using self-supervised clustering methods. 

## Scope and purpose of the ontology
1. Domain: computational pathology ontology for patch segmentation
2. Competency questions: Rich descriptions of individual H&E patches
3. Level of formality: light weight taxonomy based on SNOMED CT 

### Core ontology elements

```
Classes: 

```

![alt text](data/skin_ontology_graph.png)
![alt text](data/skin_ontology_graph_networkx.png)
![alt text](data/ontology_wsi_graph.png)


### Dependencies
##### Ontology
* RDFlib

##### Knowledge graph


##### Computational pathology
* slide2vec - For tissue segmentation, patching and feature extraction (see Feature extractor)
* UNI - Feature extractor. Vector length 1024
* Virchow2 - Feature extractor. Vector length 1280 (CLS-only), 2560 (CLS + patch tokens)

### Dependencies considered
* Owlready2 - https://owlready2.readthedocs.io/en/v0.49/



## License

This project is licensed under the [NAME HERE] License - see the LICENSE.md file for details

## Acknowledgments
