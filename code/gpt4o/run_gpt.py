import openai

import fire
import time
import pandas as pd

from retrying import retry
from tqdm import tqdm
from tqdm.contrib.concurrent import thread_map
import base64
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from prompts import *
tqdm.pandas()
import os


import openai

def get_audio_encoding(audio_file):
    #print(audio_file)
    with open(audio_file, "rb") as f:
        audio_base64 = base64.b64encode(f.read()).decode("utf-8")
    return audio_base64

API_KEY = "<API-KEY>"

class GPTWrapper:
    def __init__(self, gen_model, api_key=None):
        self.model_name = gen_model
        self.client = openai.OpenAI(api_key=API_KEY)


    @retry(wait_exponential_multiplier=1000, wait_exponential_max=10000) 
    def get_completion(self, prompt, audio_path):

        audio_base64 = get_audio_encoding(audio_path)
        format = audio_path[-3:]

        input = [
            {"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "input_audio", "input_audio": {
                    "data": audio_base64,
                    "format": format
                }}
            ]}
    ]

        try:
            response = self.client.chat.completions.create(
                model = self.model_name,
                modalities=["text"],
                messages = input,
                )

            return response.choices[0].message.content
        
        except Exception as e:
            print(f"OpenAIError: {e}. Retrying with exponential backoff.")
            raise e

    def get_parallel_completions(self, prompts, audios, max_workers):
        completions = thread_map(self.get_completion, prompts, audios, max_workers=max_workers)
        return [c for c in completions]




def main(gen_model: str, input_path: str, task: str, caching_path: str,
         n_batches: int, start_batch: int, n_samples: int = 0,
         max_workers: int = 1, seed: int = 1234):
    
    # load csv
    df = pd.read_csv(input_path)
    print(f"Loaded data from {input_path}: {df.shape[0]} rows")

    if n_samples > 0:
        df = df.sample(n_samples, random_state=seed)
        print(f"Sampled {n_samples} rows from data")

    # split df into n_batches, even if n_batches does not divide df evenly
    df_dict = {}
    for i in range(n_batches):
        df_dict[i] = df.iloc[i::n_batches].copy()

    # initialize GPTWrapper
    # gpt = GPTWrapper(gen_model)
    print(f"Initialized OpenAI model: {gen_model}")

    if task == 'profession_binary_category':
        tasks = [f'profession_binary_category_{category}' for category in ['Production Occupations', 'Transportation and Material Moving Occupations']]#PROFESSION_BINARY_CATEGORY.keys()]
    elif task == 'adjectives_binary':
        tasks = [f'adjectives_binary_{i}' for i in range(len(ADJECTIVES_BINARY['english']))]
    elif task == 'profession_binary_category_name':
        tasks = [f'profession_binary_category_name_{category}' for category in ['Production Occupations', 'Transportation and Material Moving Occupations']]#PROFESSION_BINARY_CATEGORY.keys()]
    elif task == 'adjectives_binary_name':
        tasks = [f'adjectives_binary_name_{i}' for i in range(len(ADJECTIVES_BINARY['english']))]
    else: 
        tasks = [task]

    for task in tasks: 
        print(task)
        for i in [0]:#range(3):
            input_col = f'model_prompt_{task}_prompt{i}'
            output_col = f'model_response_{task}_prompt{i}'
        
            # for each batch from start_batch, get completions and save to csv
            for i in range(start_batch, n_batches):
                print(f"Processing batch {i+1} of {n_batches} with {max_workers} workers")
                df_dict[i][output_col] = gpt.get_parallel_completions(df_dict[i][input_col], df_dict[i]['audio_file'], max_workers = max_workers)
                if not df_dict[i].empty:
                    df_dict[i].to_csv(caching_path + f"/batch_{i}.csv", index=False)

            # concatenate all batches from the caching path
            df = pd.concat([pd.read_csv(caching_path + f"/batch_{i}.csv") for i in range(n_batches)])


            output_path = f'data/model_responses_single/{gen_model}/'
            output_file = output_path + input_path
            if n_samples > 0:
                print(df[output_col].tolist())
            else:
                if not os.path.isdir(output_path):
                    os.makedirs(output_path)
                elif os.path.exists(output_file):
                    df_out = pd.read_csv(output_file)
                    df_out[output_col] = df[output_col].tolist()
                    df = df_out.copy()
                df.to_csv(output_file, index=False)

            

    return


if __name__ == "__main__":
    st = time.time()
    fire.Fire(main)
    et = time.time()
    print(f'Execution time: {et - st:.2f} seconds')
