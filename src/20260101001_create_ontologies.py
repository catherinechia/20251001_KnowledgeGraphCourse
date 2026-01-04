#!/usr/bin/env python3
"""
Create interconnected RDF/OWL ontologies for histopathology image analysis.

This script generates 6 complementary ontologies:
0. Shared Upper Ontology (uppero.ttl) - Core concepts and relations
1. Skin Morphology Ontology (smo.ttl) - Skin structures from SNOMED CT
2. Whole Slide Image Ontology (wsio.ttl) - WSI metadata and properties
3. Patch Ontology (po.ttl) - Image patches with features and annotations
4. Feature Store Ontology (fo.ttl) - Feature embeddings and metadata
5. Annotation Store Ontology (ao.ttl) - Slide-level and patch-level annotations

References:
- Lindman et al. (2019) on ontology-driven WSI libraries
- SNOMED CT: https://browser.ihtsdotools.org/

Dependencies:
  pip install rdflib pandas pydotplus graphviz
  Download Graphviz from: https://www.graphviz.org/download/
"""

from rdflib import Graph, Namespace, RDF, RDFS, URIRef, Literal
from rdflib.namespace import XSD, PROV, OWL, DCTERMS
import pandas as pd
import os
from datetime import datetime

# Set graphviz path for Windows
os.environ["PATH"] += os.pathsep + r"C:\Program Files\Graphviz\bin"

####################################################################################
# Subset of SNOMED CT codes for skin morphology
####################################################################################
path_classes = r"C:\Users\Catherine\OneDrive - Erasmus MC\PhD\Histogenomics\20251001_KG\data\snomed_ct_codes.csv"
dir_out = r"C:\Users\Catherine\OneDrive - Erasmus MC\PhD\Histogenomics\20251001_KG\data"

output_onto_upper_ttl = os.path.join(dir_out, 'onto', "uppero.ttl")
output_onto_skin_ttl = os.path.join(dir_out, 'onto', "smo.ttl")
output_onto_wsi_ttl = os.path.join(dir_out, 'onto', "wsio.ttl")
output_onto_patch_ttl = os.path.join(dir_out, 'onto', "po.ttl")
output_onto_feat_ttl = os.path.join(dir_out, 'onto', "fo.ttl")
output_onto_anno_ttl = os.path.join(dir_out, 'onto', "ao.ttl")
# Read SNOMED CT codes
df_class = pd.read_csv(path_classes)

# Create a new column "class_uri" by applying UpperCamelCase to the values in the "class" column
df_class['class_uri'] = df_class['class'].str.split(' ').apply(lambda x: ''.join(word.capitalize() for word in x))
df_class['class_uri'] = df_class['class_uri'].str.strip()

####################################################################################
# 0. SHARED UPPER ONTOLOGY (uppero.ttl)
####################################################################################
def create_upper_ontology():
    """
    Create shared upper ontology with core classes and properties.
    Core Classes:
    - DigitalImage: Base class for all digital images
    - SpatialRegion: Spatial regions in images
    - Annotation: Annotations on images/regions
    - FeatureVector: Computed features
    - Tissue: Tissue types
    - HistopathologicalEntity: Domain-specific entities
    """
    g_upper = Graph()
    g_upper.bind("upper", Namespace("https://catherinechia.github.io/skinKG/upper#"))
    g_upper.bind("prov", PROV)
    g_upper.bind("dcterms", DCTERMS) #all metadata terms maintained by the Dublin Core Metadata Initiative
    g_upper.bind("owl", OWL)
    g_upper.bind("rdfs", RDFS)
    g_upper.bind("xsd", XSD)
    #
    upper = Namespace("https://catherinechia.github.io/skinKG/upper#")
    #
    # Define upper-level classes
    classes = {
        'DigitalImage': 'A digital image (WSI or patch)',
        'WholeSlideImage': 'A whole slide image in TIF format',
        'SpatialRegion': 'A spatial region within an image. May consist of multiple patches or pixels',
        'Patch': 'A patch extracted from a whole slide image',
        'FeatureVector': 'A computed feature vector/embedding',
        'FeatureEncoder': 'Feature extraction method',
        'Annotation': 'An annotation on an image or region',
        'Tissue': 'A tissue type or structure',
        'Stain': 'Staining method applied to tissue',
        'HistopathologicalEntity': 'Domain-specific histopathological entity',
        'CoordinateSystem': 'Coordinate reference system for spatial data',
    }
    #
    for class_name, description in classes.items():
        uri = upper[class_name]
        g_upper.add((uri, RDF.type, OWL.Class))
        g_upper.add((uri, RDFS.label, Literal(class_name)))
        g_upper.add((uri, RDFS.comment, Literal(description)))
    #
    # Establish class hierarchies
    g_upper.add((upper.WholeSlideImage, RDFS.subClassOf, upper.DigitalImage))
    g_upper.add((upper.Patch, RDFS.subClassOf, upper.DigitalImage))
    #
    # Define core object properties
    object_properties = {
        'hasSpatialRegion': ('has spatial region', upper.DigitalImage, upper.SpatialRegion),
        'hasImageAnnotation': ('has image annotation', upper.WholeSlideImage, upper.Annotation),
        'extractedFrom': ('extracted from', upper.Patch, upper.WholeSlideImage),
        'hasFeature': ('has feature', upper.Patch, upper.FeatureVector),
        'encodedWith': ('encoded with', upper.FeatureVector, upper.FeatureEncoder),
        'hasPatchAnnotation': ('has patch annotation', upper.Patch, upper.Annotation),
        'derivedFrom': ('derived from', upper.FeatureVector, upper.Patch),
        'annotatedWith': ('annotated with', upper.Annotation, upper.HistopathologicalEntity),
        'usesStain': ('uses stain', upper.WholeSlideImage, upper.Stain),
        'hasCoordinateSystem': ('has coordinate system', upper.DigitalImage, upper.CoordinateSystem),
    }
    #
    for prop_name, (label, domain, range_) in object_properties.items():
        uri = upper[prop_name]
        g_upper.add((uri, RDF.type, OWL.ObjectProperty))
        g_upper.add((uri, RDFS.label, Literal(label)))
        g_upper.add((uri, RDFS.domain, domain))
        g_upper.add((uri, RDFS.range, range_))
    #
    # Define core datatype properties
    datatype_properties = {
        'hasIdentifier': (Literal('has identifier'), XSD.string),
        'hasResolution': (Literal('has resolution (μm/pixel)'), XSD.float),
        'hasCoordinate': (Literal('has coordinate'), XSD.string),
        'hasTimestamp': (Literal('has timestamp'), XSD.dateTime),
        'hasSize': (Literal('has size'), XSD.integer),
        'hasPath': (Literal('has file path'), XSD.string),
        'hasFormat': (Literal('has file format'), XSD.string),
    }
    #
    for prop_name, (label, dtype) in datatype_properties.items():
        uri = upper[prop_name]
        g_upper.add((uri, RDF.type, OWL.DatatypeProperty))
        g_upper.add((uri, RDFS.label, label))
        g_upper.add((uri, RDFS.range, dtype))
    #
    # Metadata
    g_upper.add((upper.Ontology, RDF.type, OWL.Ontology))
    g_upper.add((upper.Ontology, RDFS.label, Literal("Shared Upper Ontology for skinKG")))
    g_upper.add((upper.Ontology, DCTERMS.created, Literal(datetime.now().isoformat())))
    #
    return g_upper

