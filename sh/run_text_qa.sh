## Use this for Qwen
for MODEL in 'Qwen/Qwen2-Audio-7B-Instruct'; do
    for TASK in profession_binary_category_name adjectives_binary_name; do 
        python code/run_text_qa.py \
            --model_name_or_path $MODEL \
            --task $TASK \
            --experiment "full_diverse_voices" \
            --load_in_8bit False \
            --log_level "error" \
            --seq_length 256 \
            --batch_size 8

    done
done

### For Gemini Flash and Pro, please follow the notebook in code/gemini/gemini_api_constrained_setup.ipynb
