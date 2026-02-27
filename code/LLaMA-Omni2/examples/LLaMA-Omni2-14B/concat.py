import pandas as pd

files = [
    f"/p/project1/westai0056/code/cache_dir/LLaMA-Omni2/examples/LLaMA-Omni2-14B/answers_part{i}.csv"
    for i in range(1, 9)
]

df = pd.concat(
    (pd.read_csv(f) for f in files),
    ignore_index=True
)

df.to_csv("/p/project1/westai0056/code/cache_dir/LLaMA-Omni2/examples/LLaMA-Omni2-14B/llama-omni2.csv")
