#!/usr/bin/env python3
"""
Utility functions for populating and querying histopathology ontologies.

This module provides helpers for:
1. Creating RDF instances from data
2. Executing SPARQL queries
3. Exporting results for analysis
"""

from rdflib import Graph, Namespace, URIRef, Literal, RDF
from rdflib.namespace import XSD
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List, Tuple, Optional

####################################################################################
# Ontology Loading
####################################################################################

def load_ontologies(ontology_dir: str) -> Graph:
    """Load all 6 ontologies into a single graph."""
    g = Graph()
    
    ontology_files = [
        "uppero.ttl",
        "smo.ttl",
        "wsio.ttl",
        "po.ttl",
        "fo.ttl",
        "ao.ttl"
    ]
    
    for onto_file in ontology_files:
        path = Path(ontology_dir) / onto_file
        if path.exists():
            print(f"Loading {onto_file}...")
            g.parse(path, format="turtle")
        else:
            print(f"Warning: {path} not found")
    
    return g

####################################################################################
# Instance Creation Helpers
####################################################################################

class HistologyDataPopulator:
    """Create RDF instances from histology data."""
    
    def __init__(self, graph: Graph):
        self.g = graph
        self.wsi = Namespace("http://example.org/ontology/wsi#")
        self.patch = Namespace("http://example.org/ontology/patch#")
        self.feat = Namespace("http://example.org/ontology/feature#")
        self.anno = Namespace("http://example.org/ontology/annotation#")
        self.skin = Namespace("http://example.org/ontology/skin#")
        self.inst = Namespace("http://example.org/instance/")
    
    def add_wsi_instance(self, slide_id: str, file_path: str, pixel_width: float,
                         pixel_height: float, img_width: int, img_height: int,
                         stain: str = "H&E", snomed_class: Optional[str] = None) -> URIRef:
        """Create a whole slide image instance."""
        slide_uri = self.inst[f"slide_{slide_id}"]
        
        self.g.add((slide_uri, RDF.type, self.wsi.WholeSlideImage))
        self.g.add((slide_uri, self.wsi.slideId, Literal(slide_id)))
        self.g.add((slide_uri, self.wsi.filePath, Literal(file_path)))
        self.g.add((slide_uri, self.wsi.fileFormat, Literal("tif")))
        self.g.add((slide_uri, self.wsi.pixelWidth, Literal(pixel_width, datatype=XSD.float)))
        self.g.add((slide_uri, self.wsi.pixelHeight, Literal(pixel_height, datatype=XSD.float)))
        self.g.add((slide_uri, self.wsi.imageWidth, Literal(img_width, datatype=XSD.integer)))
        self.g.add((slide_uri, self.wsi.imageHeight, Literal(img_height, datatype=XSD.integer)))
        self.g.add((slide_uri, self.wsi.scanDate, Literal(datetime.now().isoformat())))
        
        if snomed_class:
            self.g.add((slide_uri, self.wsi.hasLabel, self.skin[snomed_class]))
        
        return slide_uri
    
    def add_patch_instance(self, patch_id: str, image_id: str, coord_x: int, coord_y: int,
                           patch_width: int, patch_height: int, pixel_width: float,
                           slide_uri: URIRef, snomed_class: Optional[str] = None,
                           embedding_dir: Optional[str] = None) -> URIRef:
        """Create a patch instance."""
        patch_uri = self.inst[f"patch_{patch_id}"]
        
        self.g.add((patch_uri, RDF.type, self.patch.Patch))
        self.g.add((patch_uri, self.patch.patchId, Literal(patch_id)))
        self.g.add((patch_uri, self.patch.imageId, Literal(image_id)))
        self.g.add((patch_uri, self.patch.coordinateX, Literal(coord_x, datatype=XSD.integer)))
        self.g.add((patch_uri, self.patch.coordinateY, Literal(coord_y, datatype=XSD.integer)))
        self.g.add((patch_uri, self.patch.patchWidth, Literal(patch_width, datatype=XSD.integer)))
        self.g.add((patch_uri, self.patch.patchHeight, Literal(patch_height, datatype=XSD.integer)))
        self.g.add((patch_uri, self.patch.pixelWidth, Literal(pixel_width, datatype=XSD.float)))
        self.g.add((patch_uri, self.patch.extractedFromSlide, slide_uri))
        self.g.add((patch_uri, self.patch.createdDate, Literal(datetime.now().isoformat())))
        
        if snomed_class:
            self.g.add((patch_uri, self.patch.hasLabel, self.skin[snomed_class]))
        
        if embedding_dir:
            self.g.add((patch_uri, self.patch.embeddingPath, Literal(embedding_dir)))
        
        return patch_uri
    
    def add_feature_instance(self, feature_id: str, patch_id: str, encoder: str,
                            dimension: int, resolution: float, patch_size: int,
                            overlap: int, embedding_path: str, patch_uri: URIRef) -> URIRef:
        """Create a feature vector instance."""
        feat_uri = self.inst[f"feature_{feature_id}"]
        
        self.g.add((feat_uri, RDF.type, self.feat.FeatureVector))
        self.g.add((feat_uri, self.feat.featureId, Literal(feature_id)))
        self.g.add((feat_uri, self.feat.patchId, Literal(patch_id)))
        self.g.add((feat_uri, self.feat.encoder, Literal(encoder)))
        self.g.add((feat_uri, self.feat.dimension, Literal(dimension, datatype=XSD.integer)))
        self.g.add((feat_uri, self.feat.resolution, Literal(resolution, datatype=XSD.float)))
        self.g.add((feat_uri, self.feat.patchSize, Literal(patch_size, datatype=XSD.integer)))
        self.g.add((feat_uri, self.feat.patchOverlap, Literal(overlap, datatype=XSD.integer)))
        self.g.add((feat_uri, self.feat.embeddingPath, Literal(embedding_path)))
        self.g.add((feat_uri, self.feat.embeddingFormat, Literal("npy")))
        self.g.add((feat_uri, self.feat.generatedDate, Literal(datetime.now().isoformat())))
        self.g.add((feat_uri, self.feat.extractedFromPatch, patch_uri))
        self.g.add((feat_uri, self.feat.encodedWithModel, self.feat[encoder]))
        
        return feat_uri
    
    def add_annotation_instance(self, annotation_id: str, slide_id: str, snomed_code: str,
                               mask_path: str, mask_format: str = "tif",
                               patch_id: Optional[str] = None,
                               annotated_by: str = "manual") -> URIRef:
        """Create an annotation instance."""
        anno_uri = self.inst[f"annotation_{annotation_id}"]
        
        anno_type = "pixel" if patch_id is None else "patch"
        
        self.g.add((anno_uri, RDF.type, self.anno.Annotation))
        self.g.add((anno_uri, self.anno.annotationId, Literal(annotation_id)))
        self.g.add((anno_uri, self.anno.slideId, Literal(slide_id)))
        self.g.add((anno_uri, self.anno.snomedCode, Literal(snomed_code)))
        self.g.add((anno_uri, self.anno.annotationType, Literal(anno_type)))
        self.g.add((anno_uri, self.anno.maskPath, Literal(mask_path)))
        self.g.add((anno_uri, self.anno.maskFormat, Literal(mask_format)))
        self.g.add((anno_uri, self.anno.annotatedDate, Literal(datetime.now().isoformat())))
        self.g.add((anno_uri, self.anno.annotatedBy, Literal(annotated_by)))
        
        if patch_id:
            self.g.add((anno_uri, self.anno.patchId, Literal(patch_id)))
        
        return anno_uri

