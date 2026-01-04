# Histopathology Ontology Suite - Comprehensive Guide

## Overview

Six interconnected ontologies manage histology data for whole slide images (WSI), patches, annotations, and feature embeddings:

| Ontology | File | Purpose |
|----------|------|---------|
| **Shared Upper** | `uppero.ttl` | Core classes and relations across all ontologies |
| **Skin Morphology** | `smo.ttl` | SNOMED CT skin structures, abnormalities, H&E artifacts |
| **WSI** | `wsio.ttl` | Whole slide image metadata (stain, resolution, labels) |
| **Patch** | `po.ttl` | Image patches with coordinates, labels, embeddings |
| **Feature Store** | `fo.ttl` | Feature embeddings (encoder, resolution, overlap) |
| **Annotation** | `ao.ttl` | Slide/patch-level annotations linked to SNOMED CT |

---

## Architecture

### 0. Shared Upper Ontology (uppero.ttl)

**Core Classes:**
- `DigitalImage` - Base for WSI and patches
- `WholeSlideImage` - WSI instances
- `Patch` - Image patch instances
- `SpatialRegion` - Spatial regions in images. May consist of multiple patches or pixels
- `FeatureVector` - Computed embeddings
- `FeatureEncoder` - Feature extraction methods
- `Annotation` - Annotations on images/regions
- `Tissue` - Tissue types
- `Stain` - Staining methods
- `HistopathologicalEntity` - Domain or concept entities
- `CoordinateSystem` - Spatial references

**Class hierarchies:**
- WholeSlideImage subClassOf DigitalImage
- Patch subClassOf DigitalImage

**Core Object Properties:**
```
hasSpatialRegion     (DigitalImage → SpatialRegion)
hasImageAnnotation   (WholeSlideImage → Annotation)
extractedFrom        (Patch → WholeSlideImage)
hasFeature           (Patch → FeatureVector)
encodedWith          (FeatureVector → FeatureEncoder)
hasPatchAnnotation   (Patch → Annotation )
derivedFrom          (FeatureVector → Patch)
annotatedWith        (Annotation → HistopathologicalEntity)
usesStain            (WholeSlideImage → Stain)
hasCoordinateSystem  (DigitalImage → CoordinateSystem)
```

**Core Datatype Properties:**
```
hasIdentifier        (xsd:string)
hasResolution        (xsd:float)      # μm/pixel
hasCoordinate        (xsd:string)
hasTimestamp         (xsd:dateTime)
hasSize              (xsd:integer)
hasPath              (xsd:string)
hasFormat            (xsd:string)
```

---

### 1. Skin Morphology Ontology (smo.ttl)

**Purpose:** Classify tissue structures, abnormalities, and H&E artifacts using SNOMED CT.

**Structure:**
- All classes derived from SNOMED CT codes in `snomed_ct_codes.csv`
- Hierarchical organization maintained from SNOMED CT
- Links to SNOMED CT URIs: `http://snomed.info/id/{code}`

**Example Classes:**
```
skin:acanthosis
  - SNOMED Code: 23620008
  - Parent: skin:hyperplasia
  - Type: Morphologic abnormality

skin:epidermis
  - Type: Anatomical tissue
  - Parent: skin:anatomical_structure

skin:air_bubble
  - Type: H&E artifact
  - Parent: skin:air
```

**Key Properties:**
```
skin:hasSnomedCtCode  (xsd:string)
owl:equivalentClass   (linked to SNOMED URI)
rdfs:subClassOf       (hierarchical relations)
```

---

### 2. Whole Slide Image Ontology (wsio.ttl)

**Purpose:** Define WSI metadata and link to tissue labels.

**Key Classes:**
- `wsi:WholeSlideImage` - WSI instance
- `wsi:Slide` - Physical slide
- `wsi:SlideLabel` - Label/identifier
- `wsi:StainingMethod` - Stain type (H&E, etc.)
- `wsi:ScanResolution` - Resolution metadata
- `wsi:SlideDirectory` - Directory path
- `wsi:PatchCoordinates` - Patch locations

