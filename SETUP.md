# Histopathology Knowledge Graph - Ontology Suite

## Quick Start

### 1. Generate Ontologies

```bash
cd 20251001_KG
python src/create_ontologies.py
```

This generates 6 complementary RDF/OWL ontologies in Turtle format:

```
data/
├── uppero.ttl      # Shared upper ontology (core classes & properties)
├── smo.ttl         # Skin morphology ontology (SNOMED CT)
├── wsio.ttl        # Whole slide image ontology
├── po.ttl          # Patch ontology
├── fo.ttl          # Feature store ontology
└── ao.ttl          # Annotation store ontology
```

### 2. Use the Ontologies

#### Option A: Load and Query with Python

```python
from rdflib import Graph
from src.ontology_utils import load_ontologies, query_slides_by_label

# Load all ontologies
g = load_ontologies("data")

# Query slides with specific tissue label
df = query_slides_by_label(g, "acanthosis")
print(df)
```

#### Option B: Execute SPARQL Queries

```python
from rdflib import Graph

g = Graph()
for file in ["uppero.ttl", "smo.ttl", "wsio.ttl", "po.ttl", "fo.ttl", "ao.ttl"]:
    g.parse(f"data/{file}", format="turtle")

# Query: Get all slides with tumor annotations
results = g.query("""
    PREFIX wsi: <http://example.org/ontology/wsi#>
    PREFIX skin: <http://example.org/ontology/skin#>
    
    SELECT ?slideId ?filePath
    WHERE {
        ?slide wsi:hasLabel skin:squamous_cell_carcinoma ;
               wsi:slideId ?slideId ;
               wsi:filePath ?filePath .
    }
""")

for row in results:
    print(row)
```

---

## Ontology Structure

### Architecture Diagram

```
uppero (Shared Upper Ontology)
├── DigitalImage
│   ├── WholeSlideImage ──┬──→ wsio (WSI Ontology)
│   └── Patch ────────────┬──→ po (Patch Ontology)
│                         └──→ po/wsi linked
├── Annotation ──────────────→ ao (Annotation Ontology)
├── FeatureVector ──────────→ fo (Feature Ontology)
├── HistopathologicalEntity ─→ skin (Skin Morphology)
└── Tissue ──────────────────→ smo (from SNOMED CT)
```

### 0. Shared Upper Ontology (`uppero.ttl`)

**Purpose:** Define core concepts shared across all ontologies

**Core Classes:**
- `DigitalImage` - Base for all images
- `WholeSlideImage` - WSI instances
- `Patch` - Image patches
- `SpatialRegion` - Spatial regions
- `Annotation` - Generic annotations
- `FeatureVector` - Computed embeddings
- `Tissue` - Tissue types
- `HistopathologicalEntity` - Domain concepts
- `Stain` - Staining methods
- `CoordinateSystem` - Coordinate systems
- `ImageEncoding` - Feature extraction methods

**Core Properties:**
```
ObjectProperties:
  hasAnnotation, hasSpatialRegion, derivedFrom, extractedFrom,
  hasFeature, annotatedWith, usesStain, hasCoordinateSystem, encodedWith

DatatypeProperties:
  hasIdentifier, hasResolution, hasCoordinate, hasTimestamp,
  hasSize, hasPath, hasFormat
```

---

### 1. Skin Morphology Ontology (`smo.ttl`)

**Purpose:** Model skin structures, abnormalities, and H&E artifacts from SNOMED CT

**Data Source:** `snomed_ct_codes.csv`

