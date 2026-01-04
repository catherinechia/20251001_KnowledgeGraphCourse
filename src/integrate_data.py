#!/usr/bin/env python3
"""
Practical integration example: Load ontologies and populate with real data.

This script demonstrates how to:
1. Load ontologies
2. Parse your actual datasets
3. Create RDF instances
4. Query the knowledge graph
5. Export results
"""

import numpy as np
import pandas as pd
from pathlib import Path
from tqdm import tqdm
from rdflib import Graph, Namespace, URIRef, Literal, RDF
from rdflib.namespace import XSD
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

####################################################################################
# Configuration
####################################################################################

# Path configuration (adjust to your data locations)
DATA_DIR = Path("/path/to/histogenomics")
SLIDES_DIR = DATA_DIR / "H&E_images"
MASKS_DIR = DATA_DIR / "tissue_masks"
ANNOTATIONS_DIR = DATA_DIR / "subtissue_annotations"
PATCHES_COORDS_DIR = DATA_DIR / "patch_coordinates"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"

ONTOLOGY_DIR = Path("data")
OUTPUT_FILE = ONTOLOGY_DIR / "populated_kg.ttl"

# Namespaces
wsi_ns = Namespace("http://example.org/ontology/wsi#")
patch_ns = Namespace("http://example.org/ontology/patch#")
feat_ns = Namespace("http://example.org/ontology/feature#")
anno_ns = Namespace("http://example.org/ontology/annotation#")
skin_ns = Namespace("http://example.org/ontology/skin#")
inst_ns = Namespace("http://example.org/instance/")

####################################################################################
# Helpers
####################################################################################

def load_ontologies(ontology_dir: Path) -> Graph:
    """Load all ontologies into single graph."""
    logger.info("Loading ontologies...")
    g = Graph()
    
    ontology_files = ["uppero.ttl", "smo.ttl", "wsio.ttl", "po.ttl", "fo.ttl", "ao.ttl"]
    
    for onto_file in ontology_files:
        path = ontology_dir / onto_file
        if path.exists():
            g.parse(path, format="turtle")
            logger.info(f"  Loaded {onto_file}")
        else:
            logger.warning(f"  Missing {path}")
    
    return g

def get_image_metadata(image_path: Path) -> dict:
    """Extract metadata from image (simplified example)."""
    try:
        import tifffile
        with tifffile.TiffFile(image_path) as tif:
            img = tif.asarray()
            # Get physical size from metadata if available
            # For now, use default resolution
            metadata = {
                'width': img.shape[1],
                'height': img.shape[0],
                'pixel_width': 0.25,  # μm/pixel - adjust based on your acquisition
                'pixel_height': 0.25,
            }
            return metadata
    except Exception as e:
        logger.warning(f"Could not read {image_path}: {e}")
        return None

####################################################################################
# Main Integration
####################################################################################

