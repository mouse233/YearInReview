import pandas as pd
import numpy as np
import re
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import calendar

# 设置中文字体和样式
plt.rcParams['font.family'] = 'LXGW WenKai'
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")
sns.set_palette("husl")

# 1. 定义情绪词汇和分数的映射
emotion_scores = {
    # 强烈正向 (+3)
    '幸福': 3, '甜蜜': 3, '振奋': 3, '震撼': 3, '喜悦': 3, '梦幻': 3,
    # 明显正向 (+2)
    '开心': 2, '愉快': 2, '兴奋': 2, '激动': 2, '满足': 2, '愉悦': 2,
    '成就感': 2, '舒畅': 2, '高兴': 2, '得意': 2, '爽快': 2, '治愈': 2,
    '温暖': 2, '暖心': 2, '温馨': 2, '欣慰': 2, '鼓舞': 2, '激励': 2,
    # 轻度正向 (+1)
    '期待': 1, '轻松': 1, '舒服': 1, '放松': 1, '安心': 1, '平和': 1,
    '幸运': 1, '庆幸': 1, '好奇': 1, '投入': 1, '沉浸': 1, '惬意': 1,
    '清爽': 1, '高效': 1, '喜欢': 1, '搞笑': 1, '好笑': 1, '如释重负': 1,
    '释然': 1, '欣赏': 1, '过瘾': 1, '专注': 1, '感谢': 1, '感激': 1,
    '佩服': 1, '鼓励': 1, '新奇': 1,
    # 中性 (0)
    '平静': 0, '冷静': 0, '无语': 0, '迷茫': 0, '恍惚': 0, '沉迷': 0,
    '拖延': 0, '深思': 0, 'Claude': 0,
    # 轻度负向 (-1)
    '疲惫': -1, '疲倦': -1, '无奈': -1, '困惑': -1, '迷惘': -1, '纠结': -1,
    '紧张': -1, '急切': -1, '焦急': -1, '担心': -1, '懒散': -1, '无聊': -1,
    '可惜': -1, '遗憾': -1, '心疼': -1, '抱歉': -1, '低落': -1, '不爽': -1,
    # 明显负向 (-2)
    '焦虑': -2, '烦躁': -2, '失望': -2, '难受': -2, '沮丧': -2, '糟心': -2,
    '厌恶': -2, '后悔': -2, '懊恼': -2, '慌张': -2, '不安': -2, '郁闷': -2,
    '挫败': -2, '烦恼': -2, '反感': -2, '急躁': -2, '气愤': -2, '难过': -2,
    '生气': -2, '愤怒': -2,
    # 强烈负向 (-3)
    '伤心': -3, '忧伤': -3, '颓废': -3, '心痛': -3, '崩溃': -3, '绝望': -3,
    # 其他补充词汇
    '头疼': -1, '恼火': -2, '满意': 2, '惊喜': 2, '感动': 2, '自信': 1,
    '疑惑': -1, '无力': -1, '怀疑': -1, '懵逼': -1, '幸亏': 1, '吐槽': -1,
    '同情': -1, '亢奋': 2, '惊讶': 1, '感概': -1, '尴尬': -1, '失落': -2,
    '舒适': 1, '暖暖': 2, '伤感': -2, '充实': 1, '窃喜': 2, '担忧': -2,
    '委屈': -1, '孤独': -1, '感慨': -1, '懊悔': -1, '生气': -2, '逃避': -1, '难过': -2,
    '不知道': 0, '梦境': 3, '上头': -1, '意外': 1, '错愕': -1, '怀念': -1,
}


def extract_emotions_from_merged_md(filepath: Path) -> tuple[pd.DataFrame, set]:
    """
    从合并后的 Markdown 文件中提取日期和情绪标签
    
    格式:
    # YYYY-MM-DD
    
    - 内容 #情绪标签1 #情绪标签2
    - 内容 #情绪标签3
    
    ---
    
    返回: (DataFrame, 新标签集合)
    """
    if not filepath.exists():
        raise FileNotFoundError(f"找不到文件: {filepath}")
    
    content = filepath.read_text(encoding='utf-8')
    
    # 分割成各个日期的块（以 --- 分隔）
    blocks = re.split(r'\n---\s*\n', content)
    
    data = []
    all_new_emotions = set()  # 收集所有新标签
    
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        
        # 提取日期: # YYYY-MM-DD
        date_match = re.search(r'#\s*(\d{4}-\d{2}-\d{2})', block)
        if not date_match:
            continue
        
        date = date_match.group(1)
        
        # 提取所有情绪标签: #标签名
        # 匹配 #后面跟着中文字符，直到遇到空格、标点或其他非中文字符
        emotions = re.findall(r'#([\u4e00-\u9fa5]+)', block)
        
        if emotions:
            # 去重并保持顺序，同时检查新标签
            seen = set()
            valid_emotions = []
            for e in emotions:
                if e not in seen:
                    seen.add(e)
                    if e in emotion_scores:
                        valid_emotions.append(e)
                    else:
                        all_new_emotions.add(e)
            
            if valid_emotions:
                data.append({
                    '日期': date,
                    '心情标签': '、'.join(valid_emotions)
                })
    
    df = pd.DataFrame(data)
    return df, all_new_emotions


