import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def calculate_and_plot_uncertainty(file_path):
    # 1. 读取数据
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"读取文件失败: {e}")
        return

    # 2. 定义误差参数 (User Defined)
    sigma_viewers = 0.015  # 1.5%
    sigma_era = 0.15       # 15%
    sigma_progress = 0.08  # 8%

    # 定义病毒传播系数误差逻辑
    def get_viral_error(season):
        if season in [28, 32]:
            return 0.20  # 20%
        elif season == 34:
            return 0.40  # 40%
        else:
            return 0.10  # 10%

    # 3. 逐行计算总误差
    # 应用误差函数
    df['sigma_viral'] = df['Season'].apply(get_viral_error)

    # 误差传播公式: sqrt(sum(squares))
    df['Total_RSE'] = np.sqrt(
        sigma_viewers**2 + 
        sigma_era**2 + 
        sigma_progress**2 + 
        df['sigma_viral']**2
    )

    # 4. 计算 95% 置信区间 (Z = 1.96)
    # 如果想用 1 sigma (68%)，改 z_score = 1.0
    z_score = 1.96 
    
    # Margin of Error (绝对误差值)
    df['MOE'] = df['DEE_Estimated_Votes_Millions'] * df['Total_RSE'] * z_score
    
    # 上下限
    df['Lower_Bound'] = (df['DEE_Estimated_Votes_Millions'] - df['MOE']).clip(lower=0)
    df['Upper_Bound'] = df['DEE_Estimated_Votes_Millions'] + df['MOE']

    # 5. 绘图
    plt.figure(figsize=(12, 6), dpi=150)
    sns.set(style="whitegrid")
    
    # 设置字体以兼容 PDF 导出
    plt.rcParams['pdf.fonttype'] = 42
    plt.rcParams['ps.fonttype'] = 42

    # 创建连续的时间轴索引
    df = df.sort_values(by=['Season', 'Episode'])
    df['Time_Index'] = range(len(df))

    # 绘制置信带 (阴影)
    plt.fill_between(
        df['Time_Index'],
        df['Lower_Bound'],
        df['Upper_Bound'],
        color='skyblue',
        alpha=0.5,
        label='95% Confidence Interval'
    )

    # 绘制均值线 (深色实线)
    plt.plot(
        df['Time_Index'],
        df['DEE_Estimated_Votes_Millions'],
        color='navy',
        linewidth=1.2,
        label='DEE Estimated Votes (Mean)'
    )

    # 设置 X 轴刻度 (只显示部分赛季标签，避免拥挤)
    season_starts = df.groupby('Season')['Time_Index'].min()
    tick_locs = season_starts[::3]  # 每3季显示一个标签
    tick_labels = season_starts.index[::3]
    
    plt.xticks(tick_locs, [f"S{int(s)}" for s in tick_labels], rotation=45)

    # 标注和美化
    # plt.title('Estimated DWTS Fan Votes with Uncertainty Bands (Detailed)', fontsize=14, fontweight='bold') # User previously asked to remove title in other plots, but here it's in their provided code. I'll keep it as provided unless asked otherwise, but generally academic plots drop title. Let's keep it as is from user snippet.
    # Actually, user snippet has title. I will keep it.
    # plt.title('Estimated DWTS Fan Votes with Uncertainty Bands (Detailed)', fontsize=14, fontweight='bold')
    plt.xlabel('Season', fontsize=12)
    plt.ylabel('Votes (Millions)', fontsize=12)
    plt.legend(loc='upper left')
    
    # 标注 S34 的巨大不确定性
    last_idx = df['Time_Index'].iloc[-1]
    # last_val = df['DEE_Estimated_Votes_Millions'].iloc[-1]
    last_upper = df['Upper_Bound'].iloc[-1]
    
    plt.annotate(f'S34 High Uncertainty\n(±{df["Total_RSE"].iloc[-1]:.1%})', 
                 xy=(last_idx, last_upper), 
                 xytext=(last_idx - 50, last_upper + 10),
                 arrowprops=dict(facecolor='red', arrowstyle='->'))

    plt.tight_layout()
    
    # === 添加输出 PDF 图片的部分 ===
    output_pdf = 'Uncertainty_Plot.pdf'
    plt.savefig(output_pdf, format='pdf', bbox_inches='tight')
    print(f"图片已保存至: {output_pdf}")
    
    plt.show()

    # 6. 打印部分结果供查阅
    print("计算结果示例 (S1 vs S34):")
    cols = ['Season', 'Episode', 'DEE_Estimated_Votes_Millions', 'Total_RSE', 'Lower_Bound', 'Upper_Bound']
    print(df[cols].head(3))
    print("...")
    print(df[cols].tail(3))
    
    return df

# 运行函数
df_result = calculate_and_plot_uncertainty('DEE_Estimates_Updated.csv')