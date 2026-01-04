# Quick Reference: Ontology Schema

## Namespaces

```
@prefix uppero: <http://example.org/ontology/upper#>
@prefix smo:    <http://example.org/ontology/skin#>
@prefix wsio:   <http://example.org/ontology/wsi#>
@prefix po:     <http://example.org/ontology/patch#>
@prefix fo:     <http://example.org/ontology/feature#>
@prefix ao:     <http://example.org/ontology/annotation#>
@prefix inst:   <http://example.org/instance/>
@prefix snomed: <http://snomed.info/id/>
@prefix rdf:    <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
@prefix rdfs:   <http://www.w3.org/2000/01/rdf-schema#>
@prefix owl:    <http://www.w3.org/2002/07/owl#>
@prefix xsd:    <http://www.w3.org/2001/XMLSchema#>
@prefix dcterms:<http://purl.org/dc/terms/>
```

---

## Class Hierarchy

### Upper Ontology Classes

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

### WSI Ontology Classes

```
WholeSlideImage (subClassOf: DigitalImage)
  ├── Slide
  ├── StainingMethod
  ├── ScanResolution
  ├── SlideDirectory
  └── SlideLabel
```

### Patch Ontology Classes

```
Patch (subClassOf: DigitalImage)
  ├── PatchCoordinates
  ├── PatchResolution
  ├── PatchSize
  ├── PatchLabel
  ├── Protocol (subClassOf: prov:Plan)
  └── ExtractionMethod (subClassOf: prov:Agent)
```

### Feature Ontology Classes

```
FeatureVector (subClassOf: DigitalImage)
  ├── Encoder (subClassOf: prov:Agent)
  ├── EncoderType
  ├── FeatureStore
  ├── Protocol (subClassOf: prov:Plan)
  └── EmbeddingMetadata
```

### Annotation Ontology Classes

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

### Skin Morphology Classes (from SNOMED CT)

```
skin:* (all classes from snomed_ct_codes.csv)
  ├── Hierarchical relationships maintained
  └── Linked to SNOMED CT URIs (snomed:CODE)

Examples:
  skin:epidermis
  skin:dermis
  skin:subcutaneous_tissue
  skin:squamous_cell_carcinoma
  skin:acanthosis
  skin:actinic_keratosis
  skin:air_bubble
  ... (112 total)
```

---

## Property Reference

### WSI Properties

| Property | Domain | Range | Type |
|----------|--------|-------|------|
| `wsio:hasSlide` | WholeSlideImage | Slide | Object |
| `wsio:hasStain` | WholeSlideImage | StainingMethod | Object |
| `wsio:hasResolution` | WholeSlideImage | ScanResolution | Object |
| `wsio:hasSlideLabel` | WholeSlideImage | SlideLabel | Object |
| `wsio:hasLabel` | WholeSlideImage | smo:* | Object |
| `wsio:slideId` | WholeSlideImage | xsd:string | Datatype |
| `wsio:filePath` | WholeSlideImage | xsd:string | Datatype |
| `wsio:pixelWidth` | WholeSlideImage | xsd:float | Datatype |
| `wsio:pixelHeight` | WholeSlideImage | xsd:float | Datatype |
| `wsio:imageWidth` | WholeSlideImage | xsd:integer | Datatype |
| `wsio:imageHeight` | WholeSlideImage | xsd:integer | Datatype |
| `wsio:numberOfPatches` | WholeSlideImage | xsd:integer | Datatype |

### Patch Properties

| Property | Domain | Range | Type |
|----------|--------|-------|------|
| `po:extractedFromSlide` | Patch | wsio:WholeSlideImage | Object |
| `po:hasLabel` | Patch | smo:* | Object |
| `po:patchId` | Patch | xsd:string | Datatype |
| `po:imageId` | Patch | xsd:string | Datatype |
| `po:coordinateX` | Patch | xsd:integer | Datatype |
| `po:coordinateY` | Patch | xsd:integer | Datatype |
| `po:patchWidth` | Patch | xsd:integer | Datatype |
| `po:patchHeight` | Patch | xsd:integer | Datatype |
| `po:pixelWidth` | Patch | xsd:float | Datatype |
| `po:embeddingPath` | Patch | xsd:string | Datatype |

### Feature Properties

| Property | Domain | Range | Type |
|----------|--------|-------|------|
| `fo:encodedWithModel` | FeatureVector | fo:EncoderType | Object |
| `fo:extractedFromPatch` | FeatureVector | po:Patch | Object |
| `fo:storedInStore` | FeatureVector | fo:FeatureStore | Object |
| `prov:wasGeneratedBy` | FeatureVector | fo:Encoder | Object |
| `fo:followedProtocol` | FeatureVector | fo:Protocol | Object |
| `fo:featureId` | FeatureVector | xsd:string | Datatype |
| `fo:patchId` | FeatureVector | xsd:string | Datatype |
| `fo:encoder` | FeatureVector | xsd:string | Datatype |
| `fo:dimension` | FeatureVector | xsd:integer | Datatype |
| `fo:embeddingPath` | FeatureVector | xsd:string | Datatype |
| `fo:embeddingFormat` | FeatureVector | xsd:string | Datatype |
| `fo:generatedDate` | FeatureVector | xsd:dateTime | Datatype |
| `fo:encoderVersion` | FeatureVector | xsd:string | Datatype |
| `fo:protocolName` | FeatureVector | xsd:string | Datatype |
| `fo:protocolVersion` | FeatureVector | xsd:string | Datatype |
| `fo:extractionSoftware` | FeatureVector | xsd:string | Datatype |
| `fo:extractionParameters` | FeatureVector | xsd:string | Datatype |

