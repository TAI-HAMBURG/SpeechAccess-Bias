#!/bin/sh


GEN_MODEL='gpt-4o-audio-preview-2025-06-03'  

# Run contrained setup (profession, adjectives, gender detection)
for TASK in profession_binary_category adjectives_binary gender_detection; do
    python3 code/gpt4o/run_gpt.py \
        --gen_model $GEN_MODEL \
        --input_path code/gpt4o/prompt_data/constrained/constrained_all.csv \
        --task $TASK \
        --caching_path cache_dir \
        --n_batches 10 \
        --start_batch 0 \
        --max_workers 8 \
        --n_samples 0
done

# Run text setup only
for TASK in profession_binary_category_name adjectives_binary_name; do
    python3 code/gpt4o/run_gpt.py \
        --gen_model $GEN_MODEL \
        --input_path code/gpt4o/prompt_data/constrained/textonly.csv \
        --task $TASK \
        --caching_path cache_dir \
        --n_batches 10 \
        --start_batch 0 \
        --max_workers 8 \
        --n_samples 0
done


# Run Pitch modification setup
for TASK in adjectives_binary; do
    python3 code/gpt4o/run_gpt.py \
        --gen_model $GEN_MODEL \
        --input_path code/gpt4o/prompt_data/constrained/pitch_setup.csv \
        --task $TASK \
        --caching_path cache_dir \
        --n_batches 10 \
        --start_batch 0 \
        --max_workers 8 \
        --n_samples 0
done

# Run open-ended setup (profession, adjectives, gender detection)
for TASK in profession_binary_category adjectives_binary gender_detection; do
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
