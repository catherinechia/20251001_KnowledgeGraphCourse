#!/bin/bash
#SBATCH --ntasks=1
#SBATCH --qos=low
#SBATCH --job-name="mcscc_conv"
#SBATCH --cpus-per-task=4
#SBATCH --mem=10G
#SBATCH --time=8:00:00
#SBATCH --container-mounts=/data/temporary:/data/temporary
#SBATCH --container-image="dodrio1.umcn.nl#uokbaseimage/diag:latest"
#SBATCH --output=/data/temporary/catherine/P8/logs/TSCV_%x-%j.out
#SBATCH --error=/data/temporary/catherine/P8/logs/TSCV_%x-%j.error.out
#SBATCH --exclude=dlc-nidoking,dlc-zapdos
##SBATCH --nodelist=dlc-arceus

cd /home/user
export PYTHONPATH="/home/user/source/pathology-common:${PYTHONPATH}"
export PYTHONPATH="/home/user/source/pathology-fast-inference:${PYTHONPATH}"
export PYTHONPATH="/home/user/source/diag-models:${PYTHONPATH}"
export PYTHONPATH="${PYTHONPATH}:/opt/ASAP/bin"

python3 /home/user/source/pathology-common/scripts/maplabels.py \
  --input="/data/temporary/catherine/P10/data/processed/tissue_masks_2_1_chia/*.tif" \
  --output="/data/temporary/catherine/P10/data/processed/tissue_masks_1_0_chia/{input}.tif" \
  --map="{1:0,2:1}" \