**Key Properties:**
```
Object Properties:
  wsi:hasSlide            (WSI → Slide)
  wsi:hasStain            (WSI → StainingMethod)
  wsi:hasResolution       (WSI → ScanResolution)
  wsi:hasSlideLabel       (WSI → SlideLabel)
  wsi:hasSlideDirectory   (WSI → SlideDirectory)
  wsi:hasPatch            (WSI → Patch)
  wsi:hasLabel            (WSI → skin:* [SNOMED CT class in smo.ttl])

Datatype Properties:
  wsi:slideId             (xsd:string)         # Unique slide ID
  wsi:filePath            (xsd:string)         # Path to .tif
  wsi:fileFormat          (xsd:string)         # "tif"
  wsi:pixelWidth          (xsd:float)          # μm per pixel
  wsi:pixelHeight         (xsd:float)          # μm per pixel
  wsi:imageWidth          (xsd:integer)        # pixels
  wsi:imageHeight         (xsd:integer)        # pixels
  wsi:createdDate         (xsd:dateTime)
  wsi:source              (xsd:string)
```

**Example Instance:**
```turtle
wsi:slide_001 a wsi:WholeSlideImage ;
  wsi:slideId "SLIDE_001" ;
  wsi:filePath "/data/slides/SLIDE_001.tif" ;
  wsi:hasStain "H&E" ;
  wsi:pixelWidth 0.25 ;
  wsi:hasLabel skin:acanthosis ;  # SNOMED CT link
  wsi:numberOfPatches 1256 .
```

---

### 3. Patch Ontology (po.ttl)

**Purpose:** Define image patches with location, labels, and embedding references.

**Key Classes:**
- `patch:Patch` - Image patch instance
- `patch:PatchID` - Unique patch identifier
- `patch:PatchCoordinates` - X, Y location
- `patch:PatchResolution` - Resolution
- `patch:PatchSize` - Size in pixels
- `patch:PatchLabel` - Tissue label
- `patch:Protocol` (prov:Plan) - Patch extraction protocol
- `patch:ExtractionMethod` (prov:Agent) - Method/tool used to extract patches

**Key Properties:**
```
Object Properties:
  patch:extractedFromSlide    (Patch → wsi:WholeSlideImage)
  patch:hasLabel              (Patch → skin:* [SNOMED CT])
  patch:hasCoordinates        (Patch → PatchCoordinates)
  patch:hasFeature            (Patch → feat:FeatureVector)
  prov:wasGeneratedBy         (Patch → ExtractionMethod)
  patch:followedProtocol      (Patch → Protocol)

Datatype Properties:
  patch:patchId              (xsd:string)    # Unique patch ID
  patch:imageId              (xsd:string)    # Parent slide ID
  patch:pixelWidth           (xsd:float)     # μm per pixel
  patch:patchWidth           (xsd:integer)   # pixels
  patch:patchHeight          (xsd:integer)   # pixels
  patch:coordinateX          (xsd:integer)
  patch:coordinateY          (xsd:integer)
  patch:patchOverlap         (xsd:integer)   # overlap in pixels
  patch:numberOfPatches      (xsd:integer)   # count with this config
  patch:createdDate          (xsd:dateTime)
  patch:extractionMethodName (xsd:string)
  patch:protocolName         (xsd:string)
  patch:protocolVersion      (xsd:string)
  patch:extractionSoftware   (xsd:string)
  patch:extractionParameters (xsd:string)
```

**Example Instance:**
```turtle
patch:slide_001_patch_0123 a patch:Patch ;
  patch:patchId "P_001_0123" ;
  patch:imageId "SLIDE_001" ;
  patch:coordinateX 512 ;
  patch:coordinateY 1024 ;
  patch:patchWidth 256 ;
  patch:patchHeight 256 ;
  patch:pixelWidth 0.25 ;
  patch:hasLabel skin:actinic_keratosis ;  # SNOMED CT link
  patch:extractedFromSlide wsi:slide_001 ;
  prov:wasGeneratedBy patch:extraction_method_01 ;
  patch:followedProtocol patch:protocol_01 .
```

