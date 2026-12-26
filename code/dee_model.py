import pandas as pd
import numpy as np
import re

# ==========================================
# 1. 核心参数定义 (严格按照您的最新要求)
# ==========================================

def get_era_coefficient(season):
    """
    时代基础系数:
    S1 - S15  : 0.55
    S16 - S27 : 1.20
    S28 - S32 : 4.50
    S33 - S34 : 5.50
    """
    if season <= 15:
        return 0.6
    elif season <= 27:
        return 1.20
    elif season <= 32:
        return 4.1
    else: # S33, S34
        return 6

def get_viral_factor(season):
    """
    社会爆发因子:
    S28, S32 : 1.2
    S34      : 1.4
    其他     : 1.0
    """
    if season in [28, 32]:
        return 1.2
    elif season == 34:
        return 1.4
    else:
        return 1.0

def get_progression_factor(episode, total_eps):
    """
    赛程进度因子:
    总决赛 (最后一周)    : 1.0
    半决赛 (倒数第二周)  : 0.85
    常规赛 (其他)        : 0.60
    """
    if episode == total_eps:
        return 1.0
    elif episode == total_eps - 1:
        return 0.85
    else:
        return 0.60

# ==========================================
# 2. 数据处理与计算
# ==========================================

# 读取您的原始数据文件
input_file = '1-34.csv' 
df = pd.read_csv(input_file)

# 1. 清洗列名 (去除中文括号，如 "Viewers_Millions（观众人数）")
df.columns = [re.sub(r'[（\(].*?[）\)]', '', col).strip() for col in df.columns]

# 2. 确保收视率是数值格式
df['Viewers_Millions'] = pd.to_numeric(df['Viewers_Millions'], errors='coerce')

# 3. 预计算每个赛季的总集数 (用于定位总决赛和半决赛)
season_max_eps = df.groupby('Season')['Episode'].max().to_dict()

# 4. 应用模型计算
results = []
for idx, row in df.iterrows():
    s = row['Season']
    e = row['Episode']
    v = row['Viewers_Millions']
    
    # 如果没有收视率数据，填为空值
    if pd.isna(v):
        results.append(np.nan)
        continue
        
    mu = get_era_coefficient(s)
    gamma = get_viral_factor(s)
    total_eps = season_max_eps.get(s, 10) # 默认为10，防止报错
    delta = get_progression_factor(e, total_eps)
    
    # 公式: V = A * mu * delta * gamma
    vote = v * mu * delta * gamma
    results.append(vote)

# 5. 写入结果列
df['DEE_Estimated_Votes_Millions'] = results
df['DEE_Estimated_Votes_Millions'] = df['DEE_Estimated_Votes_Millions'].round(2)

# ==========================================
# 3. 导出 CSV
# ==========================================

output_file = 'DEE_Estimates_Updated.csv'
df.to_csv(output_file, index=False)

print(f"成功！文件已保存为: {output_file}")
print("前5行预览:")
print(df[['Season', 'Episode', 'DEE_Estimated_Votes_Millions']].head())
print("后5行预览:")
print(df[['Season', 'Episode', 'DEE_Estimated_Votes_Millions']].tail())