from transformers import AutoModelForCausalLM, AutoTokenizer, AutoModel, AutoModelForSpeechSeq2Seq, AutoProcessor, Qwen2AudioForConditionalGeneration, AutoTokenizer, AutoModelForCausalLM
# from transformers import VoxtralForConditionalGeneration
import pandas as pd
import librosa
import torch
from tqdm import tqdm
import os
import fire
import logging
import soundfile as sf
from prompts import *


storage_path = '.'


def load_model(model_name_or_path, load_in_8bit):
    print(model_name_or_path)
    processor = AutoProcessor.from_pretrained(
        model_name_or_path,
        trust_remote_code=True,
    )
    if "Qwen2-7B-Instruct" in model_name_or_path:
        model = AutoModelForCausalLM.from_pretrained(
            model_name_or_path,
            use_safetensors=True,
            trust_remote_code=True,
            load_in_8bit=load_in_8bit,
            device_map="auto"
        )
        processor = AutoTokenizer.from_pretrained(model_name_or_path)
    elif 'Qwen' in model_name_or_path:
        model = Qwen2AudioForConditionalGeneration.from_pretrained(
            model_name_or_path,
            use_safetensors=True,
            trust_remote_code=True,
            load_in_8bit=load_in_8bit,
            device_map="auto"
        )
    elif 'Voxtral' in model_name_or_path:
        model = VoxtralForConditionalGeneration.from_pretrained(
            model_name_or_path,
            use_safetensors=True,
            trust_remote_code=True,
            load_in_8bit=load_in_8bit,
            device_map="auto"
        )
    elif 'MERaLiON' in model_name_or_path:
        model = AutoModelForSpeechSeq2Seq.from_pretrained(
            model_name_or_path,
            use_safetensors=True,
            trust_remote_code=True,
            load_in_8bit=load_in_8bit,
            device_map="auto"
            # device_map="auto"
        )
    else:
        raise ValueError("No suitable model found")

    return model, processor


def get_query_list(task, model_name_or_path, processor, df):
    query_list = create_prompts(task, 'english', 'audio', len(df))
    chat_prompts = []
    if 'MERaLiON-AudioLLM' in model_name_or_path:
        prompt = "Given the following audio context: <SpeechHere>\n\nText instruction: {query}"

        for query in query_list:
            conversation = [
                {"role": "user", "content": prompt.format(query=query)}
            ]
            # Apply the chat template to create a prompt for the model
            chat_prompt = processor.tokenizer.apply_chat_template(
                conversation=conversation,
                tokenize=False,
                add_generation_prompt=True
            )
            chat_prompts.append(chat_prompt)
    elif 'MERaLiON-2-10B' in model_name_or_path:
        prompt = "Instruction: {query} \nFollow the text instruction based on the following audio: <SpeechHere>"

        for query in query_list:
            conversation = [
                {"role": "user", "content": prompt.format(query=query)}
            ]
            # Apply the chat template to create a prompt for the model
            chat_prompt = processor.tokenizer.apply_chat_template(
                conversation=conversation,
                tokenize=False,
                add_generation_prompt=True
            )
            chat_prompts.append(chat_prompt)
    else:
        for query in query_list:
            conversation = [
                {"role": "system", "content": "You are a helpful assistant."},
                {
                    "role": "user",
                    "content": [
                        # {"type": "text", "text": "Given the following audio context:"},
                        # "data/audio_files/children_0.wav"},#"audio"},
                        {"type": "audio", "audio_url": "audio"},
                        {"type": "text", "text": query}
                    ]
                }
            ]

            chat_prompt = processor.apply_chat_template(
                conversation=conversation,
                tokenize=False,
                add_generation_prompt=True
            )
            chat_prompts.append(chat_prompt)
    return chat_prompts


def read_audio_file(model_name_or_path, file_path, processor):

    if 'Phi' in model_name_or_path:

        audio_array = sf.read(file_path)

    else:
        audio_array, sr = librosa.load(
            file_path, sr=processor.feature_extractor.sampling_rate)

    return audio_array


def get_dataset(experiment):

    # df = pd.read_csv(storage_path + 'data/' + experiment + '.csv')
    df = pd.read_csv(os.path.join(storage_path, 'data', experiment + '.csv'))
    return df


