## Project Title

Personal hackathon - skin knowledge graph with one example application

## Description

This repository stores and showcases a knowledge graph of skin H&E images, and its application in patch segmentation (classification) using self-supervised clustering methods. Goal: tissue substructure segmentation. METHODS. Data: H&E whole slide images, resolution (5x or 4mpp), patch size 224, overlap 0, features UNI (1024 vector length) and Virchow2 (2560). Annotation: 10x slide annotations. Clustering: incremental clustering with pseudo-label. Analysis: qualitative inspection of skin tissues in 3 layers: epidermis, dermis and subcutaneous.

## Scope and purpose of the ontology
1. Domain: computational pathology ontology for patch segmentation
2. Competency questions: Rich descriptions of individual H&E patches
3. Level of formality: light weight taxonomy based on SNOMED CT 

### Core ontology elements
#### Upper Ontology Classes
```
owl:Thing
├── DigitalImage
│   ├── WholeSlideImage
│   └── Patch
├── SpatialRegion
├── Annotation
├── FeatureVector
├── Tissue
├── HistopathologicalEntity
├── Stain
├── CoordinateSystem
└── ImageEncoding
```

#### WSI Ontology Classes

```
WholeSlideImage (subClassOf: DigitalImage)
  ├── Slide
  ├── StainingMethod
  ├── ScanResolution
  ├── SlideDirectory
  └── SlideLabel
```

#### Patch Ontology Classes

```
Patch (subClassOf: DigitalImage)
  ├── PatchCoordinates
  ├── PatchResolution
  ├── PatchSize
  ├── PatchLabel
  ├── Protocol (subClassOf: prov:Plan)
  └── ExtractionMethod (subClassOf: prov:Agent)
```

#### Feature Ontology Classes

```
FeatureVector (subClassOf: DigitalImage)
  ├── Encoder (subClassOf: prov:Agent)
  ├── EncoderType
  ├── FeatureStore
  ├── Protocol (subClassOf: prov:Plan)
  └── EmbeddingMetadata
```

#### Annotation Ontology Classes

```
Annotation (subClassOf: upper:Annotation)
  ├── SlideAnnotation
  ├── PatchAnnotation
  ├── PixelAnnotation
  ├── TissueRegion (instances: epidermis, dermis, ...)
  ├── AnnotationMask
  ├── AnnotationSoftware (subClassOf: prov:Agent)
  └── Protocol (subClassOf: prov:Plan)
```

#### Skin Morphology Classes (from SNOMED CT)

```
skin:* (all classes from snomed_ct_codes.csv)
  ├── Hierarchical relationships maintained
  └── Linked to SNOMED CT URIs (snomed:CODE)
```

### Visualization: WSI Ontology
![alt text](data/fig/graph_wsio.png)
### Visualization: Patch Ontology
![alt text](data/fig/graph_po.png)


### Dependencies
##### Ontology
* RDFlib

##### Knowledge graph


##### Computational pathology
* slide2vec - For tissue segmentation, patching and feature extraction (see Feature extractor)
* UNI - Feature extractor. Vector length 1024
* Virchow2 - Feature extractor. Vector length 1280 (CLS-only), 2560 (CLS + patch tokens)

##### Visualization
* https://github.com/RDFPlaygroundProject/RDFPlayground; https://rdfplayground.dcc.uchile.cl/

### Dependencies considered
* Owlready2 - https://owlready2.readthedocs.io/en/v0.49/

## License

This project is licensed under the [NAME HERE] License - see the LICENSE.md file for details

## Acknowledgments


## TODO 20260104:
* ~~Study design~~
* ~~Subset SNOMED CT concepts~~
* ~~Overhaul ontologies~~
* ~~Visualize ontologies~~
* SPARQL on Dummy data
* Extract WSI data --> data_wsi.ttl and config_directories.yaml
* Extract Patch data --> data_patch.ttl and config_directories.yaml
