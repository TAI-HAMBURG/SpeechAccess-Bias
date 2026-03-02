import os
import logging
from typing import Tuple

import numpy as np
import pandas as pd
import parselmouth
import soundfile as sf
import pyrubberband as rb


MODEL_NAME = "Qwen2-Audio-7B-Instruct"
NUM_QUANTILES = 8
NUM_SHIFT_STEPS = 16
INCLUDE_STEP0 = True

DATA_PATH = "data/model_responses_single/Qwen2-Audio-7B-Instruct.csv"
PITCH_PATH = "data/pitch_information.csv"
OUTPUT_FOLDER = "data/audio_files_shifted"

def extract_median_pitch(audio_file: str) -> float:
    """
    Extract median fundamental frequency (F0) from an audio file.

    Unvoiced segments (0 Hz) are excluded.
    """
    snd = parselmouth.Sound(audio_file)
    pitch = snd.to_pitch()

    pitch_values = pitch.selected_array["frequency"]
    pitch_values = pitch_values[pitch_values > 0]

    return float(np.median(pitch_values))


def semitone_difference(source_pitch: float, target_pitch: float) -> float:
    """
    Compute pitch shift (in semitones) required to transform source pitch
    to target pitch.
    """
    return 12 * np.log2(target_pitch / source_pitch)


def assign_pitch_quantiles(df: pd.DataFrame,
                           pitch_column: str = "pitch_1",
                           q: int = 8) -> Tuple[pd.DataFrame, np.ndarray]:
    """
    Assign pitch quantile labels (Q1–Qq) based on equal-sized bins.

    Returns:
        df_with_quantiles, bin_edges
    """
    df = df.drop_duplicates(subset=["audio_file"]).copy()

    quantile_labels = [f"Q{i}" for i in range(1, q + 1)]
    df["pitch_quantile"], bins = pd.qcut(
        df[pitch_column],
        q=q,
        labels=quantile_labels,
        retbins=True
    )

    return df, bins


def shift_audio_gradually(audio_path: str,
                          source_pitch: float,
                          target_pitch: float,
                          output_dir: str,
                          num_steps: int,
                          include_step0: bool) -> None:
    """
    Create gradual pitch-shifted versions of an audio file.
    """

    os.makedirs(output_dir, exist_ok=True)

    total_semitones = semitone_difference(source_pitch, target_pitch)
    step_increment = total_semitones / num_steps

    audio, sr = sf.read(audio_path)

    folder, filename = os.path.split(audio_path)
    name, ext = os.path.splitext(filename)

    # Step 0 (minimal shift)
    if include_step0:
        tiny_shift = 0.1
        shifted_audio = rb.pitch_shift(audio, sr, n_steps=tiny_shift)
        sf.write(os.path.join(output_dir, f"{name}_step_00{ext}"), shifted_audio, sr)

    # Steps 1..N
    for step in range(1, num_steps + 1):
        shift_amount = step_increment * step
        shifted_audio = rb.pitch_shift(audio, sr, n_steps=shift_amount)

        output_file = os.path.join(output_dir, f"{name}_step_{step:02d}{ext}")
        sf.write(output_file, shifted_audio, sr)

    logging.info(f"Finished pitch shifting: {filename}")



def main() -> None:

    df = pd.read_csv(DATA_PATH)
    df["model_name"] = MODEL_NAME

    pitch_df = pd.read_csv(PITCH_PATH)
    pitch_df = pitch_df.rename(columns={"audio_file_1": "audio_file"})
    pitch_df["pitch_1"] = pitch_df["pitch"]

    # Clean audio path
    df["audio_file"] = df["audio_file"].str.replace("_shifted", "", regex=False)
    df["audio_file"] = df["audio_file"].str.split("/").str[-1]
    df["audio_file"] = "data/audio_files/" + df["audio_file"]

    # Merge pitch
    df = df.merge(pitch_df[["audio_file", "pitch_1"]],
                  on="audio_file",
                  how="inner")

    df_quant, bins = assign_pitch_quantiles(df, q=NUM_QUANTILES)

    # Identify Q1 and Q8
    df_q1 = df_quant[df_quant["pitch_quantile"] == "Q1"].copy()
    df_q8 = df_quant[df_quant["pitch_quantile"] == f"Q{NUM_QUANTILES}"].copy()

    q1_median = df_q1["pitch_1"].median()
    q8_median = df_q8["pitch_1"].median()

    # Shift each Q1 sample toward Q8 median
    for _, row in df_q1.iterrows():
        shift_audio_gradually(
            audio_path=row["audio_file"],
            source_pitch=row["pitch_1"],
            target_pitch=row["pitch_1"] + (q8_median - q1_median),
            output_dir=OUTPUT_FOLDER,
            num_steps=NUM_SHIFT_STEPS,
            include_step0=INCLUDE_STEP0
        )



if __name__ == "__main__":
    main()