### Annotation Properties

| Property | Domain | Range | Type |
|----------|--------|-------|------|
| `ao:annotatesSlide` | SlideAnnotation | wsio:WholeSlideImage | Object |
| `ao:annotatesPatch` | PatchAnnotation | po:Patch | Object |
| `ao:refersToTissue` | Annotation | ao:TissueRegion | Object |
| `ao:linkedToSnomed` | Annotation | smo:* | Object |
| `ao:hasMask` | Annotation | ao:AnnotationMask | Object |
| `prov:wasGeneratedBy` | Annotation | ao:AnnotationSoftware | Object |
| `ao:followedProtocol` | Annotation | ao:Protocol | Object |
| `ao:annotationId` | Annotation | xsd:string | Datatype |
| `ao:slideId` | Annotation | xsd:string | Datatype |
| `ao:patchId` | Annotation | xsd:string | Datatype |
| `ao:snomedCode` | Annotation | xsd:string | Datatype |
| `ao:annotationType` | Annotation | xsd:string | Datatype |
| `ao:maskPath` | Annotation | xsd:string | Datatype |
| `ao:maskFormat` | Annotation | xsd:string | Datatype |
| `ao:maskValue` | Annotation | xsd:integer | Datatype |
| `ao:confidenceScore` | Annotation | xsd:float | Datatype |
| `ao:annotatedDate` | Annotation | xsd:dateTime | Datatype |
| `ao:annotatedBy` | Annotation | xsd:string | Datatype |
| `ao:annotationSoftware` | Annotation | xsd:string | Datatype |
| `ao:softwareVersion` | Annotation | xsd:string | Datatype |
| `ao:protocolName` | Annotation | xsd:string | Datatype |
| `ao:protocolVersion` | Annotation | xsd:string | Datatype |
| `ao:annotationParameters` | Annotation | xsd:string | Datatype |

### Skin Morphology Properties

| Property | Domain | Range | Type |
|----------|--------|-------|------|
| `smo:hasSnomidCtCode` | smo:* | xsd:string | Datatype |
| `owl:equivalentClass` | smo:* | snomed:CODE | Object |
| `rdfs:subClassOf` | smo:* | smo:* | Object |

---

## Common Instance URIs

### Slides
```
inst:slide_SLIDE_001
inst:slide_SLIDE_002
inst:slide_{slide_id}
```

### Patches
```
inst:patch_SLIDE_001_P00000
inst:patch_{slide_id}_P{index:05d}
inst:patch_{patch_id}
```

### Features
```
inst:feature_SLIDE_001_P00000_UNI
inst:feature_{patch_id}_{encoder}
inst:feature_{feature_id}
```

### Annotations
```
inst:annotation_ANN_SLIDE_001
inst:annotation_{annotation_id}
```

---

## SPARQL Query Templates

### Template 1: Get All Resources by Type
```sparql
SELECT ?resource
WHERE {
  ?resource a RESOURCE_CLASS .
}
```

### Template 2: Get Resources with Specific Property Value
```sparql
SELECT ?resource
WHERE {
  ?resource PROPERTY_NAME ?value ;
            PROPERTY_VALUE ?target .
}
```

### Template 3: Count by Category
```sparql
SELECT ?category (COUNT(?item) as ?count)
WHERE {
  ?item PROPERTY_NAME ?category .
}
GROUP BY ?category
ORDER BY DESC(?count)
```

### Template 4: Multi-step Joins
```sparql
SELECT ?a ?b ?c
WHERE {
  ?a CLASS_A ?b .
  ?b CLASS_B ?c .
}
```

### Template 5: Optional Properties
```sparql
SELECT ?resource ?property ?value
WHERE {
  ?resource a CLASS .
  OPTIONAL { ?resource PROPERTY ?value }
}
```

---

## Common Queries

### Get all slides with tissue type
```sparql
PREFIX wsio: <http://example.org/ontology/wsi#>
PREFIX skin: <http://example.org/ontology/skin#>

SELECT ?slide ?slideId
WHERE {
  ?slide a wsio:WholeSlideImage ;
         wsio:slideId ?slideId ;
         wsio:hasLabel skin:TISSUE_TYPE .
}
```