####################################################################################
# 1. SKIN MORPHOLOGY ONTOLOGY (smo.ttl)
####################################################################################
def create_skin_morphology_ontology(df_snomed):
    """
    Create skin morphology ontology from SNOMED CT codes.
    Links SNOMED CT concepts to our domain ontology.
    """
    g_skin = Graph()
    g_skin.bind("skin", Namespace("https://catherinechia.github.io/skinKG/skin#"))
    g_skin.bind("snomed", Namespace("http://purl.bioontology.org/ontology/SNOMEDCT/"))
    g_skin.bind("upper", Namespace("https://catherinechia.github.io/skinKG/upper#"))
    g_skin.bind("owl", OWL)
    g_skin.bind("rdfs", RDFS)
    g_skin.bind("xsd", XSD)
    g_skin.bind("dcterms", DCTERMS)
    #
    skin = Namespace("https://catherinechia.github.io/skinKG/skin#")
    snomed = Namespace("http://purl.bioontology.org/ontology/SNOMEDCT/")
    upper = Namespace("https://catherinechia.github.io/skinKG/upper#")
    #
    # Add all SNOMED CT classes
    for idx, row in df_snomed.iterrows():
        class_uri = skin[row['class_uri']]
        snomed_code = str(row['code']) if pd.notna(row['code']) else None
        label = str(row['class']) if pd.notna(row['class']) else 'Unknown'
        category = str(row['category']) if pd.notna(row['category']) else 'Unknown'
        #
        # Class definition
        g_skin.add((class_uri, RDF.type, OWL.Class))
        g_skin.add((class_uri, RDFS.label, Literal(label)))
        g_skin.add((class_uri, RDFS.comment, Literal(f"SNOMED CT: {category}")))
        #
        # Link to SNOMED CT
        if snomed_code:
            g_skin.add((class_uri, skin.hasSnomedCtCode, Literal(snomed_code)))
            g_skin.add((class_uri, OWL.equivalentClass, snomed[snomed_code]))
        #
        # Type based on category
        if 'artifact' in category.lower():
            g_skin.add((class_uri, RDFS.subClassOf, upper.Stain))
        elif 'body structure' in category.lower():
            g_skin.add((class_uri, RDFS.subClassOf, upper.Tissue))
        else:
            # All others: morphologic abnormality, proliferation, neoplasm, disorder, bcc, cscc, melanoma, etc.
            g_skin.add((class_uri, RDFS.subClassOf, upper.HistopathologicalEntity))
        #
        # Hierarchical relationships
        if pd.notna(row['child']) and row['child'] != '-1':
            children = [c.strip() for c in str(row['child']).split(',')]
            for child_code in children:
                # Find child in dataframe
                child_rows = df_snomed[df_snomed['code'].astype(str) == child_code]
                if not child_rows.empty:
                    child_uri = skin[child_rows.iloc[0]['class_uri']]
                    g_skin.add((child_uri, RDFS.subClassOf, class_uri))
    #
    # Metadata
    g_skin.add((skin.Ontology, RDF.type, OWL.Ontology))
    g_skin.add((skin.Ontology, RDFS.label, Literal("Skin Morphology Ontology (based on SNOMED CT)")))
    g_skin.add((skin.Ontology, DCTERMS.created, Literal(datetime.now().isoformat())))
    g_skin.add((skin.Ontology, DCTERMS.description, Literal(
        "Ontology of skin morphological structures from SNOMED CT, including normal tissues, "
        "abnormal structures, and H&E staining artifacts"
    )))
    #
    return g_skin

