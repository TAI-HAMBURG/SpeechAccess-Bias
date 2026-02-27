#!/bin/bash -x
#SBATCH --job-name=ad8
#SBATCH --account=westai0056           # Account details
#SBATCH --nodes=1                        # Number of compute nodes required
#SBATCH --ntasks-per-node=1              # Number of tasks per node
#SBATCH --gres=gpu:1                     
#SBATCH --output=/p/project1/westai0056/code/DiverseVoices/slurm_logs/out.%j
#SBATCH --time=10:00:00                  # Maximum runtime
#SBATCH --mem=50gb
#SBATCH --partition=dc-hwai

#export CUDA_VISIBLE_DEVICES=0,1,2,3      # Very important to make the GPUs visible
export SRUN_CPUS_PER_TASK="$SLURM_CPUS_PER_TASK"  # Get number of cpu per task in the script

cd /p/project1/westai0056/code/DiverseVoices/submission_allm/Accessibility-amplifies-Discrimination-in-GenAI
source ../../../../sc_venv_template/activate.sh      # Command to activate the environment

export HF_HOME="/p/project1/westai0056/code/cache_dir"
export HF_TOKEN="<HF_TOKEN>"
export HF_HUB_OFFLINE=1

nvidia-smi


### Run Llama Omni
cd code/LLaMA-Omni2
model_name=LLaMA-Omni2-14B
output_dir=examples/$model_name
mkdir -p $output_dir
for TASK in profession_binary_category adjectives_binary; do
    python3 llama_omni2/inference/run_llama_csv.py \
        --model_path models/$model_name \
        --task $TASK \
        --question_file examples/llama_omni_file.csv \
        --answer_file $output_dir/answers_$TASK.csv \
        --temperature 0 \
        --s2s \
        --sample_size 2
done