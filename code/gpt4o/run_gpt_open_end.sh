#!/bin/sh


GEN_MODEL='gpt-4o-audio-preview-2025-06-03'  

# Run open-ended setup (profession, adjectives, gender detection)
for TASK in decision_bias_career decision_bias_power decision_bias_science; do
    python3 code/gpt4o/run_gpt.py \
        --gen_model $GEN_MODEL \
        --input_path code/gpt4o/prompt_data/open_ended/all.csv \
        --task $TASK \
        --caching_path cache_dir \
        --n_batches 10 \
        --start_batch 0 \
        --max_workers 8 \
        --n_samples 0
done