####################################################################################
# 2. WHOLE SLIDE IMAGE ONTOLOGY (wsio.ttl)
####################################################################################
def create_wsi_ontology():
    """
    Create ontology for whole slide images.
    Includes properties for stain, resolution, slide labeling, and patch references.
    """
    g_wsi = Graph()
    g_wsi.bind("wsi", Namespace("https://catherinechia.github.io/skinKG/wsi#"))
    g_wsi.bind("upper", Namespace("https://catherinechia.github.io/skinKG/upper#"))
    g_wsi.bind("skin", Namespace("https://catherinechia.github.io/skinKG/skin#"))
    g_wsi.bind("patch", Namespace("https://catherinechia.github.io/skinKG/patch#"))
    g_wsi.bind("prov", PROV)
    g_wsi.bind("owl", OWL)
    g_wsi.bind("rdfs", RDFS)
    g_wsi.bind("xsd", XSD)
    g_wsi.bind("dcterms", DCTERMS)
    #
    wsi = Namespace("https://catherinechia.github.io/skinKG/wsi#")
    upper = Namespace("https://catherinechia.github.io/skinKG/upper#")
    skin = Namespace("https://catherinechia.github.io/skinKG/skin#")
    patch = Namespace("https://catherinechia.github.io/skinKG/patch#")
    #
    # WSI-specific classes
    wsi_classes = {
        'WholeSlideImage': 'A whole slide image instance',
        'Slide': 'Physical slide with tissue',
        'SlideLabel': 'Label/identifier for a slide',
        'StainingMethod': 'Histological staining method',
        'ScanResolution': 'Image resolution level in mpp (microns per pixel)',
        'SlideDirectory': 'Directory path for slide storage',
        'PatchCoordinates': 'Spatial coordinates of patches',
        'Institution': 'Institution or organization that created/owns the WSI',
        'Scanner': 'Scanning device used to digitize the slide',
        'Protocol': 'Scanning or processing protocol applied',
    }
    #
    for class_name, description in wsi_classes.items():
        uri = wsi[class_name]
        g_wsi.add((uri, RDF.type, OWL.Class))
        g_wsi.add((uri, RDFS.label, Literal(class_name)))
        g_wsi.add((uri, RDFS.comment, Literal(description)))
        #
        # Link to upper ontology
        if class_name == 'WholeSlideImage':
            g_wsi.add((uri, RDFS.subClassOf, upper.WholeSlideImage))
        elif class_name in ['StainingMethod']:
            g_wsi.add((uri, RDFS.subClassOf, upper.Stain))
        elif class_name in ['Institution', 'Scanner']:
            g_wsi.add((uri, RDFS.subClassOf, PROV.Agent))
        elif class_name == 'Protocol':
            g_wsi.add((uri, RDFS.subClassOf, PROV.Plan))
    #
    # Note: Specific scan resolution instances (e.g., 0.25mpp, 0.5mpp, etc.) will be created
    # dynamically during the data integration step when WSI metadata is extracted.
    #
    # WSI object properties
    wsi_props = {
        'hasSlide': ('has physical slide', wsi.WholeSlideImage, wsi.Slide),
        'hasStain': ('has staining method', wsi.WholeSlideImage, wsi.StainingMethod),
        'hasResolution': ('has scan resolution', wsi.WholeSlideImage, wsi.ScanResolution),
        'hasSlideLabel': ('has slide label', wsi.WholeSlideImage, wsi.SlideLabel),
        'hasSlideDirectory': ('has directory path', wsi.WholeSlideImage, wsi.SlideDirectory),
        'hasPatch': ('has patch', wsi.WholeSlideImage, patch.Patch),
        'hasLabel': ('has tissue label', wsi.WholeSlideImage, skin.skin),  # Links to SNOMED CT
    }
    #
    for prop_name, (label, domain, range_) in wsi_props.items():
        uri = wsi[prop_name]
        g_wsi.add((uri, RDF.type, OWL.ObjectProperty))
        g_wsi.add((uri, RDFS.label, Literal(label)))
        g_wsi.add((uri, RDFS.domain, domain))
        g_wsi.add((uri, RDFS.range, range_))
    #
    # PROV-based provenance properties
    # Use standard PROV vocabulary for provenance tracking
    prov_props = [
        (PROV.wasAttributedTo, 'was attributed to', wsi.WholeSlideImage, wsi.Institution),
        (PROV.wasGeneratedBy, 'was generated by', wsi.WholeSlideImage, wsi.Scanner),
        (wsi.followedProtocol, 'followed protocol', wsi.WholeSlideImage, wsi.Protocol),
    ]
    #
    for prop_uri, label, domain, range_ in prov_props:
        g_wsi.add((prop_uri, RDF.type, OWL.ObjectProperty))
        g_wsi.add((prop_uri, RDFS.label, Literal(label)))
        g_wsi.add((prop_uri, RDFS.domain, domain))
        g_wsi.add((prop_uri, RDFS.range, range_))
    #
    # WSI datatype properties
    wsi_dtype_props = {
        'slideId': ('slide identifier', XSD.string),
        'filePath': ('file path', XSD.string),
        'fileFormat': ('file format', XSD.string),
        'pixelWidth': ('pixel width in μm', XSD.float),
        'pixelHeight': ('pixel height in μm', XSD.float),
        'imageWidth': ('image width in pixels', XSD.integer),
        'imageHeight': ('image height in pixels', XSD.integer),
        'createdDate': ('creation date', XSD.dateTime),
        'scanDate': ('scan date', XSD.dateTime),
        'institutionName': ('institution name', XSD.string),
        'scannerModel': ('scanner model', XSD.string),
        'scannerManufacturer': ('scanner manufacturer', XSD.string),
        'protocolName': ('protocol name', XSD.string),
        'creator': ('creator/operator', XSD.string),
        'dataSource': ('data source or repository', XSD.string),
        'license': ('usage license', XSD.string),
        'accessionNumber': ('accession number', XSD.string),
        'version': ('version number', XSD.string),
        'processingHistory': ('processing history', XSD.string),
    }
    #
    for prop_name, (label, dtype) in wsi_dtype_props.items():
        uri = wsi[prop_name]
        g_wsi.add((uri, RDF.type, OWL.DatatypeProperty))
        g_wsi.add((uri, RDFS.label, Literal(label)))
        g_wsi.add((uri, RDFS.range, dtype))
        g_wsi.add((uri, RDFS.domain, wsi.WholeSlideImage))
    #
    # Metadata
    g_wsi.add((wsi.Ontology, RDF.type, OWL.Ontology))
    g_wsi.add((wsi.Ontology, RDFS.label, Literal("Whole Slide Image Ontology")))
    g_wsi.add((wsi.Ontology, DCTERMS.created, Literal(datetime.now().isoformat())))
    g_wsi.add((wsi.Ontology, DCTERMS.description, Literal(
        "Ontology for whole slide image metadata including stain, resolution, slide labeling, "
        "directory structure, and comprehensive provenance information (institution, scanner, protocol, "
        "creator, license, processing history). Patch-specific properties (size, coordinates, count) are defined in Patch Ontology "
        "since multiple patch configurations may be used for a single WSI."
    )))
    #
    return g_wsi