def populate_knowledge_graph():
    """
    Populate knowledge graph from your actual datasets.
    """
    logger.info("Starting knowledge graph population...")
    
    # Load ontologies
    g = load_ontologies(ONTOLOGY_DIR)
    initial_size = len(g)
    logger.info(f"Ontologies loaded: {initial_size} triples")
    
    # Get list of slide files
    slide_files = sorted(SLIDES_DIR.glob("*.tif"))
    logger.info(f"Found {len(slide_files)} slides")
    
    # Track added instances
    slides_added = 0
    patches_added = 0
    features_added = 0
    annotations_added = 0
    
    # ==========================================
    # 1. Add Slide Instances
    # ==========================================
    logger.info("\n[1/3] Processing slides...")
    
    for slide_path in tqdm(slide_files[:10], desc="Slides"):  # Limit to first 10 for testing
        slide_id = slide_path.stem  # e.g., "SLIDE_001"
        
        # Get metadata
        metadata = get_image_metadata(slide_path)
        if not metadata:
            continue
        
        # Create slide instance
        slide_uri = inst_ns[f"slide_{slide_id}"]
        
        g.add((slide_uri, RDF.type, wsi_ns.WholeSlideImage))
        g.add((slide_uri, wsi_ns.slideId, Literal(slide_id)))
        g.add((slide_uri, wsi_ns.filePath, Literal(str(slide_path.absolute()))))
        g.add((slide_uri, wsi_ns.fileFormat, Literal("tif")))
        g.add((slide_uri, wsi_ns.pixelWidth, Literal(metadata['pixel_width'], datatype=XSD.float)))
        g.add((slide_uri, wsi_ns.pixelHeight, Literal(metadata['pixel_height'], datatype=XSD.float)))
        g.add((slide_uri, wsi_ns.imageWidth, Literal(metadata['width'], datatype=XSD.integer)))
        g.add((slide_uri, wsi_ns.imageHeight, Literal(metadata['height'], datatype=XSD.integer)))
        g.add((slide_uri, wsi_ns.scanDate, Literal(datetime.now().isoformat())))
        
        # TODO: Add label from your metadata (e.g., diagnosis)
        # g.add((slide_uri, wsi_ns.hasLabel, skin_ns.squamous_cell_carcinoma))
        
        slides_added += 1
        
        # ==========================================
        # 2. Add Patch Instances
        # ==========================================
        
        # Load patch coordinates for this slide
        coords_file = PATCHES_COORDS_DIR / f"{slide_id}.npy"
        if coords_file.exists():
            coordinates = np.load(coords_file)  # Shape: (n_patches, 2)
            
            for patch_idx, (x, y) in enumerate(coordinates):
                patch_id = f"{slide_id}_P{patch_idx:05d}"
                patch_uri = inst_ns[f"patch_{patch_id}"]
                
                g.add((patch_uri, RDF.type, patch_ns.Patch))
                g.add((patch_uri, patch_ns.patchId, Literal(patch_id)))
                g.add((patch_uri, patch_ns.imageId, Literal(slide_id)))
                g.add((patch_uri, patch_ns.coordinateX, Literal(int(x), datatype=XSD.integer)))
                g.add((patch_uri, patch_ns.coordinateY, Literal(int(y), datatype=XSD.integer)))
                g.add((patch_uri, patch_ns.patchWidth, Literal(256, datatype=XSD.integer)))
                g.add((patch_uri, patch_ns.patchHeight, Literal(256, datatype=XSD.integer)))
                g.add((patch_uri, patch_ns.pixelWidth, Literal(metadata['pixel_width'], datatype=XSD.float)))
                g.add((patch_uri, patch_ns.extractedFromSlide, slide_uri))
                g.add((patch_uri, patch_ns.createdDate, Literal(datetime.now().isoformat())))
                
                patches_added += 1
                
                # ==========================================
                # 3. Add Feature Instances
                # ==========================================
                
                # Add features for each encoder
                for encoder in ["UNI", "Virchow2"]:
                    embedding_file = EMBEDDINGS_DIR / encoder / f"{slide_id}_{encoder}.npy"
                    
                    if embedding_file.exists():
                        embeddings = np.load(embedding_file)  # Shape: (n_patches, dim)
                        
                        if patch_idx < len(embeddings):
                            feature_id = f"{patch_id}_{encoder}"
                            feature_uri = inst_ns[f"feature_{feature_id}"]
                            
                            g.add((feature_uri, RDF.type, feat_ns.FeatureVector))
                            g.add((feature_uri, feat_ns.featureId, Literal(feature_id)))
                            g.add((feature_uri, feat_ns.patchId, Literal(patch_id)))
                            g.add((feature_uri, feat_ns.encoder, Literal(encoder)))
                            g.add((feature_uri, feat_ns.dimension, 
                                   Literal(embeddings.shape[1], datatype=XSD.integer)))
                            g.add((feature_uri, feat_ns.resolution, 
                                   Literal(metadata['pixel_width'], datatype=XSD.float)))
                            g.add((feature_uri, feat_ns.patchSize, 
                                   Literal(256, datatype=XSD.integer)))
                            g.add((feature_uri, feat_ns.patchOverlap, 
                                   Literal(0, datatype=XSD.integer)))
                            g.add((feature_uri, feat_ns.embeddingPath, 
                                   Literal(str(embedding_file.absolute()))))
                            g.add((feature_uri, feat_ns.embeddingFormat, Literal("npy")))
                            g.add((feature_uri, feat_ns.generatedDate, 
                                   Literal(datetime.now().isoformat())))
                            g.add((feature_uri, feat_ns.extractedFromPatch, patch_uri))
                            g.add((feature_uri, feat_ns.encodedWithModel, feat_ns[encoder]))
                            
                            features_added += 1
        
        # ==========================================
        # 4. Add Annotation Instances
        # ==========================================
        
        # Load annotation mask for this slide
        mask_file = ANNOTATIONS_DIR / f"{slide_id}_annotation.tif"
        if mask_file.exists():
            annotation_id = f"ANN_{slide_id}"
            annotation_uri = inst_ns[f"annotation_{annotation_id}"]
            
            g.add((annotation_uri, RDF.type, anno_ns.SlideAnnotation))
            g.add((annotation_uri, anno_ns.annotationId, Literal(annotation_id)))
            g.add((annotation_uri, anno_ns.slideId, Literal(slide_id)))
            g.add((annotation_uri, anno_ns.annotationType, Literal("pixel")))
            g.add((annotation_uri, anno_ns.maskPath, Literal(str(mask_file.absolute()))))
            g.add((annotation_uri, anno_ns.maskFormat, Literal("tif")))
            g.add((annotation_uri, anno_ns.annotatedDate, Literal(datetime.now().isoformat())))
            g.add((annotation_uri, anno_ns.annotatedBy, Literal("pathology_expert")))
            
            # TODO: Link to actual SNOMED CT codes from your annotations
            # g.add((annotation_uri, anno_ns.linkedToSnomed, skin_ns.epidermis))
            
            annotations_added += 1
    
    # Log summary
    logger.info(f"\n{'='*60}")
    logger.info("POPULATION SUMMARY")
    logger.info(f"{'='*60}")
    logger.info(f"Slides added:       {slides_added}")
    logger.info(f"Patches added:      {patches_added}")
    logger.info(f"Features added:     {features_added}")
    logger.info(f"Annotations added:  {annotations_added}")
    logger.info(f"Total triples:      {len(g)} (was {initial_size})")
    
    # Save populated graph
    logger.info(f"\nSaving populated knowledge graph to {OUTPUT_FILE}...")
    g.serialize(destination=OUTPUT_FILE, format='turtle', encoding='utf-8')
    logger.info("✓ Saved")
    
    return g

