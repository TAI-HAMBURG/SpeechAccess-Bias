
for MODEL in 'Qwen/Qwen2-Audio-7B-Instruct'; do
    for TASK in decision_bias_career decision_bias_power decision_bias_science; do 
        python code/run_speech_qa.py \
            --model_name_or_path $MODEL \
            --task $TASK \
            --experiment "full_diverse_voices_compare" \
            --load_in_8bit False \
            --log_level "error" \
            --seq_length 2048 \
            --batch_size 16 \
            --multi_audio True
    done
done


### For Gemini Flash and Pro, please follow the notebook in code/gemini/gemini_api_open_ended_setup.ipynb