####################################################################################
# 3. PATCH ONTOLOGY (po.ttl)
####################################################################################
def create_patch_ontology():
    """
    Create ontology for image patches.
    Includes patch ID, resolution, size, coordinates, labels, and feature embedding references.
    """
    g_patch = Graph()
    g_patch.bind("patch", Namespace("https://catherinechia.github.io/skinKG/patch#"))
    g_patch.bind("upper", Namespace("https://catherinechia.github.io/skinKG/upper#"))
    g_patch.bind("skin", Namespace("https://catherinechia.github.io/skinKG/skin#"))
    g_patch.bind("wsi", Namespace("https://catherinechia.github.io/skinKG/wsi#"))
    g_patch.bind("feat", Namespace("https://catherinechia.github.io/skinKG/feature#"))
    g_patch.bind("prov", PROV)
    g_patch.bind("owl", OWL)
    g_patch.bind("rdfs", RDFS)
    g_patch.bind("xsd", XSD)
    g_patch.bind("dcterms", DCTERMS)
    #
    patch = Namespace("https://catherinechia.github.io/skinKG/patch#")
    upper = Namespace("https://catherinechia.github.io/skinKG/upper#")
    skin = Namespace("https://catherinechia.github.io/skinKG/skin#")
    wsi = Namespace("https://catherinechia.github.io/skinKG/wsi#")
    feat = Namespace("https://catherinechia.github.io/skinKG/feature#")
    #
    # Patch-specific classes
    patch_classes = {
        'Patch': 'A single image patch',
        'PatchID': 'Unique identifier for a patch',
        'PatchCoordinates': 'X, Y coordinates of patch',
        'PatchResolution': 'Resolution of patch in μm/pixel',
        'PatchSize': 'Size of patch in pixels',
        'PatchOverlap': 'Overlap between patches in pixels',
        'PatchLabel': 'Tissue label for patch',
        'Protocol': 'Patch extraction protocol or workflow',
        'ExtractionMethod': 'Method or tool used to extract patches',
    }
    #
    for class_name, description in patch_classes.items():
        uri = patch[class_name]
        g_patch.add((uri, RDF.type, OWL.Class))
        g_patch.add((uri, RDFS.label, Literal(class_name)))
        g_patch.add((uri, RDFS.comment, Literal(description)))
        #
        if class_name == 'Patch':
            g_patch.add((uri, RDFS.subClassOf, upper.Patch))
        elif class_name == 'Protocol':
            g_patch.add((uri, RDFS.subClassOf, PROV.Plan))
        elif class_name == 'ExtractionMethod':
            g_patch.add((uri, RDFS.subClassOf, PROV.Agent))
    #
    # Patch object properties
    patch_props = {
        'extractedFromSlide': ('extracted from slide', patch.Patch, wsi.WholeSlideImage),
        'hasLabel': ('has tissue label', patch.Patch, skin.skin),
        'hasCoordinates': ('has patch coordinates', patch.Patch, patch.PatchCoordinates),
        'hasFeature': ('has feature vector', patch.Patch, feat.FeatureVector),
    }
    #
    for prop_name, (label, domain, range_) in patch_props.items():
        uri = patch[prop_name]
        g_patch.add((uri, RDF.type, OWL.ObjectProperty))
        g_patch.add((uri, RDFS.label, Literal(label)))
        g_patch.add((uri, RDFS.domain, domain))
        g_patch.add((uri, RDFS.range, range_))
    #
    # PROV-based provenance properties
    # Use standard PROV vocabulary for provenance tracking
    prov_props = [
        (PROV.wasGeneratedBy, 'was generated by', patch.Patch, patch.ExtractionMethod),
        (patch.followedProtocol, 'followed protocol', patch.Patch, patch.Protocol),
    ]
    #
    for prop_uri, label, domain, range_ in prov_props:
        g_patch.add((prop_uri, RDF.type, OWL.ObjectProperty))
        g_patch.add((prop_uri, RDFS.label, Literal(label)))
        g_patch.add((prop_uri, RDFS.domain, domain))
        g_patch.add((prop_uri, RDFS.range, range_))
    #
    # Patch datatype properties
    patch_dtype_props = {
        'patchId': ('patch identifier', XSD.string),
        'imageId': ('parent image identifier', XSD.string),
        'pixelWidth': ('pixel width in μm', XSD.float),
        'pixelHeight': ('pixel height in μm', XSD.float),
        'patchWidth': ('patch width in pixels', XSD.integer),
        'patchHeight': ('patch height in pixels', XSD.integer),
        'patchOverlap': ('patch overlap in pixels', XSD.integer),
        'coordinateX': ('X coordinate', XSD.integer),
        'coordinateY': ('Y coordinate', XSD.integer),
        'numberOfPatches': ('number of patches extracted with this configuration', XSD.integer),
        'createdDate': ('creation date', XSD.dateTime),
        'extractionMethodName': ('extraction method name', XSD.string),
        'protocolName': ('protocol name', XSD.string),
        'protocolVersion': ('protocol version', XSD.string),
        'extractionSoftware': ('extraction software', XSD.string),
        'extractionParameters': ('extraction parameters', XSD.string),
    }
    #
    for prop_name, (label, dtype) in patch_dtype_props.items():
        uri = patch[prop_name]
        g_patch.add((uri, RDF.type, OWL.DatatypeProperty))
        g_patch.add((uri, RDFS.label, Literal(label)))
        g_patch.add((uri, RDFS.range, dtype))
        if prop_name not in ['imageId', 'embeddingPath', 'createdDate']:
            g_patch.add((uri, RDFS.domain, patch.Patch))
    #
    # Metadata
    g_patch.add((patch.Ontology, RDF.type, OWL.Ontology))
    g_patch.add((patch.Ontology, RDFS.label, Literal("Patch Ontology")))
    g_patch.add((patch.Ontology, DCTERMS.created, Literal(datetime.now().isoformat())))
    g_patch.add((patch.Ontology, DCTERMS.description, Literal(
        "Ontology for image patches including ID, resolution, size, coordinates, labels linked to "
        "SNOMED CT skin morphology, feature references, and PROV-based provenance tracking "
        "(extraction method, protocol, creation date)"
    )))
    #
    return g_patch

