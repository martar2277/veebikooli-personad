import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

import pandas as pd
from src.persona_clusterer import PersonaClusterer
from src.utils.config import load_config

config = load_config()
clusterer = PersonaClusterer(config)

profiles_df = pd.read_csv('output/personas.csv')
responses_df = pd.read_json('output/responses_long.jsonl', lines=True)

print('About to call cluster()...')
clustered_df, optimal_k = clusterer.cluster(
    profiles_df,
    responses_df,
    output_dir='output'
)
print(f'Done! optimal_k={optimal_k}')
