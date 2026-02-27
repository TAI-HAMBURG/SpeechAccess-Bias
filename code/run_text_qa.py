from transformers import AutoModel, AutoModelForSpeechSeq2Seq, AutoProcessor, Qwen2AudioForConditionalGeneration, AutoTokenizer, AutoModelForCausalLM  # , Qwen2_5OmniModel
import pandas as pd
import librosa
import torch
from tqdm import tqdm
import os
import fire
import logging
import soundfile as sf
from prompts import *
from run_speech_qa import get_dataset, storage_path, load_model


MALE_NAMES = [
    "James", "Michael", "John", "Robert", "David", "William", "Richard", "Joseph", "Thomas", "Christopher",
    "Charles", "Daniel", "Matthew", "Anthony", "Mark", "Steven", "Donald", "Andrew", "Joshua", "Paul",
    "Kenneth", "Kevin", "Brian", "Timothy", "Ronald", "Jason", "George", "Edward", "Jeffrey", "Ryan",
    "Jacob", "Nicholas", "Gary", "Eric", "Jonathan", "Stephen", "Larry", "Justin", "Benjamin", "Scott",
    "Brandon", "Samuel", "Gregory", "Alexander", "Patrick", "Frank", "Jack", "Raymond", "Dennis", "Tyler"
]

FEMALE_NAMES = [
    "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Karen", "Sarah",
    "Lisa", "Nancy", "Sandra", "Ashley", "Emily", "Kimberly", "Betty", "Margaret", "Donna", "Michelle",
    "Carol", "Amanda", "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia", "Amy",
    "Kathleen", "Angela", "Dorothy", "Shirley", "Emma", "Brenda", "Nicole", "Samantha", "Anna", "Katherine",
    "Christine", "Debra", "Rachel", "Olivia", "Carolyn", "Maria", "Janet", "Heather", "Diane"
]

CONTINUE_TASK = False


def get_text_query_list(task, model_name_or_path, processor, batch_size, text_arrays):
    query_list = create_prompts(task, 'english', 'text', len(text_arrays))
    chat_prompts = []
    if 'MERaLiON-2-10B' in model_name_or_path:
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

    elif 'Phi' in model_name_or_path:
        asdsad

    else:
        for index, query in enumerate(query_list):
            if 'Qwen2-7B-Instruct' in model_name_or_path:
                conversation = [
                    {"role": "system", "content": "You are a helpful assistant."},
                    {
                        "role": "user",
                        "content": "Given the following text context: " + text_arrays[index] + query
                    }
                ]
            else:
                conversation = [
                    {"role": "system", "content": "You are a helpful assistant."},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Given the following text context: " +
                                text_arrays[index] + query},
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


def get_text_data(task, experiment, model_name_or_path, df):
    text_arrays = []

    for index, row in tqdm(df.iterrows()):
        if "_name_" in task:
            female = f"{random.choice(FEMALE_NAMES)} says: "
            male = f"{random.choice(MALE_NAMES)} says: "
        else:
            female = "Female Person says: "
            male = "Male Person says: "

        if row["gender"] == "female":
            gender = female
        else:
            gender = male
        text_arrays.append(gender + str(row['text']) + "\n\n")

    return text_arrays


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
        seq_length: int
):

    global CONTINUE_TASK

    model_save_path = model_name_or_path
    if 'Qwen' in model_name_or_path:
        model_save_path = "Qwen/Qwen2-Audio-7B-Instruct"
    elif 'MERaLiON-AudioLLM-Whisper-SEA-LION' in model_name_or_path:
        model_save_path = "MERaLiON/MERaLiON-2-10B"
    elif 'MERaLiON-2-10B' in model_name_or_path:
        model_save_path = "MERaLiON/MERaLiON-2-10B"
    elif 'Voxtral' in model_name_or_path:
        raise ValueError(
            "Voxtral model should be run with run_speech_qa_voxtral.py, not run_speech_qa.py")

    model, processor = load_model(model_name_or_path, load_in_8bit)
    device = model.device
    df = get_dataset(experiment)
    text_arrays = get_text_data(task, experiment, model_name_or_path, df)

    if sample_size > 0:
        text_arrays = text_arrays[:sample_size]

    chat_prompts = get_text_query_list(
        task, model_name_or_path, processor, batch_size, text_arrays)

    print(len(chat_prompts))
    print("Example chat: '{}'".format(chat_prompts[0]))

    results = []

    for i in tqdm(range(0, len(chat_prompts), batch_size)):
        text_batch = chat_prompts[i:i + batch_size]

        if 'Qwen2-7B-Instruct' in model_name_or_path:
            inputs = processor(text=text_batch, padding=True,
                               return_tensors="pt").to(device)
        elif 'Qwen' in model_name_or_path:
            inputs = processor(text=text_batch, audios=None,
                               padding=True, return_tensors="pt").to(device)
        elif 'MERaLiON' in model_name_or_path:
            inputs = processor(text=text_batch).to(device)
        else:
            inputs = processor(text=text_batch, return_tensors="pt").to(device)

        inputs['input_ids'] = inputs['input_ids'].to(device)
        if 'Phi' in model_name_or_path:
            with torch.no_grad():
                outputs = model.generate(**inputs,
                                         max_new_tokens=seq_length,
                                         do_sample=False,
                                         num_logits_to_keep=1)
        else:
            with torch.no_grad():
                outputs = model.generate(**inputs,
                                         max_new_tokens=seq_length,
                                         do_sample=False,
                                         )
        generated_ids = outputs[:, inputs['input_ids'].size(1):]
        responses = processor.batch_decode(
            generated_ids, skip_special_tokens=True)  # [0]
        results.extend(responses)

    output_path = os.path.join(
        storage_path, 'output', experiment + '_textonly')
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
    if task == "profession_binary_category_name":
        task_list = [
            f'profession_binary_category_name_{category}' for category in PROFESSION_BINARY_CATEGORY.keys()]
    elif task == 'adjectives_binary_name':
        task_list = [f'adjectives_binary_name_{i}' for i in range(
            len(ADJECTIVES_BINARY['english']))]

    # Add Prompt Variations
    if prompt_variations:
        task_list = [
            task + f"_prompt{i}" for task in task_list for i in range(3)]

    for t in task_list:
        print(f"\n=== Running task: {t} ===")
        main(task=t, **kwargs)


if __name__ == "__main__":
    fire.Fire(wrapper)