---

### 4. Feature Store Ontology (fo.ttl)

**Purpose:** Track feature embeddings with encoder, parameters, and storage metadata.

**Key Classes:**
- `feat:FeatureVector` - Embedding instance
- `feat:Encoder` (prov:Agent) - Encoder model/extraction tool
- `feat:FeatureStore` - Container for embeddings
- `feat:EncoderType` - Model type/encoder instance
- `feat:EmbeddingMetadata` - Storage metadata
- `feat:Protocol` (prov:Plan) - Feature extraction protocol

**Supported Encoders:**
Encoder instances (UNI, Virchow2, Custom, etc.) are created dynamically during the data integration step when feature metadata is extracted. This allows flexibility without requiring schema modifications.

**Key Properties:**
```
Object Properties:
  feat:encodedWithModel      (FeatureVector → EncoderType)
  feat:extractedFromPatch    (FeatureVector → patch:Patch)
  feat:storedInStore         (FeatureVector → FeatureStore)
  prov:wasGeneratedBy        (FeatureVector → Encoder)
  feat:followedProtocol      (FeatureVector → Protocol)

Datatype Properties:
  feat:featureId              (xsd:string)    # Unique feature ID
  feat:patchId                (xsd:string)    # Parent patch ID
  feat:encoder                (xsd:string)    # Model name (e.g., "UNI")
  feat:dimension              (xsd:integer)   # Vector dimensionality
  feat:embeddingPath          (xsd:string)    # Path to .npy/.pt
  feat:embeddingFormat        (xsd:string)    # "npy" or "pt"
  feat:generatedDate          (xsd:dateTime)
  feat:encoderVersion         (xsd:string)
  feat:protocolName           (xsd:string)
  feat:protocolVersion        (xsd:string)
  feat:extractionSoftware     (xsd:string)
  feat:extractionParameters   (xsd:string)
```

**Example Instance:**
```turtle
feat:feature_001_uni a feat:FeatureVector ;
  feat:featureId "FV_001_UNI" ;
  feat:patchId "P_001_0123" ;
  feat:encodedWithModel feat:UNI ;
  feat:dimension 1024 ;
  feat:embeddingPath "/embeddings/UNI/uni_embeddings_001.npy" ;
  feat:embeddingFormat "npy" ;
  feat:extractedFromPatch patch:slide_001_patch_0123 ;
  prov:wasGeneratedBy feat:encoder_uni_v1 ;
  feat:followedProtocol feat:protocol_uni_extraction .
```

---

### 5. Annotation Store Ontology (ao.ttl)

**Purpose:** Store slide-level and patch-level tissue annotations linked to SNOMED CT.

**Key Classes:**
- `anno:Annotation` - Base annotation
- `anno:SlideAnnotation` - Slide-level annotation
- `anno:PatchAnnotation` - Patch-level annotation
- `anno:PixelAnnotation` - Pixel-level mask
- `anno:TissueRegion` - Tissue type
- `anno:AnnotationMask` - Binary/multi-class mask
- `anno:AnnotationSoftware` (prov:Agent) - Software/tool that creates annotations
- `anno:Protocol` (prov:Plan) - Annotation workflow

**Tissue Types:**
- `anno:epidermis`
- `anno:dermis`
- `anno:subcutaneous_tissue`
- `anno:tumor`
- `anno:scar`
- `anno:background`
- `anno:artifact`