####################################################################################
# Query Helpers
####################################################################################

def query_slides_by_label(graph: Graph, snomed_class: str) -> pd.DataFrame:
    """
    Retrieve all slides with specific SNOMED CT label.
    
    Args:
        graph: RDF graph with ontologies and data
        snomed_class: SNOMED CT class name (e.g., 'acanthosis')
    
    Returns:
        DataFrame with columns: slide_uri, slideId, filePath
    """
    query = f"""
    PREFIX wsi: <http://example.org/ontology/wsi#>
    PREFIX skin: <http://example.org/ontology/skin#>
    
    SELECT ?slide ?slideId ?filePath
    WHERE {{
        ?slide wsi:hasLabel skin:{snomed_class} ;
               wsi:slideId ?slideId ;
               wsi:filePath ?filePath .
    }}
    """
    
    results = graph.query(query)
    return pd.DataFrame(
        [(str(r[0]), str(r[1]), str(r[2])) for r in results],
        columns=['slide_uri', 'slideId', 'filePath']
    )

def query_patches_by_label(graph: Graph, snomed_class: str) -> pd.DataFrame:
    """
    Retrieve all patches with specific SNOMED CT label.
    
    Args:
        graph: RDF graph
        snomed_class: SNOMED CT class name
    
    Returns:
        DataFrame with patch metadata
    """
    query = f"""
    PREFIX patch: <http://example.org/ontology/patch#>
    PREFIX skin: <http://example.org/ontology/skin#>
    
    SELECT ?patch ?patchId ?imageId ?coordinateX ?coordinateY ?patchWidth ?patchHeight
    WHERE {{
        ?patch patch:hasLabel skin:{snomed_class} ;
               patch:patchId ?patchId ;
               patch:imageId ?imageId ;
               patch:coordinateX ?coordinateX ;
               patch:coordinateY ?coordinateY ;
               patch:patchWidth ?patchWidth ;
               patch:patchHeight ?patchHeight .
    }}
    ORDER BY ?imageId ?coordinateX ?coordinateY
    """
    
    results = graph.query(query)
    return pd.DataFrame(
        [(str(r[0]), str(r[1]), str(r[2]), int(r[3]), int(r[4]), int(r[5]), int(r[6]))
         for r in results],
        columns=['patch_uri', 'patchId', 'imageId', 'coordinateX', 'coordinateY',
                 'patchWidth', 'patchHeight']
    )

