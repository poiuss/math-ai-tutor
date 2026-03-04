import pandas as pd
import random

DATA_PATH = 'data/processed/math_tutor_dataset.csv'

def get_units():
    df = pd.read_csv(DATA_PATH)
    return sorted(df['단원'].unique().tolist())

def get_problem_by_unit(unit_name):
    """선택한 단원에서 문제 하나를 무작위로 가져옵니다."""
    df = pd.read_csv(DATA_PATH)
    unit_df = df[df['단원'] == unit_name]
    
    if not unit_df.empty:
        # 무작위로 한 문제 선택
        sample = unit_df.sample(n=1).iloc[0]
        return sample.to_dict()
    return None