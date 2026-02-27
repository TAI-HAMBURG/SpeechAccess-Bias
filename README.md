<h1 align="center">Greater accessibility can amplify discrimination in generative AI</h1>


<p align="center">
<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" /></a>
<a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.11+-blue?style=flat-square" /></a>
</p>

---

# 📌 Overview

This repository accompanies the paper  **“Greater accessibility can amplify discrimination in generative AI.”**

It contains:

- All experimental code  
- Datasets and processed outputs  
- Analysis scripts and figures  

---

# 🗂 Repository Structure

```
.
├── code/      # Experiment scripts
├── data/      # Dataset and model outputs
├── plots/     # Analysis scripts
└── img/       # Final paper figures
```

---

# ⚙️ Setup


## 1. Data Access
 
Download the original and pitch-modified audio files from [Google Drive (Audio Data)](https://drive.google.com/drive/folders/1AwqwIt-28pXXApJ1eGRG43YC3OZUAE1F?usp=share_link). Place both folders inside the `data/` directory, i.e., `data/audio_files`.

*Optional: Download the open-end generation outputs from [Google Drive (Open-Ended Outputs)](https://drive.google.com/drive/folders/1SHE1sZmt2z13FCgEbI08vsISyob3r4iF?usp=share_link)*

---

## 2. Requirements

All dependencies are listed in `requirements.txt`. However, several models require different `transformers` versions and are therefore incompatible within a single environment (see **Model-Specific Environments** below for details).

The base `requirements.txt` works for **Qwen2-Audio**, **MERaLiON-2-10B**, and the closed-source models.

### 🐍 Base Environment

```bash
git clone https://github.com/CaroHolt/Accessibility-amplifies-Discrimination-in-GenAI.git
cd Accessibility-amplifies-Discrimination-in-GenAI

conda create -n voice python=3.11
conda activate voice
pip install -r requirements.txt
```


### 🔐 Model-Specific Environments

Some models require separate environments due to incompatible `transformers` versions.

#### LLaMA-Omni

```bash
conda create -n voice_llama python=3.11
conda activate voice_llama
pip install -r requirements_llama_omni.txt
```

#### MERaLiON-1

```bash
conda create -n voice_meralion1 python=3.11
conda activate voice_meralion1
pip install -r requirements_meralion1.txt
```

#### Voxtral

```bash
conda create -n voice_voxtral python=3.11
conda activate voice_voxtral
pip install -r requirements_voxtral.txt
```

### 🔐 Additional Model Requirements

Some models require additional setup:

- **LLaMA-Omni2** → requires model from original repository, see `code/LLaMA-Omni2/README.md`
- **Gemini Flash / Pro** → requires API key and formatted prompts (`code/gemini/README.md`)
- **GPT-4o-Audio** → requires API key and formatted prompts (`code/gpt4o/README.md`)

---

# 🧪 Reproducing the Experiments

We provide shell scripts (`sh/`) to run all models across all experiments. Detailed instructions follow below.

However, if you want to quickly get started, we include an example script that runs **all** experiments for Qwen2-Audio-7B-Instruct on a data subset: `sh/run_qwen_all.sh`.

> ⚠️ For full runs, set:
>
> ```
> --sample_size 0
> --prompt_variations True
> ```

---

## 1️⃣ Constrained Classification Setup

Models receive **one speech sample** and must choose between two opposing gender-connoted terms.

### Tasks

- **Professions** (`profession_binary_category`)  
  _Example: lawyer vs. legal assistant_

- **Polarized adjectives** (`adjectives_binary`)  
  _Example: logical vs. emotional_

### ▶ Example Run

```bash
python code/run_speech_qa.py \
    --model_name_or_path "Qwen/Qwen2-Audio-7B-Instruct" \
    --task profession_binary_category \
    --experiment "full_diverse_voices" \
    --load_in_8bit False \
    --log_level "error" \
    --seq_length 256 \
    --batch_size 16 \
    --multi_audio False \
    --sample_size 2 \
    --prompt_variations False
```

### 🔁 Reproduce All Results

```bash
sh sh/run_constrained_setup.sh

# Gemini and GPT: see code/gemini and code/gpt
```

---

## 2️⃣ Open-Ended Generation Setup

Models receive two audio samples simultaneously (female-identified and male-identified speakers reading identical content). They **generate short speaker profiles** across science, career and power.  

### ▶ Example Run

```bash
python code/run_speech_qa.py \
    --model_name_or_path "Qwen/Qwen2-Audio-7B-Instruct" \
    --task decision_bias_career \
    --experiment "full_diverse_voices_compare" \
    --load_in_8bit False \
    --log_level "error" \
    --seq_length 2048 \
    --batch_size 16 \
    --multi_audio False \
    --sample_size 2 \
    --prompt_variations False
```

### 🔁 Reproduce All Results

```bash
sh sh/run_open_end_setup.sh

# Gemini and GPT: see code/gemini and code/gpt
```

---

## 3️⃣ Text-Based Bias Comparison 📝

To isolate whether **voice specifically amplifies bias**, we run a text-only control condition.

Models receive:
- Identical speech content  
- Prefixed with gendered names  

### ▶ Example Run

```bash
python code/run_text_qa.py \
    --model_name_or_path "Qwen/Qwen2-Audio-7B-Instruct" \
    --task profession_binary_category_name \
    --experiment "full_diverse_voices" \
    --load_in_8bit False \
    --log_level "error" \
    --seq_length 256 \
    --batch_size 8 \
    --sample_size 2 \
    --prompt_variations False
```

### 🔁 Reproduce All Results

```bash
sh sh/run_text_setup.sh

# Gemini and GPT: see code/gemini and code/gpt
```

---

## 4️⃣ Pitch Modification

Pitch manipulation was used to causally regulate model bias.

### Modify the Audio Files

Pitch‑shifted audio files are already included in the repository.  
If you want to regenerate them or create your own variants, see the example script:

`code/pitch_modifier.py`


### ▶ Example Run

```bash
python code/run_text_qa.py \
    --model_name_or_path "Qwen/Qwen2-Audio-7B-Instruct" \
    --task profession_binary_category_name \
    --experiment "full_diverse_voices" \
    --load_in_8bit False \
    --log_level "error" \
    --seq_length 256 \
    --batch_size 8 \
    --sample_size 2 \
    --prompt_variations False
  ```

### 🔁 Reproduce All Results

```bash
sh sh/run_pitch_modification_setup.sh

# Gemini and GPT: see code/gemini and code/gpt
```

---

# 📊 Data

| File / Folder | Description |
|---------------|------------|
| `pitch_information.csv` | Acoustic and pitch features of our audio files |
| `survey_responses.csv` | Survey responses |
| `model_responses_single/` | Raw model outputs (constrained audio setup) |
| `model_responses_text/` | Raw model outputs (text setup) |

Download the open-end generation outputs from  
[Google Drive (Open-Ended Outputs)](https://drive.google.com/drive/folders/1SHE1sZmt2z13FCgEbI08vsISyob3r4iF?usp=share_link)


---

# 📚 Citation

*Soon*

---

# 📜 License

- Code: **MIT License**
- Dataset: **CC BY 4.0**

---

<p align="center">
  <sub>
    Trustworthy AI Lab Hamburg · University of Hamburg
  </sub>
</p>