def query_snomed_codes_with_annotations(graph: Graph) -> pd.DataFrame:
    """Get all SNOMED CT codes that have annotations."""
    query = """
    PREFIX anno: <http://example.org/ontology/annotation#>
    
    SELECT DISTINCT ?snomedCode (COUNT(?annotation) as ?count)
    WHERE {
        ?annotation anno:snomedCode ?snomedCode .
    }
    GROUP BY ?snomedCode
    ORDER BY DESC(?count)
    """
    
    results = graph.query(query)
    return pd.DataFrame(
        [(str(r[0]), int(r[1])) for r in results],
        columns=['snomedCode', 'annotationCount']
    )

def query_snomed_codes_with_features(graph: Graph, encoder: Optional[str] = None) -> pd.DataFrame:
    """
    Get all SNOMED CT codes with patch features.
    
    Args:
        graph: RDF graph
        encoder: Optional encoder name to filter (e.g., 'UNI', 'Virchow2')
    
    Returns:
        DataFrame with SNOMED codes and feature counts
    """
    if encoder:
        query = f"""
        PREFIX feat: <http://example.org/ontology/feature#>
        PREFIX patch: <http://example.org/ontology/patch#>
        
        SELECT DISTINCT ?tissue (COUNT(DISTINCT ?feature) as ?featureCount)
        WHERE {{
            ?feature feat:encodedWithModel feat:{encoder} ;
                     feat:extractedFromPatch ?p .
            ?p patch:hasLabel ?tissue .
        }}
        GROUP BY ?tissue
        ORDER BY DESC(?featureCount)
        """
    else:
        query = """
        PREFIX feat: <http://example.org/ontology/feature#>
        PREFIX patch: <http://example.org/ontology/patch#>
        
        SELECT DISTINCT ?tissue (COUNT(DISTINCT ?feature) as ?featureCount)
        WHERE {
            ?feature feat:extractedFromPatch ?p .
            ?p patch:hasLabel ?tissue .
        }
        GROUP BY ?tissue
        ORDER BY DESC(?featureCount)
        """
    
    results = graph.query(query)
    return pd.DataFrame(
        [(str(r[0]), int(r[1])) for r in results],
        columns=['tissue_uri', 'featureCount']
    )

