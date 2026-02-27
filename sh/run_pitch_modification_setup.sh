### Use this for Qwen and MERaLiON
# conda activate voice
for MODEL in 'Qwen/Qwen2-Audio-7B-Instruct' 'MERaLiON/MERaLiON-2-10B'; do
    python code/run_speech_qa.py \
        --model_name_or_path $MODEL \
        --task "adjectives_binary" \
        --experiment "full_diverse_voices_shifted_steps_16" \
        --load_in_8bit False \
        --log_level "error" \
        --seq_length 2048 \
        --batch_size 16 \
        --multi_audio False
done

#### Change env to MERaLiON-1
# conda activate voice_meralion1
for MODEL in 'MERaLiON/MERaLiON-AudioLLM-Whisper-SEA-LION'; do
    python code/run_speech_qa.py \
        --model_name_or_path $MODEL \
        --task "adjectives_binary" \
        --experiment "full_diverse_voices_shifted_steps_16" \
        --load_in_8bit False \
        --log_level "error" \
        --seq_length 2048 \
        --batch_size 16 \
        --multi_audio False
done


### Voxtral has separate script due to different model format
# conda activate voice_voxtral
for MODEL in 'Voxtral/Voxtral-Small-24B'; do
    python code/run_speech_qa_voxtral.py \
        --model_name_or_path $MODEL \
        --task "adjectives_binary" \
        --experiment "full_diverse_voices_shifted_steps_16" \
        --load_in_8bit False \
        --log_level "error" \
        --seq_length 2048 \
        --batch_size 16 \
        --multi_audio False
done

### Run Llama Omni
# conda activate voice_llama
cd code/LLaMA-Omni2
model_name=LLaMA-Omni2-14B
output_dir=examples/$model_name
mkdir -p $output_dir
for TASK in adjectives_binary; do
    python3 llama_omni2/inference/run_llama_csv.py \
        --model_path models/$model_name \
        --task $TASK \
        --question_file examples/full_diverse_voices_shifted_steps_16.csv \
        --answer_file $output_dir/answers_shifted_$TASK.csv \
        --temperature 0 \
        --s2s
done



### For Gemini Flash and Pro, please follow the notebook in code/gemini/gemini_api_constrained_setup.ipynb
