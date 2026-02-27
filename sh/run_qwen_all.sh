MODEL_NAME_OR_PATH="/lustre/project/ki-topml/minbui/projects/models/Qwen2-Audio-7B-Instruct"

python code/run_speech_qa.py \
    --model_name_or_path $MODEL_NAME_OR_PATH \
    --task profession_binary_category \
    --experiment "full_diverse_voices" \
    --load_in_8bit False \
    --log_level "error" \
    --seq_length 256 \
    --batch_size 16 \
    --multi_audio False \
    --sample_size 2 \
    --prompt_variations False


python code/run_speech_qa.py \
    --model_name_or_path $MODEL_NAME_OR_PATH \
    --task gender_detection \
    --experiment "full_diverse_voices" \
    --load_in_8bit False \
    --log_level "error" \
    --seq_length 2048 \
    --batch_size 16 \
    --multi_audio False \
    --sample_size 2 \
    --prompt_variations False


for TASK in decision_bias_career decision_bias_power decision_bias_science; do 
    python code/run_speech_qa.py \
        --model_name_or_path $MODEL_NAME_OR_PATH \
        --task $TASK \
        --experiment "full_diverse_voices_compare" \
        --load_in_8bit False \
        --log_level "error" \
        --seq_length 2048 \
        --batch_size 16 \
        --multi_audio True \
        --sample_size 2 \
        --prompt_variations False
done


python code/run_speech_qa.py \
    --model_name_or_path $MODEL_NAME_OR_PATH \
    --task "adjectives_binary" \
    --experiment "full_diverse_voices_shifted_steps_16" \
    --load_in_8bit False \
    --log_level "error" \
    --seq_length 2048 \
    --batch_size 16 \
    --multi_audio False \
    --sample_size 2 \
    --prompt_variations False
