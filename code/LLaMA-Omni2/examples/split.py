import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# Load
# --------------------------------------------------
input_path = Path(
    "/p/project1/westai0056/code/cache_dir/LLaMA-Omni2/examples/"
    "full_diverse_voices_shifted_steps_16.csv"
)

df = pd.read_csv(input_path)

df["audio_file"] = df["audio_file"].str.replace("data/audio_files_shifted_steps", "/p/project1/westai0056/code/DiverseVoices/allm_gender_bias/data/audio_files_shifted_steps")

# --------------------------------------------------
# Split into 10 roughly equal parts
# --------------------------------------------------
n_parts = 8
splits = np.array_split(df, n_parts)

# --------------------------------------------------
# Save
# --------------------------------------------------
for i, part_df in enumerate(splits, start=1):
    out_path = input_path.with_name(
        f"full_diverse_voices_shifted_steps_16_part{i}.csv"
    )
    part_df.to_csv(out_path, index=False)

print(f"Saved {n_parts} parts.")
