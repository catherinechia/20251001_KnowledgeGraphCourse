# Libraries
import os
import pandas as pd


dir_wsi = "/data/pa_cpgarchive/users/Catherine/P10/data/processed/chia/images/"
dir_tissue_masks = "/data/pa_cpgarchive/users/Catherine/P10/data/processed/chia/tissue_masks_1_0_chia/"
#output_csv = "/data/pa_cpgarchive/users/Catherine/P10/doc/20260102003_preproc_slide2vec_processlist_chia.csv"
output_csv = "/data/temporary/catherine/P10/doc/20260102003_preproc_slide2vec_processlist_chia.csv"

# Get list of filenames in dir_wsi
wsi_filenames = [f for f in os.listdir(dir_wsi) if os.path.isfile(os.path.join(dir_wsi, f))]

# Create processlist dataframe: case, wsi_path, mask_path
processlist = []
for filename in wsi_filenames:
    case_id = os.path.splitext(filename)[0]
    wsi_path = os.path.join(dir_wsi, filename)
    mask_path = os.path.join(dir_tissue_masks, f"{case_id}.tif")
    processlist.append({
        "case_id": case_id,
        "wsi_path": wsi_path,
        "mask_path": mask_path
    })

df_processlist = pd.DataFrame(processlist)
# Save to CSV

df_processlist.to_csv(output_csv, index=False)