**Structure:**
- Classes for each SNOMED CT concept
- Hierarchical relationships maintained
- Links to SNOMED CT URIs (http://snomed.info/id/{code})

**Example:**
```turtle
skin:acanthosis a owl:Class ;
  rdfs:label "Acanthosis" ;
  skin:hasSnomidCtCode "23620008" ;
  owl:equivalentClass snomed:23620008 ;
  rdfs:subClassOf skin:hyperplasia .
```

**Common Classes:**
- Tissue structures: `epidermis`, `dermis`, `subcutaneous_tissue`
- Neoplasms: `squamous_cell_carcinoma`, `carcinoma`
- Abnormalities: `hyperkeratosis`, `acanthosis`, `scar`
- Artifacts: `air_bubble`, `fold`, `stain_precipitate`

---

### 2. Whole Slide Image Ontology (`wsio.ttl`)

**Purpose:** Define metadata for whole slide images

**Key Classes:**
- `WholeSlideImage` - WSI instance
- `Slide` - Physical slide
- `StainingMethod` - Staining method
- `ScanResolution` - Resolution metadata
- `SlideDirectory` - Directory path
- `SlideLabel` - Slide identifier

**Key Properties:**
```
Object Properties:
  hasSlide, hasStain, hasResolution, hasSlideLabel,
  hasSlideDirectory, hasPatchCoordinates, hasLabel (→ skin:*)

Datatype Properties:
  slideId, filePath, fileFormat, pixelWidth, pixelHeight,
  imageWidth, imageHeight, scanDate, numberOfPatches
```

**Example Instance:**
```turtle
wsi:slide_001 a wsi:WholeSlideImage ;
  wsi:slideId "SLIDE_001" ;
  wsi:filePath "/data/slides/SLIDE_001.tif" ;
  wsi:pixelWidth 0.25 ;
  wsi:pixelHeight 0.25 ;
  wsi:imageWidth 10000 ;
  wsi:imageHeight 10000 ;
  wsi:hasStain "H&E" ;
  wsi:numberOfPatches 1256 ;
  wsi:hasLabel skin:acanthosis .
```

---

### 3. Patch Ontology (`po.ttl`)

**Purpose:** Define image patch metadata with links to tissue labels

**Key Classes:**
- `Patch` - Patch instance
- `PatchCoordinates` - X, Y location
- `EmbeddingDirectory` - Feature storage path

**Key Properties:**
```
Object Properties:
  extractedFromSlide (→ wsi:WholeSlideImage),
  hasLabel (→ skin:*),
  hasEmbeddingDirectory,
  hasCoordinates

Datatype Properties:
  patchId, imageId, pixelWidth, pixelHeight,
  patchWidth, patchHeight, coordinateX, coordinateY,
  embeddingPath, createdDate
```

**Example Instance:**
```turtle
patch:p_001_0123 a patch:Patch ;
  patch:patchId "P_001_0123" ;
  patch:imageId "SLIDE_001" ;
  patch:coordinateX 512 ;
  patch:coordinateY 1024 ;
  patch:patchWidth 256 ;
  patch:patchHeight 256 ;
  patch:pixelWidth 0.25 ;
  patch:hasLabel skin:actinic_keratosis ;
  patch:extractedFromSlide wsi:slide_001 .
```

---

### 4. Feature Store Ontology (`fo.ttl`)

**Purpose:** Track feature embeddings with encoder and parameters

**Key Classes:**
- `FeatureVector` - Embedding instance
- `EncoderType` - Model type (UNI, Virchow2, Custom)
- `FeatureStore` - Storage container

**Supported Encoders:**
```
feat:UNI
feat:Virchow2
feat:Custom
```

**Key Properties:**
```
Object Properties:
  encodedWithModel (→ EncoderType),
  extractedFromPatch (→ patch:Patch),
  storedInStore (→ FeatureStore)

Datatype Properties:
  featureId, patchId, encoder, dimension, resolution,
  patchSize, patchOverlap, embeddingPath, embeddingFormat,
  generatedDate
```

**Example Instance:**
```turtle
feat:f_001_uni a feat:FeatureVector ;
  feat:featureId "FV_001_UNI" ;
  feat:patchId "P_001_0123" ;
  feat:encodedWithModel feat:UNI ;
  feat:dimension 1024 ;
  feat:resolution 0.25 ;
  feat:patchSize 256 ;
  feat:patchOverlap 0 ;
  feat:embeddingPath "/embeddings/UNI/uni_001.npy" ;
  feat:embeddingFormat "npy" ;
  feat:extractedFromPatch patch:p_001_0123 .
```

---

### 5. Annotation Store Ontology (`ao.ttl`)

**Purpose:** Store slide/patch-level annotations linked to SNOMED CT

**Key Classes:**
- `Annotation` - Base annotation
- `SlideAnnotation` - Slide-level
- `PatchAnnotation` - Patch-level
- `TissueRegion` - Tissue type
- `AnnotationMask` - Mask file

**Tissue Types:**
```
anno:epidermis
anno:dermis
anno:subcutaneous_tissue
anno:tumor
anno:scar
anno:background
anno:artifact
```

**Key Properties:**
```
Object Properties:
  annotatesSlide (→ wsi:WholeSlideImage),
  annotatesPatch (→ patch:Patch),
  refersToTissue (→ TissueRegion),
  linkedToSnomed (→ skin:*),
  hasMask (→ AnnotationMask)

Datatype Properties:
  annotationId, slideId, patchId, snomedCode, annotationType,
  maskPath, maskFormat, confidenceScore, annotatedDate, annotatedBy
```

**Example Instance:**
```turtle
anno:ann_001 a anno:SlideAnnotation ;
  anno:annotationId "ANN_001" ;
  anno:slideId "SLIDE_001" ;
  anno:snomedCode "23620008" ;
  anno:linkedToSnomed skin:acanthosis ;
  anno:refersToTissue anno:epidermis ;
  anno:annotationType "pixel" ;
  anno:maskPath "/annotations/SLIDE_001_acanthosis.tif" ;
  anno:maskFormat "tif" ;
  anno:annotatesSlide wsi:slide_001 ;
  anno:annotatedBy "pathologist_01" .
```

---

## Use Cases & SPARQL Queries

### Use Case 1: Retrieve Slides/Patches with Specific Labels

**Query 1.1: Get all slides with acanthosis**
```sparql
PREFIX wsi: <http://example.org/ontology/wsi#>
PREFIX skin: <http://example.org/ontology/skin#>

SELECT ?slideId ?filePath
WHERE {
  ?slide wsi:hasLabel skin:acanthosis ;
         wsi:slideId ?slideId ;
         wsi:filePath ?filePath .
}
```

**Query 1.2: Get patches with tumor labels**
```sparql
PREFIX patch: <http://example.org/ontology/patch#>
PREFIX skin: <http://example.org/ontology/skin#>

SELECT ?patchId ?coordinateX ?coordinateY ?imageId
WHERE {
  ?patch patch:hasLabel skin:squamous_cell_carcinoma ;
         patch:patchId ?patchId ;
         patch:coordinateX ?coordinateX ;
         patch:coordinateY ?coordinateY ;
         patch:imageId ?imageId .
}
ORDER BY ?imageId
```

---

### Use Case 2: Identify SNOMED CT Codes with Annotations

**Query 2.1: SNOMED codes with annotations (ranked by count)**
```sparql
PREFIX anno: <http://example.org/ontology/annotation#>

SELECT ?snomedCode (COUNT(?annotation) as ?count)
WHERE {
  ?annotation anno:snomedCode ?snomedCode .
}
GROUP BY ?snomedCode
ORDER BY DESC(?count)
```

**Query 2.2: Slide-level annotations by tissue region**
```sparql
PREFIX anno: <http://example.org/ontology/annotation#>

SELECT ?snomedCode ?tissue (COUNT(?annotation) as ?count)
WHERE {
  ?annotation a anno:SlideAnnotation ;
              anno:snomedCode ?snomedCode ;
              anno:refersToTissue ?tissue .
}
GROUP BY ?snomedCode ?tissue
ORDER BY ?snomedCode
```

---

### Use Case 3: Identify SNOMED CT Codes with Patch Features

**Query 3.1: All SNOMED codes with features**
```sparql
PREFIX feat: <http://example.org/ontology/feature#>
PREFIX patch: <http://example.org/ontology/patch#>

SELECT DISTINCT ?tissue (COUNT(DISTINCT ?feature) as ?count)
WHERE {
  ?feature feat:extractedFromPatch ?p .
  ?p patch:hasLabel ?tissue .
}
GROUP BY ?tissue
ORDER BY DESC(?count)
```

**Query 3.2: SNOMED codes with features per encoder**
```sparql
PREFIX feat: <http://example.org/ontology/feature#>
PREFIX patch: <http://example.org/ontology/patch#>

SELECT ?encoder ?tissue (COUNT(DISTINCT ?feature) as ?count)
WHERE {
  ?feature feat:encodedWithModel ?encoderType ;
           feat:extractedFromPatch ?p .
  ?p patch:hasLabel ?tissue .
  ?encoderType rdfs:label ?encoder .
}
GROUP BY ?encoder ?tissue
ORDER BY ?encoder DESC(?count)
```

**Query 3.3: Get all features for tumor patches**
```sparql
PREFIX feat: <http://example.org/ontology/feature#>
PREFIX patch: <http://example.org/ontology/patch#>
PREFIX skin: <http://example.org/ontology/skin#>

SELECT ?patchId ?imageId ?coordinateX ?coordinateY ?featureId ?encoder
WHERE {
  ?feature feat:featureId ?featureId ;
           feat:encoder ?encoder ;
           feat:extractedFromPatch ?p .
  ?p patch:hasLabel skin:squamous_cell_carcinoma ;
     patch:patchId ?patchId ;
     patch:imageId ?imageId ;
     patch:coordinateX ?coordinateX ;
     patch:coordinateY ?coordinateY .
}
ORDER BY ?imageId ?coordinateX ?coordinateY
```

---

## Integration with Your Data

### Step 1: Create Instances from Your Data Files

```python
from src.ontology_utils import load_ontologies, HistologyDataPopulator
import numpy as np
from pathlib import Path

# Load ontologies
g = load_ontologies("data")
populator = HistologyDataPopulator(g)

# Example: Add slide
slide_uri = populator.add_wsi_instance(
    slide_id="SLIDE_001",
    file_path="/data/H&E_images/SLIDE_001.tif",
    pixel_width=0.25,
    pixel_height=0.25,
    img_width=20000,
    img_height=20000,
    snomed_class="actinic_keratosis"
)

# Example: Add patches from coordinates
patch_coords = np.load("/data/patch_coordinates/SLIDE_001.npy")  # Shape: (n_patches, 2)

for idx, (x, y) in enumerate(patch_coords):
    patch_uri = populator.add_patch_instance(
        patch_id=f"SLIDE_001_P{idx:05d}",
        image_id="SLIDE_001",
        coord_x=int(x),
        coord_y=int(y),
        patch_width=256,
        patch_height=256,
        pixel_width=0.25,
        slide_uri=slide_uri,
        snomed_class="actinic_keratosis"
    )
    
    # Add features for this patch
    uni_features = np.load(f"/embeddings/UNI/SLIDE_001_UNI.npy")
    
    populator.add_feature_instance(
        feature_id=f"SLIDE_001_P{idx:05d}_UNI",
        patch_id=f"SLIDE_001_P{idx:05d}",
        encoder="UNI",
        dimension=uni_features.shape[1],
        resolution=0.25,
        patch_size=256,
        overlap=0,
        embedding_path=f"/embeddings/UNI/SLIDE_001_UNI.npy",
        patch_uri=patch_uri
    )

# Save populated ontology
g.serialize(destination="data/populated.ttl", format="turtle")
```

### Step 2: Query Your Data

```python
from src.ontology_utils import query_slides_by_label, query_patches_by_label

# Get all slides with specific diagnosis
df_slides = query_slides_by_label(g, "squamous_cell_carcinoma")

# Get all patches from those slides
df_patches = query_patches_by_label(g, "squamous_cell_carcinoma")

# Retrieve actual image files
for _, row in df_slides.iterrows():
    slide_path = row['filePath']
    print(f"Loading {slide_path}")
    # Load and process
```

---

## File Format: Turtle (TTL)

All ontologies are in W3C Turtle RDF format:

```turtle
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

# Example: Class definition with properties
skin:acanthosis a owl:Class ;
  rdfs:label "Acanthosis" ;
  skin:hasSnomidCtCode "23620008" ;
  rdfs:subClassOf skin:hyperplasia .

# Example: Instance (data)
wsi:slide_001 a wsi:WholeSlideImage ;
  wsi:slideId "SLIDE_001" ;
  wsi:pixelWidth 0.25 .
```

---

## Tools & Libraries

### Python
```bash
pip install rdflib pandas
```

### Query Tools
- **SPARQL GUI:** Protégé (https://protege.stanford.edu/)
- **Command-line:** `sparql` or `rdflib` CLI
- **Python:** `rdflib.Graph.query(sparql_string)`

### Visualization
- **Protégé** - Built-in ontology editor and visualizer
- **Cytoscape** - Network visualization
- **GraphDB** - Full-featured RDF triple store

---

## File Organization

```
20251001_KG/
├── data/
│   ├── uppero.ttl          # Shared upper ontology
│   ├── smo.ttl             # Skin morphology (SNOMED CT)
│   ├── wsio.ttl            # WSI ontology
│   ├── po.ttl              # Patch ontology
│   ├── fo.ttl              # Feature store ontology
│   ├── ao.ttl              # Annotation ontology
│   ├── snomed_ct_codes.csv # Source data for smo.ttl
│   └── populated.ttl       # Your instances (after populating)
│
├── src/
│   ├── create_ontologies.py  # Generate all 6 ontologies
│   └── ontology_utils.py     # Population & query helpers
│
├── ONTOLOGY_GUIDE.md       # Detailed documentation
└── README.md               # This file
```

---

## Benefits

✅ **Semantic Integration** - SNOMED CT links for standardization  
✅ **Queryability** - SPARQL enables complex multi-ontology searches  
✅ **Traceability** - Full provenance from patch → encoder → feature  
✅ **Interoperability** - Standard RDF/OWL formats  
✅ **Extensibility** - Easy to add new encoders, encodings, tissue types  
✅ **Standards-Based** - Follows W3C RDF/OWL specifications  

---

## References

- **Lindman et al. (2019)** - Ontology-driven WSI libraries  
  https://doi.org/10.4103/jpi.jpi_81_18
- **SNOMED CT** - Clinical terminology  
  https://www.snomed.org/
- **RDF/OWL** - W3C semantic web standards  
  https://www.w3.org/TR/owl2-overview/
- **SPARQL** - RDF query language  
  https://www.w3.org/TR/sparql11-query/

---

## Next Steps

1. **Generate ontologies:** `python src/create_ontologies.py`
2. **Review structure:** Open `ONTOLOGY_GUIDE.md` for detailed schema
3. **Populate data:** Use `ontology_utils.py` to add your slide/patch/feature data
4. **Query:** Use SPARQL to retrieve data for analysis
5. **Visualize:** Open TTL files in Protégé for visualization