def main():
    # 从合并后的 Markdown 文件提取数据
    merged_file = Path(__file__).parent / '情绪_merged.md'
    
    print(f"正在读取: {merged_file}")
    df, new_emotions = extract_emotions_from_merged_md(merged_file)
    
    # 检查是否有新标签
    if new_emotions:
        print("\n" + "!" * 50)
        print("发现新的情绪标签，请添加到 emotion_scores 中：")
        print("!" * 50)
        for emotion in sorted(new_emotions):
            print(f"  - '{emotion}': 0,  # 请手动设置分数")
        print("!" * 50)
        print("请先将上述标签添加到脚本中的 emotion_scores 字典后，再重新运行。\n")
        return
    
    if df.empty:
        print("未找到任何情绪数据")
        return
    
    print(f"成功提取 {len(df)} 天的情绪记录")
    
    # 转换日期格式
    df['日期'] = pd.to_datetime(df['日期'])
    df = df.sort_values('日期').reset_index(drop=True)
    
    # 计算每日情绪分数
    scores = []
    for index, row in df.iterrows():
        emotions_str = str(row['心情标签']).strip()
        daily_score = 0
        if emotions_str and emotions_str != 'nan':
            emotions = [e.strip() for e in emotions_str.split('、') if e.strip()]
            for emotion in emotions:
                score = emotion_scores.get(emotion, None)
                if score is not None:
                    daily_score += score
        scores.append(daily_score)
    
    df['情绪分数'] = scores
    df['月份'] = df['日期'].dt.month
    df['星期'] = df['日期'].dt.dayofweek  # 0=周一, 6=周日
    
    # 计算累积分数
    df['累积分数'] = df['情绪分数'].cumsum()
    
    # 创建图表
    fig = plt.figure(figsize=(20, 12))
    
    # 1. 情绪趋势折线图
    ax1 = plt.subplot(2, 3, 1)
    ax1.plot(df['日期'], df['情绪分数'], marker='o', markersize=3, linewidth=1.5, color='#2E86AB')
    ax1.axhline(y=df['情绪分数'].mean(), color='red', linestyle='--', linewidth=1.5, 
                label=f'平均分: {df["情绪分数"].mean():.2f}')
    ax1.axhline(y=0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
    ax1.fill_between(df['日期'], 0, df['情绪分数'], 
                      where=(df['情绪分数'] >= 0), alpha=0.3, color='green', label='正面情绪')
    ax1.fill_between(df['日期'], 0, df['情绪分数'], 
                      where=(df['情绪分数'] < 0), alpha=0.3, color='red', label='负面情绪')
    ax1.set_xlabel('日期', fontsize=11)
    ax1.set_ylabel('情绪分数', fontsize=11)
    ax1.set_title('2025年情绪趋势图', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=9)
    ax1.grid(True, alpha=0.3)
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # 2. 按月份的箱线图
    ax2 = plt.subplot(2, 3, 2)
    month_data = [df[df['月份'] == i]['情绪分数'].values for i in range(1, 13)]
    bp = ax2.boxplot(month_data, labels=[f'{i}月' for i in range(1, 13)], 
                      patch_artist=True, showmeans=True)
    for patch in bp['boxes']:
        patch.set_facecolor('#A8DADC')
        patch.set_alpha(0.7)
    ax2.axhline(y=0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
    ax2.set_xlabel('月份', fontsize=11)
    ax2.set_ylabel('情绪分数', fontsize=11)
    ax2.set_title('各月份情绪分布（箱线图）', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')
    
    # 3. 情绪分数分布直方图
    ax3 = plt.subplot(2, 3, 3)
    ax3.hist(df['情绪分数'], bins=20, edgecolor='black', color='#F4A261', alpha=0.7)
    ax3.axvline(x=df['情绪分数'].mean(), color='red', linestyle='--', linewidth=2, 
                label=f'平均: {df["情绪分数"].mean():.2f}')
    ax3.axvline(x=df['情绪分数'].median(), color='blue', linestyle='--', linewidth=2, 
                label=f'中位数: {df["情绪分数"].median():.2f}')
    ax3.set_xlabel('情绪分数', fontsize=11)
    ax3.set_ylabel('天数', fontsize=11)
    ax3.set_title('情绪分数分布直方图', fontsize=14, fontweight='bold')
    ax3.legend(fontsize=9)
    ax3.grid(True, alpha=0.3, axis='y')
    
    # 4. 按星期几的平均分柱状图
    ax4 = plt.subplot(2, 3, 4)
    weekday_avg = df.groupby('星期')['情绪分数'].mean()
    weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    colors = ['#E63946' if x < 0 else '#06D6A0' for x in weekday_avg.values]
    bars = ax4.bar(weekday_names, weekday_avg.values, color=colors, alpha=0.7, edgecolor='black')
    ax4.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax4.set_xlabel('星期', fontsize=11)
    ax4.set_ylabel('平均情绪分数', fontsize=11)
    ax4.set_title('按星期几的平均情绪分数', fontsize=14, fontweight='bold')
    ax4.grid(True, alpha=0.3, axis='y')
    # 在柱状图上标注数值
    for i, bar in enumerate(bars):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height,
                 f'{height:.2f}',
                 ha='center', va='bottom' if height >= 0 else 'top', fontsize=9)
    
    # 5. 累积情绪曲线
    ax5 = plt.subplot(2, 3, 5)
    ax5.plot(df['日期'], df['累积分数'], linewidth=2, color='#9D4EDD')
    ax5.fill_between(df['日期'], 0, df['累积分数'], alpha=0.3, color='#9D4EDD')
    ax5.set_xlabel('日期', fontsize=11)
    ax5.set_ylabel('累积情绪分数', fontsize=11)
    ax5.set_title('累积情绪曲线', fontsize=14, fontweight='bold')
    ax5.grid(True, alpha=0.3)
    plt.setp(ax5.xaxis.get_majorticklabels(), rotation=45, ha='right')
    # 标注起点和终点
    ax5.scatter(df['日期'].iloc[0], df['累积分数'].iloc[0], color='green', s=100, zorder=5)
    ax5.scatter(df['日期'].iloc[-1], df['累积分数'].iloc[-1], color='red', s=100, zorder=5)
    ax5.text(df['日期'].iloc[-1], df['累积分数'].iloc[-1], 
             f'  总计: {df["累积分数"].iloc[-1]:.0f}', 
             fontsize=10, va='center')
    
    # 6. 热力日历图
    ax6 = plt.subplot(2, 3, 6)
    
    # 准备热力图数据
    df_heatmap = df.copy()
    df_heatmap['week'] = df_heatmap['日期'].dt.isocalendar().week
    df_heatmap['dayofweek'] = df_heatmap['日期'].dt.dayofweek
    
    # 创建矩阵
    weeks = df_heatmap['week'].unique()
    heatmap_data = np.full((7, len(weeks)), np.nan)
    
    for idx, row in df_heatmap.iterrows():
        week_idx = np.where(weeks == row['week'])[0][0]
        day_idx = row['dayofweek']
        heatmap_data[day_idx, week_idx] = row['情绪分数']
    
    # 绘制热力图
    im = ax6.imshow(heatmap_data, cmap='RdYlGn', aspect='auto', vmin=-6, vmax=6)
    ax6.set_yticks(range(7))
    ax6.set_yticklabels(['周一', '周二', '周三', '周四', '周五', '周六', '周日'])
    ax6.set_xlabel('周数', fontsize=11)
    ax6.set_title('情绪热力日历图', fontsize=14, fontweight='bold')
    plt.colorbar(im, ax=ax6, label='情绪分数')
    
    # 调整布局
    plt.tight_layout()
    plt.savefig('emotion_analysis.png', dpi=300, bbox_inches='tight')
    print("图表已保存为 emotion_analysis.png")
    
    # 打印统计信息
    print("\n" + "="*50)
    print("情绪数据统计摘要")
    print("="*50)
    print(f"\n数据时间范围: {df['日期'].min().strftime('%Y-%m-%d')} 至 {df['日期'].max().strftime('%Y-%m-%d')}")
    print(f"总记录天数: {len(df)} 天")
    print(f"\n情绪分数统计:")
    print(f"   - 平均分: {df['情绪分数'].mean():.2f}")
    print(f"   - 中位数: {df['情绪分数'].median():.2f}")
    print(f"   - 标准差: {df['情绪分数'].std():.2f}")
    print(f"   - 最高分: {df['情绪分数'].max():.0f} (日期: {df.loc[df['情绪分数'].idxmax(), '日期'].strftime('%Y-%m-%d')})")
    print(f"   - 最低分: {df['情绪分数'].min():.0f} (日期: {df.loc[df['情绪分数'].idxmin(), '日期'].strftime('%Y-%m-%d')})")
    print(f"   - 累积总分: {df['情绪分数'].sum():.0f}")
    
    print(f"\n情绪倾向:")
    positive_days = len(df[df['情绪分数'] > 0])
    neutral_days = len(df[df['情绪分数'] == 0])
    negative_days = len(df[df['情绪分数'] < 0])
    print(f"   - 正面情绪天数: {positive_days} 天 ({positive_days/len(df)*100:.1f}%)")
    print(f"   - 中性情绪天数: {neutral_days} 天 ({neutral_days/len(df)*100:.1f}%)")
    print(f"   - 负面情绪天数: {negative_days} 天 ({negative_days/len(df)*100:.1f}%)")
    
    print(f"\n按月份统计:")
    for month in range(1, 13):
        month_df = df[df['月份'] == month]
        if len(month_df) > 0:
            print(f"   - {month}月: 平均分 {month_df['情绪分数'].mean():.2f}, "
                  f"记录 {len(month_df)} 天, "
                  f"范围 [{month_df['情绪分数'].min():.0f}, {month_df['情绪分数'].max():.0f}]")
    
    print(f"\n按星期统计:")
    weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    for day in range(7):
        day_df = df[df['星期'] == day]
        if len(day_df) > 0:
            print(f"   - {weekday_names[day]}: 平均分 {day_df['情绪分数'].mean():.2f}, "
                  f"记录 {len(day_df)} 天")
    
    print(f"\n情绪波动:")
    df['情绪变化'] = df['情绪分数'].diff()
    max_increase = df['情绪变化'].max()
    max_decrease = df['情绪变化'].min()
    max_increase_date = df.loc[df['情绪变化'].idxmax(), '日期'].strftime('%Y-%m-%d')
    max_decrease_date = df.loc[df['情绪变化'].idxmin(), '日期'].strftime('%Y-%m-%d')
    print(f"   - 最大单日上升: {max_increase:.0f} 分 (日期: {max_increase_date})")
    print(f"   - 最大单日下降: {max_decrease:.0f} 分 (日期: {max_decrease_date})")
    
    # 连续正面/负面天数
    consecutive_positive = 0
    consecutive_negative = 0
    max_consecutive_positive = 0
    max_consecutive_negative = 0
    
    for score in df['情绪分数']:
        if score > 0:
            consecutive_positive += 1
            consecutive_negative = 0
            max_consecutive_positive = max(max_consecutive_positive, consecutive_positive)
        elif score < 0:
            consecutive_negative += 1
            consecutive_positive = 0
            max_consecutive_negative = max(max_consecutive_negative, consecutive_negative)
        else:
            consecutive_positive = 0
            consecutive_negative = 0
    
    print(f"\n连续记录:")
    print(f"   - 最长连续正面情绪: {max_consecutive_positive} 天")
    print(f"   - 最长连续负面情绪: {max_consecutive_negative} 天")
    
    print("\n" + "="*50)
    print("分析完成！图表已保存。")
    print("="*50)
    
    # 同时保存Excel文件
    excel_data = df[['日期', '心情标签', '情绪分数', '月份', '星期', '累积分数']].copy()
    excel_data['星期名称'] = excel_data['星期'].map({
        0: '周一', 1: '周二', 2: '周三', 3: '周四', 
        4: '周五', 5: '周六', 6: '周日'
    })
    excel_data.to_excel("emotion_scores.xlsx", index=False, sheet_name="情绪分数")
    print("\nExcel文件也已保存: emotion_scores.xlsx")


if __name__ == '__main__':
    main()