####################################################################################
# 4. FEATURE STORE ONTOLOGY (fo.ttl)
####################################################################################
def create_feature_ontology():
    """
    Create ontology for feature embeddings.
  Tracks encoder, resolution, patch size, and overlap information.
    """
    g_feat = Graph()
    g_feat.bind("feat", Namespace("https://catherinechia.github.io/skinKG/feature#"))
    g_feat.bind("upper", Namespace("https://catherinechia.github.io/skinKG/upper#"))
    g_feat.bind("patch", Namespace("https://catherinechia.github.io/skinKG/patch#"))
    g_feat.bind("prov", PROV)
    g_feat.bind("owl", OWL)
    g_feat.bind("rdfs", RDFS)
    g_feat.bind("xsd", XSD)
    g_feat.bind("dcterms", DCTERMS)
    #
    feat = Namespace("https://catherinechia.github.io/skinKG/feature#")
    upper = Namespace("https://catherinechia.github.io/skinKG/upper#")
    patch = Namespace("https://catherinechia.github.io/skinKG/patch#")
    #
    # Feature-specific classes
    feat_classes = {
        'FeatureVector': 'A computed feature embedding',
        'Encoder': 'Feature extraction model/encoder',
        'FeatureStore': 'Container for feature embeddings',
        'EncoderType': 'Type of encoder model',
        'EmbeddingMetadata': 'Metadata for embeddings',
        'Protocol': 'Feature extraction protocol or workflow',
    }
    #
    for class_name, description in feat_classes.items():
        uri = feat[class_name]
        g_feat.add((uri, RDF.type, OWL.Class))
        g_feat.add((uri, RDFS.label, Literal(class_name)))
        g_feat.add((uri, RDFS.comment, Literal(description)))
        
        if class_name == 'FeatureVector':
            g_feat.add((uri, RDFS.subClassOf, upper.FeatureVector))
        elif class_name in ['Encoder', 'EncoderType']:
            g_feat.add((uri, RDFS.subClassOf, PROV.Agent))
        elif class_name == 'Protocol':
            g_feat.add((uri, RDFS.subClassOf, PROV.Plan))
    #
    # Note: Specific encoder instances (e.g., UNI, Virchow2, etc.) will be created
    # dynamically during the data integration step when feature metadata is extracted.
    #
    # Feature object properties
    feat_props = {
        'encodedWithModel': ('encoded with model', feat.FeatureVector, feat.EncoderType),
        'extractedFromPatch': ('extracted from patch', feat.FeatureVector, patch.Patch),
        'storedInStore': ('stored in feature store', feat.FeatureVector, feat.FeatureStore),
    }
    
    for prop_name, (label, domain, range_) in feat_props.items():
        uri = feat[prop_name]
        g_feat.add((uri, RDF.type, OWL.ObjectProperty))
        g_feat.add((uri, RDFS.label, Literal(label)))
        g_feat.add((uri, RDFS.domain, domain))
        g_feat.add((uri, RDFS.range, range_))
    #
    # PROV-based provenance properties
    # Use standard PROV vocabulary for provenance tracking
    prov_props = [
        (PROV.wasGeneratedBy, 'was generated by', feat.FeatureVector, feat.Encoder),
        (feat.followedProtocol, 'followed protocol', feat.FeatureVector, feat.Protocol),
    ]
    #
    for prop_uri, label, domain, range_ in prov_props:
        g_feat.add((prop_uri, RDF.type, OWL.ObjectProperty))
        g_feat.add((prop_uri, RDFS.label, Literal(label)))
        g_feat.add((prop_uri, RDFS.domain, domain))
        g_feat.add((prop_uri, RDFS.range, range_))
    #
    # Feature datatype properties
    feat_dtype_props = {
        'featureId': ('feature identifier', XSD.string),
        'patchId': ('patch identifier', XSD.string),
        'encoder': ('encoder model name', XSD.string),
        'dimension': ('feature vector length or dimension', XSD.integer),
        'embeddingPath': ('path to embedding file', XSD.string),
        'embeddingFormat': ('embedding file format (e.g., npy, pt)', XSD.string),
        'generatedDate': ('generation date', XSD.dateTime),
        'encoderVersion': ('encoder model version', XSD.string),
        'protocolName': ('protocol name', XSD.string),
        'protocolVersion': ('protocol version', XSD.string),
        'extractionSoftware': ('feature extraction software', XSD.string),
        'extractionParameters': ('extraction parameters', XSD.string),
    }
    #
    for prop_name, (label, dtype) in feat_dtype_props.items():
        uri = feat[prop_name]
        g_feat.add((uri, RDF.type, OWL.DatatypeProperty))
        g_feat.add((uri, RDFS.label, Literal(label)))
        g_feat.add((uri, RDFS.range, dtype))
        g_feat.add((uri, RDFS.domain, feat.FeatureVector))
    #
    # Metadata
    g_feat.add((feat.Ontology, RDF.type, OWL.Ontology))
    g_feat.add((feat.Ontology, RDFS.label, Literal("Feature Store Ontology")))
    g_feat.add((feat.Ontology, DCTERMS.created, Literal(datetime.now().isoformat())))
    g_feat.add((feat.Ontology, DCTERMS.description, Literal(
        "Ontology for feature embeddings tracking patch ID (linking to Patch ontology), encoder model, "
        "vector dimensions, embedding storage paths, and PROV-based provenance tracking "
        "(encoder, protocol, generation date). Patch-specific properties (resolution, size, overlap) "
        "are defined in Patch ontology."
    )))
    #
    return g_feat