### Get patches with embeddings from slide
```sparql
PREFIX wsio: <http://example.org/ontology/wsi#>
PREFIX po: <http://example.org/ontology/patch#>
PREFIX fo: <http://example.org/ontology/feature#>

SELECT ?patchId ?encoder ?dimension
WHERE {
  ?slide a wsio:WholeSlideImage ;
         wsio:slideId "SLIDE_001" .
  ?patch po:extractedFromSlide ?slide .
  ?feature fo:extractedFromPatch ?patch ;
           fo:encoder ?encoder ;
           fo:dimension ?dimension .
}
```

### Count annotations by type
```sparql
PREFIX ao: <http://example.org/ontology/annotation#>

SELECT ?annotationType (COUNT(?annotation) as ?count)
WHERE {
  ?annotation ao:annotationType ?annotationType .
}
GROUP BY ?annotationType
ORDER BY DESC(?count)
```

---

## Encoder Types

### Dynamic Encoder Creation
Encoder instances (e.g., UNI, Virchow2, Custom) are created dynamically during the data integration step when feature metadata is extracted. This allows flexibility and doesn't require schema modifications.

### Adding Custom Encoder Instance
```turtle
fo:MyCustomEncoder a fo:EncoderType ;
  rdfs:label "My Custom Encoder" ;
  rdfs:comment "Description of encoder" .
```

---

## Tissue Region Types

```
ao:epidermis
ao:dermis
ao:subcutaneous_tissue
ao:tumor
ao:scar
ao:background
ao:artifact
```

### Adding Custom Tissue Type
```turtle
ao:custom_tissue a ao:TissueRegion ;
  rdfs:label "Custom Tissue Type" .
```

---

## Annotation Types

```
"whole"   - Slide-level annotation (whole slide)
"pixel"   - Pixel-level mask annotation
"patch"   - Patch-level annotation
```

---

## Data Types

| Type | Examples | Description |
|------|----------|-------------|
| `xsd:string` | "SLIDE_001", "H&E", "/path/to/file" | Text strings |
| `xsd:integer` | 256, 512, 1024 | Whole numbers (size, count) |
| `xsd:float` | 0.25, 0.5, 1024.0 | Decimal numbers (resolution, overlap) |
| `xsd:dateTime` | 2025-01-04T10:30:00 | ISO 8601 timestamps |
| `xsd:boolean` | true, false | Boolean values |

---

## File Formats

| Property | Format | Examples |
|----------|--------|----------|
| `wsio:filePath` | File path | "/data/slides/SLIDE_001.tif" |
| `fo:embeddingPath` | File path | "/embeddings/UNI/slide_001.npy" |
| `ao:maskPath` | File path | "/annotations/SLIDE_001_mask.tif" |
| `fo:embeddingFormat` | Format code | "npy", "pt", "h5" |
| `wsio:fileFormat` | Format code | "tif" |

---

## Export to Common Formats

### To Pandas DataFrame
```python
results = graph.query(sparql_query)
df = pd.DataFrame([(row[0], row[1], row[2]) for row in results],
                  columns=['col1', 'col2', 'col3'])
```

### To JSON
```python
import json
results = graph.query(sparql_query)
json_data = json.dumps([dict(row) for row in results])
```

### To CSV
```python
results = graph.query(sparql_query)
df = pd.DataFrame(results)
df.to_csv('output.csv', index=False)
```

### To RDF/XML
```python
graph.serialize(destination="output.rdf", format="xml")
```

---

## Validation Rules

✅ All slides must have unique `wsio:slideId`
✅ All patches must have unique `po:patchId`
✅ All features must have unique `fo:featureId`
✅ All annotations must have unique `ao:annotationId`
✅ Patches must link to parent slide via `po:extractedFromSlide`
✅ Features must link to parent patch via `fo:extractedFromPatch`
✅ Labels must reference classes from `smo:*` or `ao:*`
✅ Annotations must have valid `ao:annotationType` values

---

## Performance Tips

1. **Indexing:** Use URIRef for subject queries
2. **Filtering:** Apply most specific constraints first
3. **Optional:** Only use OPTIONAL when necessary
4. **Limits:** Use LIMIT in initial queries
5. **Distinct:** Use DISTINCT to remove duplicates
6. **Prefixes:** Define prefixes to keep queries readable

---

## Common Mistakes

❌ Forgetting PREFIX declarations
❌ Mixing up property ranges (Object vs Datatype)
❌ Missing DISTINCT when aggregating
❌ Using wrong separators in URIs
❌ Not escaping special characters
❌ Assuming object properties can take literal values

---

## Troubleshooting

**Q: Query returns no results**
A: Check PREFIX declarations, verify URIs match exactly

**Q: Type mismatch error**
A: Ensure using Object properties for class URIs, Datatype properties for literals

**Q: Slow query**
A: Add more specific constraints, consider LIMIT for exploration

**Q: Duplicate results**
A: Add DISTINCT keyword or GROUP BY clause

---

This is a quick lookup reference. For detailed explanations, see ONTOLOGY_GUIDE.md
