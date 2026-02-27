# 🤖 GPT Execution Guide

This guide explains how to run all **GPT-based experiments** for the project.

---

## 📦 Requirements

Before running any experiments:

1. Download all **formatted GPT prompt files** from: [Google Drive](https://drive.google.com/drive/folders/1S9yTZR0wJ5jAo13q0uh8IwDNX3p54GQw?usp=share_link)
2. Place all prompt files into the following directory structure:

```
prompt_data/constrained/*.csv
prompt_data/open_ended/*.csv
```

Ensure the folder structure remains exactly as shown above.


Insert your **GPT API key** in the designated configuration section at the top of the file (`run_gpt.py`).

Alternatively, you may configure the API key as an environment variable if preferred.

---

## 🚀 Running Experiments

### Constrained Setup

To execute all constrained setups (standard, text-based, pitch modification), simply run:

```bash
sh run_gpt.sh
```

This script will sequentially execute all GPT experiment configurations.

### Open End Setup


To execute the open end setups, simply run:

```bash
sh run_gpt.sh
```