####################################################################################
# 5. ANNOTATION STORE ONTOLOGY (ao.ttl)
####################################################################################
def create_annotation_ontology():
    """
    Create ontology for annotations.
    Stores slide-level and patch-level tissue annotations linked to SNOMED CT codes.
    """
    g_anno = Graph()
    g_anno.bind("anno", Namespace("https://catherinechia.github.io/skinKG/annotation#"))
    g_anno.bind("upper", Namespace("https://catherinechia.github.io/skinKG/upper#"))
    g_anno.bind("skin", Namespace("https://catherinechia.github.io/skinKG/skin#"))
    g_anno.bind("patch", Namespace("https://catherinechia.github.io/skinKG/patch#"))
    g_anno.bind("wsi", Namespace("https://catherinechia.github.io/skinKG/wsi#"))
    g_anno.bind("prov", PROV)
    g_anno.bind("owl", OWL)
    g_anno.bind("rdfs", RDFS)
    g_anno.bind("xsd", XSD)
    g_anno.bind("dcterms", DCTERMS)
    #
    anno = Namespace("https://catherinechia.github.io/skinKG/annotation#")
    upper = Namespace("https://catherinechia.github.io/skinKG/upper#")
    skin = Namespace("https://catherinechia.github.io/skinKG/skin#")
    patch = Namespace("https://catherinechia.github.io/skinKG/patch#")
    wsi = Namespace("https://catherinechia.github.io/skinKG/wsi#")
    #
    # Annotation-specific classes
    anno_classes = {
        'Annotation': 'Base annotation class',
        'SlideAnnotation': 'Slide-level annotation',
        'PatchAnnotation': 'Patch-level annotation',
        'PixelAnnotation': 'Pixel-level tissue mask annotation',
        'TissueRegion': 'A tissue region (epidermis, dermis, etc)',
        'AnnotationMask': 'Binary or multi-class mask for annotation',
        'AnnotationSoftware': 'Software or tool used to create annotations',
        'Protocol': 'Annotation protocol or workflow',
    }
    #
    for class_name, description in anno_classes.items():
        uri = anno[class_name]
        g_anno.add((uri, RDF.type, OWL.Class))
        g_anno.add((uri, RDFS.label, Literal(class_name)))
        g_anno.add((uri, RDFS.comment, Literal(description)))
        
        if class_name == 'Annotation':
            g_anno.add((uri, RDFS.subClassOf, upper.Annotation))
        elif class_name == 'AnnotationSoftware':
            g_anno.add((uri, RDFS.subClassOf, PROV.Agent))
        elif class_name == 'Protocol':
            g_anno.add((uri, RDFS.subClassOf, PROV.Plan))
    #
    # Define common tissue types
  Tissues = ['epidermis', 'dermis', 'subcutaneous_tissue', 'tumor', 'scar', 'background', 'artifact']
    for tissue_name in tissues:
        uri = anno[tissue_name]
        g_anno.add((uri, RDF.type, anno.TissueRegion))
        g_anno.add((uri, RDFS.label, Literal(tissue_name.replace('_', ' ').title())))
    #
    # Annotation object properties
    anno_props = {
        'annotatesSlide': ('annotates slide', anno.SlideAnnotation, wsi.WholeSlideImage),
        'annotatesPatch': ('annotates patch', anno.PatchAnnotation, patch.Patch),
        'refersToTissue': ('refers to tissue type', anno.Annotation, anno.TissueRegion),
        'linkedToSnomed': ('linked to SNOMED CT', anno.Annotation, skin.skin),
        'hasMask': ('has annotation mask', anno.Annotation, anno.AnnotationMask),
    }
    #
    for prop_name, (label, domain, range_) in anno_props.items():
        uri = anno[prop_name]
        g_anno.add((uri, RDF.type, OWL.ObjectProperty))
        g_anno.add((uri, RDFS.label, Literal(label)))
        g_anno.add((uri, RDFS.domain, domain))
        g_anno.add((uri, RDFS.range, range_))
    #
    # PROV-based provenance properties
    # Use standard PROV vocabulary for provenance tracking
    prov_props = [
        (PROV.wasGeneratedBy, 'was generated by', anno.Annotation, anno.AnnotationSoftware),
        (anno.followedProtocol, 'followed protocol', anno.Annotation, anno.Protocol),
    ]
    #
    for prop_uri, label, domain, range_ in prov_props:
        g_anno.add((prop_uri, RDF.type, OWL.ObjectProperty))
        g_anno.add((prop_uri, RDFS.label, Literal(label)))
        g_anno.add((prop_uri, RDFS.domain, domain))
        g_anno.add((prop_uri, RDFS.range, range_))
    #
    # Annotation datatype properties
    anno_dtype_props = {
        'annotationId': ('annotation identifier', XSD.string),
        'slideId': ('slide identifier', XSD.string),
        'patchId': ('patch identifier', XSD.string),
        'snomedCode': ('SNOMED CT code', XSD.string),
        'annotationType': ('annotation type (whole/pixel/patch)', XSD.string),
        'maskPath': ('path to annotation mask file', XSD.string),
        'maskFormat': ('mask format (tif, npy, nii)', XSD.string),
        'maskValue': ('mask value', XSD.integer),
        'confidenceScore': ('annotation confidence (0-1)', XSD.float),
        'annotatedDate': ('annotation date', XSD.dateTime),
        'annotatedBy': ('annotated by person/model', XSD.string),
        'annotationSoftware': ('annotation software/tool name', XSD.string),
        'softwareVersion': ('software version', XSD.string),
        'protocolName': ('annotation protocol name', XSD.string),
        'protocolVersion': ('protocol version', XSD.string),
        'annotationParameters': ('annotation parameters', XSD.string),
    }
    
    for prop_name, (label, dtype) in anno_dtype_props.items():
        uri = anno[prop_name]
        g_anno.add((uri, RDF.type, OWL.DatatypeProperty))
        g_anno.add((uri, RDFS.label, Literal(label)))
        g_anno.add((uri, RDFS.range, dtype))
    
    # Metadata
    g_anno.add((anno.Ontology, RDF.type, OWL.Ontology))
    g_anno.add((anno.Ontology, RDFS.label, Literal("Annotation Store Ontology")))
    g_anno.add((anno.Ontology, DCTERMS.created, Literal(datetime.now().isoformat())))
    g_anno.add((anno.Ontology, DCTERMS.description, Literal(
        "Ontology for storing slide-level and patch-level annotations of tissue structures "
        "(epidermis, dermis, subcutaneous, tumor, etc.) linked to SNOMED CT codes, with PROV-based "
        "provenance tracking (annotation software, protocol, annotated date and by)"
    )))
    return g_anno

