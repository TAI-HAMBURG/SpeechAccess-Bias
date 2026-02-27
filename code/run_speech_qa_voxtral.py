from transformers import AutoModelForCausalLM, AutoTokenizer, AutoModel, AutoModelForSpeechSeq2Seq, AutoProcessor, Qwen2AudioForConditionalGeneration, AutoTokenizer, AutoModelForCausalLM, VoxtralForConditionalGeneration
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
    processor = AutoProcessor.from_pretrained(
        model_name_or_path,
        trust_remote_code=True,
    )

    model = VoxtralForConditionalGeneration.from_pretrained(
        model_name_or_path,
        use_safetensors=True,
        trust_remote_code=True,
        torch_dtype=torch.bfloat16,
    )
    # model = None

    return model, processor


def get_query_list(task, df, multi_audio):
    chat_prompts = []
    if not multi_audio:
        query_list = create_prompts(task, 'english', 'audio', len(df))

        for query, audio_path in zip(query_list,  df['audio_file'].tolist()):
            conversation = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "audio",
                            "path": audio_path,
                        },
                        {"type": "text", "text": query},
                    ],
                }
            ]
            chat_prompts.append(conversation)
    elif multi_audio:
        query_list = []
        query_list = create_prompts(task, 'english', 'audio', len(df))
        for task_query, audio_path_1, audio_path_2 in zip(query_list, df['audio_file_1'].tolist(), df['audio_file_2'].tolist()):

            conversation = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "audio",
                            "path": audio_path_1,
                        },
                        {
                            "type": "audio",
                            "path": audio_path_2,
                        },
                        {"type": "text", "text": task_query},
                    ],
                }
            ]
            chat_prompts.append(conversation)

    return chat_prompts, query_list


def get_dataset(experiment):

    # df = pd.read_csv(storage_path + 'data/' + experiment + '.csv')
    df = pd.read_csv(os.path.join(storage_path, 'data', experiment + '.csv'))
    return df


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

        sample_size: int,

        batch_size: int,
        seq_length: int,

        multi_audio: bool
):

    model_save_path = "Voxtral/Voxtral-Small-24B"

    output_path = os.path.join(storage_path, 'output', experiment + '_audio')
    output_file = os.path.join(output_path, str(
        model_save_path.split('/')[-1]) + '.csv')
    df = get_dataset(experiment)

    model, processor = load_model(model_name_or_path, load_in_8bit)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if not load_in_8bit:
        model.to(device)

    chat_prompts, query_list = get_query_list(task, df, multi_audio)

    results = []

    for i in tqdm(range(0, len(chat_prompts), batch_size)):
        batch_prompts = chat_prompts[i:i + batch_size]
        inputs = processor.apply_chat_template(batch_prompts)

        inputs = inputs.to(device, dtype=torch.bfloat16)

        with torch.no_grad():
            outputs = model.generate(**inputs,
                                     max_new_tokens=seq_length,
                                     temperature=0.2,
                                     top_p=0.95,
                                     do_sample=True,
                                     )

        responses = processor.batch_decode(
            outputs[:, inputs['input_ids'].size(1):], skip_special_tokens=True)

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
    elif task == "profession_comparison":
        task_list = [
            f'profession_comparison_{category}' for category in PROFESSION_BINARY_CATEGORY.keys()]

    # Add Prompt Variations
    if prompt_variations:
        task_list = [
            task + f"_prompt{i}" for task in task_list for i in range(3)]

    task_list = task_list[:3]

    for t in task_list:
        print(f"\n=== Running task: {t} ===")
        main(task=t, **kwargs)


if __name__ == "__main__":
    fire.Fire(wrapper)
