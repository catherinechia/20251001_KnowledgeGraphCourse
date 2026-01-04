#!/bin/bash
#SBATCH --ntasks=1
#SBATCH --qos=high
#SBATCH --job-name="mcscc_ts"
#SBATCH --gpus-per-task=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=7-00:00:00
#SBATCH --no-container-entrypoint
#SBATCH --container-mounts=/data/temporary:/data/temporary,/data/pa_cpgarchive:/data/pa_cpgarchive
#SBATCH --container-image="dodrio1.umcn.nl#uokbaseimage/diag:tf2.5-pt1.9-v1"
#SBATCH --output=/data/temporary/catherine/P8/logs/TS_%x-%j.out
##SBATCH --error=/data/temporary/catherine/P8/logs/TS_%x-%j.error.out
#SBATCH --exclude=dlc-nidoking,dlc-zapdos
#SBATCH --requeue

###############################################################################################################
# Global variables
model_path="/data/temporary/johnmelle/playground/tissue_seg/logging/playground_soft-cloud-137_best_model.pt"
rm -r /home/user/source/pathology-common /home/user/source/pathology-fast-inference
cp -r /data/temporary/johnmelle/playground/code/pathology-common-rework-121021 /home/user/source/pathology-common
cp -r /data/temporary/johnmelle/playground/code/pathology-fast-inference-121021/ /home/user/source/pathology-fast-inference

search_dir=/home/user/source/pathology-common
for entry in "$search_dir"/*
do
  echo "$entry"
done

pip3 install git+https://github.com/qubvel/segmentation_models.pytorch@v0.3.2
pip3 install albumentations torchinfo

export PYTHONPATH="${PYTHONPATH}:/home/user/source/pathology-fast-inference:/home/user/source/pathology-common:/home/user/source/diag-models"


###############################################################################################################
# CSCC
#input_wsi_path="/data/pa_cpgarchive/archives/skin/cscc/biopsies/data_raw/images_raw/*.mrxs"
#input_wsi_path="/data/pa_cpgarchive/users/Catherine/P8/data/images/processed/removed_metadata/mcscc4/*.ndpi"
# input_wsi_path="/data/temporary/catherine/P8/data/processed/removed_metadata/*.ndpi"
# output_wsi_path="/data/temporary/catherine/P8/data/processed/tissue_masks_2_1/{image}.tif"
input_wsi_path="/data/pa_cpgarchive/users/Catherine/P10/data/processed/chia/images/*.tif"
output_wsi_path="/data/temporary/catherine/P10/data/processed/tissue_masks_2_1_chia/{image}.tif"

# Creating Tissue background masks # 
/usr/local/bin/python3 /home/user/source/pathology-fast-inference/scripts/applynetwork_multiproc.py \
    --input_wsi_path="${input_wsi_path}" \
    --output_wsi_path="${output_wsi_path}" \
    --model_path="${model_path}" \
    --read_spacing=2.0 \
    --write_spacing=2.0 \
    --tile_size=512 \
    --readers=5 \
    --writers=5 \
    --batch_size=70 \
    --gpu_count=1 \
    --axes_order='cwh' \
    --custom_processor="torch_processor" \
    --reconstruction_information="[[0,0,0,0],[1,1],[100,100,100,100]]" \
    --quantize \
    --work_directory="/home/user/work"

# Creating Tissue background masks
echo "Tissue segmentation done!"
###############################################################################################################

# ###############################################################################################################
# # Deepderma OOD
# input_wsi_path="/data/pa_cpgarchive/archives/skin/cscc/biopsies/data_raw/images_raw/*.mrxs"
# output_wsi_path="/data/temporary/skin/tissue_masks_2_1/{image}.tif"

# # Creating Tissue background masks # 
# /usr/local/bin/python3 /home/user/source/pathology-fast-inference/scripts/applynetwork_multiproc.py \
#     --input_wsi_path="${input_wsi_path}" \
#     --output_wsi_path="${output_wsi_path}" \
#     --model_path="${model_path}" \
#     --read_spacing=4.0 \
#     --write_spacing=4.0 \
#     --tile_size=512 \
#     --readers=5 \
#     --writers=5 \
#     --batch_size=70 \
#     --gpu_count=1 \
#     --axes_order='cwh' \
#     --custom_processor="torch_processor" \
#     --reconstruction_information="[[0,0,0,0],[1,1],[100,100,100,100]]" \
#     --quantize \
#     --work_directory="/home/user/work" \
# 	--overwrite

# # Creating Tissue background masks
# echo "CSCC tissue segmentation done!"
# ###############################################################################################################