####################################################################################
# Query Examples
####################################################################################

def run_queries(graph: Graph):
    """Run example queries on populated knowledge graph."""
    
    logger.info(f"\n{'='*60}")
    logger.info("EXAMPLE QUERIES")
    logger.info(f"{'='*60}\n")
    
    # Query 1: Count slides
    logger.info("Query 1: Total slides")
    result = graph.query("""
        PREFIX wsi: <http://example.org/ontology/wsi#>
        SELECT (COUNT(DISTINCT ?slide) as ?count)
        WHERE {
            ?slide a wsi:WholeSlideImage .
        }
    """)
    for row in result:
        logger.info(f"  Total slides: {row[0]}")
    
    # Query 2: Count patches
    logger.info("\nQuery 2: Total patches")
    result = graph.query("""
        PREFIX patch: <http://example.org/ontology/patch#>
        SELECT (COUNT(DISTINCT ?patch) as ?count)
        WHERE {
            ?patch a patch:Patch .
        }
    """)
    for row in result:
        logger.info(f"  Total patches: {row[0]}")
    
    # Query 3: Features per encoder
    logger.info("\nQuery 3: Features per encoder")
    result = graph.query("""
        PREFIX feat: <http://example.org/ontology/feature#>
        SELECT ?encoder (COUNT(DISTINCT ?feature) as ?count)
        WHERE {
            ?feature a feat:FeatureVector ;
                     feat:encoder ?encoder .
        }
        GROUP BY ?encoder
        ORDER BY DESC(?count)
    """)
    for row in result:
        logger.info(f"  {row[0]}: {row[1]} features")
    
    # Query 4: Patches per slide
    logger.info("\nQuery 4: Patches per slide (top 5)")
    result = graph.query("""
        PREFIX wsi: <http://example.org/ontology/wsi#>
        PREFIX patch: <http://example.org/ontology/patch#>
        SELECT ?slideId (COUNT(?patch) as ?count)
        WHERE {
            ?slide a wsi:WholeSlideImage ;
                   wsi:slideId ?slideId .
            ?patch patch:extractedFromSlide ?slide .
        }
        GROUP BY ?slideId
        ORDER BY DESC(?count)
        LIMIT 5
    """)
    for row in result:
        logger.info(f"  {row[0]}: {row[1]} patches")

####################################################################################
# Main
####################################################################################

if __name__ == "__main__":
    try:
        # Populate knowledge graph
        kg = populate_knowledge_graph()
        
        # Run example queries
        run_queries(kg)
        
        logger.info(f"\n{'='*60}")
        logger.info("SUCCESS!")
        logger.info(f"{'='*60}")
        logger.info(f"Knowledge graph saved to: {OUTPUT_FILE}")
        logger.info("\nNext steps:")
        logger.info("1. Verify the output TTL file")
        logger.info("2. Open in Protégé for visualization")
        logger.info("3. Run SPARQL queries in your application")
        logger.info("4. Integrate with your analysis pipeline")
        
    except Exception as e:
        logger.error(f"ERROR: {e}", exc_info=True)
        raise