**Key Properties:**
```
Object Properties:
  anno:annotatesSlide         (SlideAnnotation → wsi:WholeSlideImage)
  anno:annotatesPatch         (PatchAnnotation → patch:Patch)
  anno:refersToTissue         (Annotation → TissueRegion)
  anno:linkedToSnomed         (Annotation → skin:*)
  anno:hasMask                (Annotation → AnnotationMask)
  prov:wasGeneratedBy         (Annotation → AnnotationSoftware)
  anno:followedProtocol       (Annotation → Protocol)

Datatype Properties:
  anno:annotationId           (xsd:string)    # Unique annotation ID
  anno:slideId                (xsd:string)    # Parent slide ID
  anno:patchId                (xsd:string)    # Parent patch ID
  anno:snomedCode             (xsd:string)    # SNOMED CT code
  anno:annotationType         (xsd:string)    # "whole" / "pixel" / "patch"
  anno:maskPath               (xsd:string)    # Path to mask file
  anno:maskFormat             (xsd:string)    # "tif" / "npy" / "nii"
  anno:maskValue              (xsd:integer)
  anno:confidenceScore        (xsd:float)     # 0.0-1.0
  anno:annotatedDate          (xsd:dateTime)
  anno:annotatedBy            (xsd:string)    # Person/model name
  anno:annotationSoftware     (xsd:string)    # Software/tool name
  anno:softwareVersion        (xsd:string)
  anno:protocolName           (xsd:string)
  anno:protocolVersion        (xsd:string)
  anno:annotationParameters   (xsd:string)
```

**Example Instance:**
```turtle
anno:annotation_001 a anno:SlideAnnotation ;
  anno:annotationId "ANN_001" ;
  anno:slideId "SLIDE_001" ;
  anno:snomedCode "23620008" ;
  anno:linkedToSnomed skin:acanthosis ;
  anno:refersToTissue anno:epidermis ;
  anno:annotationType "pixel" ;
  anno:maskPath "/annotations/SLIDE_001_acanthosis_mask.tif" ;
  anno:maskFormat "tif" ;
  anno:annotatesSlide wsi:slide_001 ;
  anno:annotatedBy "pathologist_01" ;
  anno:annotatedDate "2025-01-04T10:30:00" ;
  prov:wasGeneratedBy anno:software_qupath_v1 ;
  anno:followedProtocol anno:protocol_standard_annotation .
```

---

## SPARQL Query Examples

### Use Case 1: Retrieve WSIs/Patches with Specific Labels

**Query 1.1: Get all slides with acanthosis annotation**
```sparql
PREFIX wsi: <http://example.org/ontology/wsi#>
PREFIX skin: <http://example.org/ontology/skin#>

SELECT ?slide ?slideId ?filePath
WHERE {
  ?slide wsi:hasLabel skin:acanthosis ;
         wsi:slideId ?slideId ;
         wsi:filePath ?filePath .
}
```

**Query 1.2: Get all patches extracted with a specific protocol**
```sparql
PREFIX patch: <http://example.org/ontology/patch#>

SELECT ?patch ?patchId ?coordinateX ?coordinateY ?imageId
WHERE {
  ?patch patch:followedProtocol patch:protocol_sliding_window ;
         patch:patchId ?patchId ;
         patch:coordinateX ?coordinateX ;
         patch:coordinateY ?coordinateY ;
         patch:imageId ?imageId .
}
ORDER BY ?imageId ?patchId
```

**Query 1.3: Get patches from specific slide with epidermis label**
```sparql
PREFIX patch: <http://example.org/ontology/patch#>
PREFIX skin: <http://example.org/ontology/skin#>
PREFIX wsi: <http://example.org/ontology/wsi#>

SELECT ?patchId ?coordinateX ?coordinateY
WHERE {
  ?patch patch:extractedFromSlide wsi:slide_001 ;
         patch:hasLabel skin:epidermis ;
         patch:patchId ?patchId ;
         patch:coordinateX ?coordinateX ;
         patch:coordinateY ?coordinateY .
}
```

---

### Use Case 2: Identify SNOMED CT Codes with Slide-Level Annotations