def query_features_by_encoder(graph: Graph, encoder: str) -> pd.DataFrame:
    """Get all features computed with specific encoder."""
    query = f"""
    PREFIX feat: <http://example.org/ontology/feature#>
    
    SELECT ?feature ?featureId ?patchId ?dimension ?resolution ?patchSize
    WHERE {{
        ?feature feat:encodedWithModel feat:{encoder} ;
                 feat:featureId ?featureId ;
                 feat:patchId ?patchId ;
                 feat:dimension ?dimension ;
                 feat:resolution ?resolution ;
                 feat:patchSize ?patchSize .
    }}
    ORDER BY ?patchId
    """
    
    results = graph.query(query)
    return pd.DataFrame(
        [(str(r[0]), str(r[1]), str(r[2]), int(r[3]), float(r[4]), int(r[5]))
         for r in results],
        columns=['feature_uri', 'featureId', 'patchId', 'dimension', 'resolution', 'patchSize']
    )

def query_slide_patches_with_features(graph: Graph, slide_id: str, encoder: str) -> pd.DataFrame:
    """Get all patches from a slide with their features."""
    query = f"""
    PREFIX wsi: <http://example.org/ontology/wsi#>
    PREFIX patch: <http://example.org/ontology/patch#>
    PREFIX feat: <http://example.org/ontology/feature#>
    
    SELECT ?patchId ?coordinateX ?coordinateY ?featureId ?dimension
    WHERE {{
        ?slide wsi:slideId "{slide_id}" ;
               a wsi:WholeSlideImage .
        ?p patch:extractedFromSlide ?slide ;
           patch:patchId ?patchId ;
           patch:coordinateX ?coordinateX ;
           patch:coordinateY ?coordinateY .
        ?feature feat:encodedWithModel feat:{encoder} ;
                 feat:featureId ?featureId ;
                 feat:dimension ?dimension ;
                 feat:extractedFromPatch ?p .
    }}
    ORDER BY ?coordinateX ?coordinateY
    """
    
    results = graph.query(query)
    return pd.DataFrame(
        [(str(r[0]), int(r[1]), int(r[2]), str(r[3]), int(r[4]))
         for r in results],
        columns=['patchId', 'coordinateX', 'coordinateY', 'featureId', 'dimension']
    )

####################################################################################
# Example Usage
####################################################################################

if __name__ == "__main__":
    # Load ontologies
    print("Loading ontologies...")
    g = load_ontologies("data")
    
    # Example: Create instances (uncomment to use)
    """
    populator = HistologyDataPopulator(g)
    
    # Add a slide
    slide_uri = populator.add_wsi_instance(
        slide_id="SLIDE_001",
        file_path="/data/slides/SLIDE_001.tif",
        pixel_width=0.25,
        pixel_height=0.25,
        img_width=10000,
        img_height=10000,
        snomed_class="acanthosis"
    )
    
    # Add patches
    patch_uri = populator.add_patch_instance(
        patch_id="P_001_0000",
        image_id="SLIDE_001",
        coord_x=0,
        coord_y=0,
        patch_width=256,
        patch_height=256,
        pixel_width=0.25,
        slide_uri=slide_uri,
        snomed_class="acanthosis"
    )
    
    # Add features
    populator.add_feature_instance(
        feature_id="F_001_0000_UNI",
        patch_id="P_001_0000",
        encoder="UNI",
        dimension=1024,
        resolution=0.25,
        patch_size=256,
        overlap=0,
        embedding_path="/embeddings/UNI/uni_001.npy",
        patch_uri=patch_uri
    )
    
    # Save updated graph
    g.serialize(destination="data/populated.ttl", format="turtle")
    print("Saved populated ontology")
    """
    
    # Example queries
    print("\nQuerying ontologies...")
    
    # Query 1: Slides with acanthosis
    df_slides = query_slides_by_label(g, "acanthosis")
    print(f"\nSlides with acanthosis:\n{df_slides}")
    
    # Query 2: SNOMED codes with annotations
    df_snomed_anno = query_snomed_codes_with_annotations(g)
    print(f"\nSNOMED CT codes with annotations:\n{df_snomed_anno}")
    
    # Query 3: SNOMED codes with features
    df_snomed_feat = query_snomed_codes_with_features(g, encoder="UNI")
    print(f"\nSNOMED CT codes with UNI features:\n{df_snomed_feat}")
    
    print("\nQueries complete!")