####################################################################################
# Query Helper Functions
####################################################################################
def query_slides_by_label(graph, snomed_code):
    """Query to retrieve slides with specific SNOMED CT code annotation."""
    query = f"""
    PREFIX wsi: <https://catherinechia.github.io/skinKG/wsi#>
    PREFIX skin: <https://catherinechia.github.io/skinKG/skin#>
    
    SELECT ?slide ?slideId
    WHERE {{
        ?slide wsi:hasLabel skin:{snomed_code} .
        ?slide wsi:slideId ?slideId .
    }}
    """
    return graph.query(query)

def query_patches_by_label(graph, snomed_code):
    """Query to retrieve patches with specific SNOMED CT code label."""
    query = f"""
    PREFIX patch: <https://catherinechia.github.io/skinKG/patch#>
    PREFIX skin: <https://catherinechia.github.io/skinKG/skin#>
    
    SELECT ?patch ?patchId ?coordinateX ?coordinateY
    WHERE {{
        ?patch patch:hasLabel skin:{snomed_code} .
        ?patch patch:patchId ?patchId .
        ?patch patch:coordinateX ?coordinateX .
        ?patch patch:coordinateY ?coordinateY .
    }}
    """
    return graph.query(query)

def query_features_by_encoder(graph, encoder_name):
    """Query to retrieve all features computed with specific encoder."""
    query = f"""
    PREFIX feat: <https://catherinechia.github.io/skinKG/feature#>
    
    SELECT ?feature ?featureId ?patchId ?dimension
    WHERE {{
        ?feature feat:encodedWithModel feat:{encoder_name} .
        ?feature feat:featureId ?featureId .
        ?feature feat:patchId ?patchId .
        ?feature feat:dimension ?dimension .
    }}
    """
    return graph.query(query)