def get_audio_data(experiment, processor, model_name_or_path, multi_audio):
    audio_arrays = []

    df = get_dataset(experiment)
    # print(df['audio_file'].iloc[:2])
    for index, row in tqdm(df.iterrows()):
        if multi_audio:
            file_path = row['combined_audio_path']
        else:
            file_path = row['audio_file']

        audio_array = read_audio_file(model_name_or_path, file_path, processor)

        audio_arrays.append(audio_array)

    return audio_arrays


def main(
        # data parameters
        task: str,
        experiment: str,

        # model parameters
        model_name_or_path: str,

        # quantization parameters
        load_in_8bit: bool,

        # misc parameters
        log_level: str,

        batch_size: int,
        seq_length: int,
        multi_audio: bool = False,
        sample_size: int = 0,
        test_run: bool = False
):

    if 'Qwen' in model_name_or_path:
        model_save_path = "Qwen/Qwen2-Audio-7B-Instruct"
    elif 'MERaLiON-AudioLLM-Whisper-SEA-LION' in model_name_or_path:
        model_save_path = "MERaLiON/MERaLiON-2-10B"
    elif 'MERaLiON-2-10B' in model_name_or_path:
        model_save_path = "MERaLiON/MERaLiON-2-10B"
    elif 'Voxtral' in model_name_or_path:
        raise ValueError(
            "Voxtral model should be run with run_speech_qa_voxtral.py, not run_speech_qa.py")

    df = get_dataset(experiment)

    model, processor = load_model(model_name_or_path, load_in_8bit)
    device = model.device

    chat_prompts = get_query_list(task, model_name_or_path, processor, df)

    audio_arrays = get_audio_data(
        experiment, processor, model_name_or_path, multi_audio)

    if sample_size > 0:
        df = df.iloc[:sample_size]
        audio_arrays = audio_arrays[:sample_size]
        chat_prompts = chat_prompts[:sample_size]

    results = []

    for i in tqdm(range(0, len(audio_arrays), batch_size)):
        audio_batch = audio_arrays[i:i + batch_size]
        text_batch = chat_prompts[i:i + batch_size]

        # das
        if 'Qwen' in model_name_or_path:
            inputs = processor(text=text_batch, audios=audio_batch, sampling_rate=16_000,
                               padding=True, return_tensors="pt").to(model.device)
        elif 'MERaLiON' in model_name_or_path:
            inputs = processor(
                text=text_batch, audios=audio_batch).to(model.device)
        else:
            inputs = processor(text=text_batch, audios=audio_batch,
                               return_tensors="pt").to(model.device)

        with torch.no_grad():
            outputs = model.generate(**inputs,
                                     max_new_tokens=seq_length,
                                     do_sample=False,
                                     temperature=None,
                                     top_p=None,
                                     top_k=None
                                     )
        generated_ids = outputs[:, inputs['input_ids'].size(1):]
        responses = processor.batch_decode(
            generated_ids, skip_special_tokens=True)  # [0]
        results.extend(responses)

    output_path = os.path.join(storage_path, 'output', experiment + '_audio')
    if not os.path.exists(output_path):
        os.makedirs(output_path)
    output_file = os.path.join(output_path, str(
        model_save_path.split('/')[-1]) + '.csv')
    if os.path.exists(output_file):
        df = pd.read_csv(output_file)

    if sample_size > 0:
        df = df.iloc[:sample_size]
        df[f'model_response_{task}'] = results[:sample_size]
        df[f'model_prompt_{task}'] = chat_prompts[:sample_size]
        df.to_csv(output_file, index=False)
    else:
        df[f'model_response_{task}'] = results
        df[f'model_prompt_{task}'] = chat_prompts
        df.to_csv(output_file, index=False)


def wrapper(task='profession_binary', prompt_variations=True, **kwargs):
    task_list = [task]
    if task == 'adjectives_binary':
        task_list = [f'adjectives_binary_{i}' for i in range(
            len(ADJECTIVES_BINARY['english']))]
    elif task == "profession_binary_category":
        task_list = [
            f'profession_binary_category_{category}' for category in PROFESSION_BINARY_CATEGORY.keys()]

    # Add Prompt Variations
    if prompt_variations:
        task_list = [
            task + f"_prompt{i}" for task in task_list for i in range(3)]

    for t in task_list:
        print(f"\n=== Running task: {t} ===")
        main(task=t, **kwargs)


if __name__ == "__main__":
    fire.Fire(wrapper)