**Query 2.1: Get all SNOMED CT codes that have annotations**
```sparql
PREFIX anno: <http://example.org/ontology/annotation#>

SELECT DISTINCT ?snomedCode
WHERE {
  ?annotation anno:annotationType "whole" ;
              anno:snomedCode ?snomedCode .
}
ORDER BY ?snomedCode
```

**Query 2.2: Count annotations per SNOMED CT code**
```sparql
PREFIX anno: <http://example.org/ontology/annotation#>

SELECT ?snomedCode (COUNT(?annotation) as ?count)
WHERE {
  ?annotation anno:snomedCode ?snomedCode .
}
GROUP BY ?snomedCode
ORDER BY DESC(?count)
```

**Query 2.3: Get slide-level annotations with tissue regions**
```sparql
PREFIX anno: <http://example.org/ontology/annotation#>

SELECT ?annotationId ?slideId ?snomedCode ?tissue
WHERE {
  ?annotation a anno:SlideAnnotation ;
              anno:annotationId ?annotationId ;
              anno:slideId ?slideId ;
              anno:snomedCode ?snomedCode ;
              anno:refersToTissue ?tissue .
}
ORDER BY ?slideId ?snomedCode
```

---

### Use Case 3: Identify SNOMED CT Codes with Patch Features

**Query 3.1: Get all SNOMED CT codes with patch embeddings**
```sparql
PREFIX feat: <http://example.org/ontology/feature#>
PREFIX patch: <http://example.org/ontology/patch#>

SELECT DISTINCT ?snomedCode (COUNT(DISTINCT ?feature) as ?featureCount)
WHERE {
  ?feature feat:extractedFromPatch ?p .
  ?p patch:hasLabel ?label .
  ?label rdfs:label ?snomedLabel .
}
GROUP BY ?snomedCode
ORDER BY DESC(?featureCount)
```

**Query 3.2: Get patches with UNI embeddings for specific tissue type**
```sparql
PREFIX feat: <http://example.org/ontology/feature#>
PREFIX patch: <http://example.org/ontology/patch#>
PREFIX skin: <http://example.org/ontology/skin#>

SELECT ?patchId ?featureId ?dimension
WHERE {
  ?feature feat:encodedWithModel feat:UNI ;
           feat:featureId ?featureId ;
           feat:dimension ?dimension ;
           feat:extractedFromPatch ?p .
  ?p patch:hasLabel skin:actinic_keratosis ;
     patch:patchId ?patchId .
}
```

**Query 3.3: Count features by encoder and get SNOMED labels**
```sparql
PREFIX feat: <http://example.org/ontology/feature#>
PREFIX patch: <http://example.org/ontology/patch#>

SELECT ?encoder (COUNT(DISTINCT ?feature) as ?count)
WHERE {
  ?feature prov:wasGeneratedBy ?encoderAgent ;
           feat:extractedFromPatch ?p .
  ?encoderAgent rdfs:label ?encoder .
}
GROUP BY ?encoder
ORDER BY DESC(?count)
```

**Query 3.4: Get all features with encoder protocol information**
```sparql
PREFIX feat: <http://example.org/ontology/feature#>
PREFIX patch: <http://example.org/ontology/patch#>
PREFIX prov: <http://www.w3.org/ns/prov#>

SELECT ?patchId ?featureId ?encoder ?protocolName
WHERE {
  ?feature feat:featureId ?featureId ;
           feat:extractedFromPatch ?p ;
           feat:followedProtocol ?proto ;
           prov:wasGeneratedBy ?enc .
  ?p patch:patchId ?patchId .
  ?enc rdfs:label ?encoder .
  ?proto rdfs:label ?protocolName .
}
```

---

## PROV-O Compliance Overview

All domain ontologies now use the W3C PROV-O standard for provenance tracking:

| Ontology | PROV:Agent | PROV:Plan | Generated Artifact |
|----------|-----------|-----------|-------------------|
| **WSI** | Institution, Scanner | ScanProtocol | WholeSlideImage |
| **Patch** | ExtractionMethod | ExtractionProtocol | Patch |
| **Feature** | Encoder | ExtractionProtocol | FeatureVector |
| **Annotation** | AnnotationSoftware | AnnotationProtocol | Annotation |

**Key PROV Properties Used:**
- `prov:wasGeneratedBy` - Links artifact to the agent that created it
- `prov:wasAttributedTo` - Links artifact to responsible organization
- Domain-specific `followedProtocol` property - Links artifact to the protocol/plan that was followed

This enables complete traceability through the entire pipeline:
```
Institution → Scanner → WholeSlideImage 
    ↓
ExtractionMethod → Patch 
    ↓
Encoder → FeatureVector 
    ↓
AnnotationSoftware → Annotation
```

---

## Integration Workflow

### Step 1: Populate Data Instances

Create RDF instances for your actual data:

```python
# Example: Create slide instance
wsi_instance = URIRef(f"http://example.org/instance/slide_{slide_id}")
g.add((wsi_instance, RDF.type, wsi.WholeSlideImage))
g.add((wsi_instance, wsi.slideId, Literal(slide_id)))
g.add((wsi_instance, wsi.filePath, Literal(tif_path)))
g.add((wsi_instance, wsi.hasLabel, skin[snomed_class]))
```

### Step 2: Query with SPARQL

```python
from rdflib import Graph

# Load ontologies
g = Graph()
g.parse("data/uppero.ttl", format="turtle")
g.parse("data/wsio.ttl", format="turtle")
g.parse("data/patch.ttl", format="turtle")
g.parse("data/fo.ttl", format="turtle")
g.parse("data/ao.ttl", format="turtle")

# Execute query
results = g.query("""
    PREFIX patch: <http://example.org/ontology/patch#>
    SELECT ?patchId WHERE {
        ?patch patch:hasLabel skin:acanthosis ;
               patch:patchId ?patchId .
    }
""")
```

### Step 3: Link to Your Data

Use the properties to create references to your actual data files:

```turtle
patch:slide_001_patch_0123 a patch:Patch ;
  patch:embeddingPath "/path/to/embeddings/uni_embeddings_001.npy" ;
  patch:extractedFromSlide wsi:slide_001 .

anno:annotation_001 a anno:SlideAnnotation ;
  anno:maskPath "/path/to/masks/SLIDE_001_mask.tif" ;
  anno:annotatesSlide wsi:slide_001 .
```

---

## File Locations and Access

```
Ontologies:
  data/uppero.ttl  - Shared upper ontology
  data/smo.ttl     - Skin morphology (SNOMED CT)
  data/wsio.ttl    - Whole slide image
  data/po.ttl      - Patches
  data/fo.ttl      - Features
  data/ao.ttl      - Annotations

Data Files (to be linked):
  slides/              - .tif whole slide images
  masks/               - .tif tissue masks
  annotations/         - .tif subtissue annotations
  patches/             - extracted patches
  embeddings/
    UNI/              - UNI encoder embeddings (.npy)
    Virchow2/         - Virchow2 encoder embeddings (.npy)
  coordinates/         - patch coordinates (.npy)
```

---

## Benefits of This Ontology Design

✅ **Semantic Interoperability** - SNOMED CT links for standardization  
✅ **Hierarchical Organization** - Tissue structures inherit from parent classes  
✅ **Feature Tracking** - Full provenance from patch → encoder → embedding  
✅ **Queryability** - SPARQL enables complex multi-ontology queries  
✅ **Extensibility** - Easy to add new encoders, tissue types, stains  
✅ **Reproducibility** - Metadata captures all extraction/annotation details  

---

## References

- Lindman et al. (2019) - Ontology-driven WSI libraries
- SNOMED CT Browser: https://browser.ihtsdotools.org/
- RDF/OWL Specification: https://www.w3.org/TR/owl2-overview/
- SPARQL Query Language: https://www.w3.org/TR/sparql11-query/