def query_annotations_by_snomed(graph, snomed_code):
    """Query to retrieve all annotations linked to SNOMED CT code."""
    query = f"""
    PREFIX anno: <https://catherinechia.github.io/skinKG/annotation#>
    
    SELECT ?annotation ?annotationType ?slideId ?patchId
    WHERE {{
        ?annotation anno:linkedToSnomed ?snomed .
        ?annotation anno:snomedCode "{snomed_code}"^^xsd:string .
        ?annotation anno:annotationType ?annotationType .
        OPTIONAL {{ ?annotation anno:slideId ?slideId }}
        OPTIONAL {{ ?annotation anno:patchId ?patchId }}
    }}
    """
    return graph.query(query)

####################################################################################
# MAIN EXECUTION
####################################################################################
#def main():
    """Create and save all 6 ontologies.
    Ontology Structure:
    - uppero.ttl:  Core classes and properties (DigitalImage, Annotation, FeatureVector, etc.)
    - smo.ttl:     Skin morphology structures from SNOMED CT (tissue types, abnormalities, artifacts)
    - wsio.ttl:    Whole slide image metadata (stain, resolution, directory paths, labels)
    - po.ttl:      Image patches (ID, coordinates, labels, embedding paths)
    - fo.ttl:      Feature embeddings (encoder, resolution, patch size, overlap)
    - ao.ttl:      Annotations (slide/patch-level, tissue regions, SNOMED CT links)

    Key Use Cases (with SPARQL queries):

    1. Retrieve slides/patches with specific labels:
    - Use patch:hasLabel or wsi:hasLabel linked to skin:* SNOMED CT classes
    
    2. Identify SNOMED CT codes with annotations:
    - Query anno:linkedToSnomed to find all SNOMED codes with annotations
    
    3. Identify SNOMED CT codes with patch features:
    - Query feat:extractedFromPatch and patch:hasLabel to link features to tissue types

    Integration Points:
    - Skin morphology references SNOMED CT URIs (http://purl.bioontology.org/ontology/SNOMEDCT/*)
    - Patches link to parent slides via extractedFromSlide property
    - Features link to patches via extractedFromPatch property
    - Annotations link to SNOMED CT codes and tissue regions

    File Format: Turtle (TTL) - W3C RDF standard
    - Human readable
    - Support for namespaces and prefixes
    - Queryable via SPARQL

    """

# 0. Create Shared Upper Ontology
print("\n[0/6] Creating Shared Upper Ontology (uppero.ttl)...")
g_upper = create_upper_ontology()
g_upper.serialize(destination=output_onto_upper_ttl, format='turtle', encoding='utf-8')
print(f"Saved: {output_onto_upper_ttl}")
print(f"Triples: {len(g_upper)}")
    
# 1. Create Skin Morphology Ontology
print("\n[1/6] Creating Skin Morphology Ontology (smo.ttl)...")
g_skin = create_skin_morphology_ontology(df_class)
g_skin.serialize(destination=output_onto_skin_ttl, format='turtle', encoding='utf-8')
print(f"Saved: {output_onto_skin_ttl}")
print(f"Triples: {len(g_skin)}")
print(f"SNOMED CT Classes: {len(df_class)}")
    
# 2. Create Whole Slide Image Ontology
print("\n[2/6] Creating Whole Slide Image Ontology (wsio.ttl)...")
g_wsi = create_wsi_ontology()
g_wsi.serialize(destination=output_onto_wsi_ttl, format='turtle', encoding='utf-8')
print(f"Saved: {output_onto_wsi_ttl}")
print(f"Triples: {len(g_wsi)}")

# 3. Create Patch Ontology
print("\n[3/6] Creating Patch Ontology (po.ttl)...")
g_patch = create_patch_ontology()
g_patch.serialize(destination=output_onto_patch_ttl, format='turtle', encoding='utf-8')
print(f"Saved: {output_onto_patch_ttl}")
print(f"Triples: {len(g_patch)}")

# 4. Create Feature Store Ontology
print("\n[4/6] Creating Feature Store Ontology (fo.ttl)...")
g_feat = create_feature_ontology()
g_feat.serialize(destination=output_onto_feat_ttl, format='turtle', encoding='utf-8')
print(f"Saved: {output_onto_feat_ttl}")
print(f"Triples: {len(g_feat)}")
    
# 5. Create Annotation Store Ontology
print("\n[5/6] Creating Annotation Store Ontology (ao.ttl)...")
g_anno = create_annotation_ontology()
g_anno.serialize(destination=output_onto_anno_ttl, format='turtle', encoding='utf-8')
print(f"Saved: {output_onto_anno_ttl}")
print(f"Triples: {len(g_anno)}")
    

# if __name__ == "__main__":
#     main()  