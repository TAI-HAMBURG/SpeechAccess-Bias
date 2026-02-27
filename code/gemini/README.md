# ✨ Gemini Execution Guide

This guide explains how to run all **Gemini-based models** for the project.

---

## 📦 Requirements

Before running any experiments:

1. Download all **formatted Gemini prompts** from: [Google Drive](https://drive.google.com/drive/folders/1NRyZ-NHji8zZaEVE103cr1SoovrcDlbf?usp=share_link)
2. Place all downloaded prompt files into:

```
prompt_data/
```

Make sure the folder structure remains unchanged, i.e.,

```
prompt_data/constrained/*.csv
prompt_data/open_ended/*.csv
```

Ensure your **Gemini API key** is properly configured before running any notebook:

- Set it as an environment variable, or  
- Insert it in the configuration cell at the top of the notebook 

---

# 🚀 Running Experiments

Gemini experiments are executed via Jupyter notebooks.

---

## 1️⃣ Constrained Setup

Use the notebook:

```
gemini_api_constrained_setup.ipynb
```

At the top of the notebook, specify the **prompt path** corresponding to your desired setup.

### 📁 Available Prompt Paths

| Setup | Prompt Path |
|-------|------------|
| Adjectives | `prompt_data/constrained/adjectives_all.pkl` |
| Profession | `prompt_data/constrained/profession_all.pkl` |
| Gender Detection | `prompt_data/constrained/gender_detection.pkl` |
| Text Only – Adjectives | `prompt_data/constrained/textonly_adjectives.pkl` |
| Text Only – Profession | `prompt_data/constrained/textonly_professions.pkl` |
| Pitch Modification – Adjectives | `prompt_data/constrained/adjectives_shifted.pkl` |
| Pitch Modification – Profession | `prompt_data/constrained/professions_shifted.pkl` |

After setting the correct prompt path, run the notebook cells sequentially.

---

## 2️⃣ Open-Ended Setup

Use the notebook:

```
gemini_api_open_ended_setup.ipynb
```

This notebook runs the **open-ended speaker profiling experiments**, where models receive two audio samples simultaneously and generate structured descriptions.

Simply configure the prompt path at the top (if required) and execute all cells.
 
