import pandas as pd
import numpy as np
import re
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

plt.rcParams['font.family'] = 'LXGW WenKai'
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

# 情绪评分体系（复制自 emotion.py）
emotion_scores = {
    '幸福': 3, '甜蜜': 3, '振奋': 3, '震撼': 3, '喜悦': 3, '梦幻': 3,
    '开心': 2, '愉快': 2, '兴奋': 2, '激动': 2, '满足': 2, '愉悦': 2,
    '成就感': 2, '舒畅': 2, '高兴': 2, '得意': 2, '爽快': 2, '治愈': 2,
    '温暖': 2, '暖心': 2, '温馨': 2, '欣慰': 2, '鼓舞': 2, '激励': 2,
    '期待': 1, '轻松': 1, '舒服': 1, '放松': 1, '安心': 1, '平和': 1,
    '幸运': 1, '庆幸': 1, '好奇': 1, '投入': 1, '沉浸': 1, '惬意': 1,
    '清爽': 1, '高效': 1, '喜欢': 1, '搞笑': 1, '好笑': 1, '如释重负': 1,
    '释然': 1, '欣赏': 1, '过瘾': 1, '专注': 1, '感谢': 1, '感激': 1,
    '佩服': 1, '鼓励': 1, '新奇': 1, '意外': 1,
    '平静': 0, '冷静': 0, '无语': 0, '迷茫': 0, '恍惚': 0, '沉迷': 0,
    '拖延': 0, '深思': 0, 'Claude': 0,
    '疲惫': -1, '疲倦': -1, '无奈': -1, '困惑': -1, '迷惘': -1, '纠结': -1,
    '紧张': -1, '急切': -1, '焦急': -1, '担心': -1, '懒散': -1, '无聊': -1,
    '可惜': -1, '遗憾': -1, '怀念': -1, '心疼': -1, '抱歉': -1, '低落': -1,
    '不爽': -1, '错愕': -1, '上头': -1,
    '焦虑': -2, '烦躁': -2, '失望': -2, '难受': -2, '沮丧': -2, '糟心': -2,
    '厌恶': -2, '后悔': -2, '懊恼': -2, '慌张': -2, '不安': -2, '郁闷': -2,
    '挫败': -2, '烦恼': -2, '反感': -2, '急躁': -2, '气愤': -2,
    '伤心': -3, '忧伤': -3, '颓废': -3, '心痛': -3,
    '头疼': -1, '恼火': -2, '满意': 2, '惊喜': 2, '感动': 2, '自信': 1,
    '疑惑': -1, '无力': -1, '怀疑': -1, '懵逼': -1, '幸亏': 1, '吐槽': -1,
    '同情': -1, '亢奋': 2, '惊讶': 1, '感概': -1, '尴尬': -1, '失落': -2,
    '舒适': 1, '暖暖': 2, '伤感': -2, '充实': 1, '窃喜': 2, '担忧': -2,
    '委屈': -1, '孤独': -1, '感慨': -1, '懊悔': -1, '生气': -2, '逃避': -1, '难过': -2,
    '不知道': 0, '梦境': 3,
}


def load_emotion_data(filepath: Path) -> pd.DataFrame:
    """加载情绪数据"""
    content = filepath.read_text(encoding='utf-8')
    blocks = re.split(r'\n---\s*\n', content)
    
    data = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        
        date_match = re.search(r'#\s*(\d{4}-\d{2}-\d{2})', block)
        if not date_match:
            continue
        
        date = date_match.group(1)
        emotions = re.findall(r'#([\u4e00-\u9fa5]+)', block)
        
        # 计算情绪分数
        score = 0
        valid_emotions = []
        for e in emotions:
            if e in emotion_scores:
                score += emotion_scores[e]
                valid_emotions.append(e)
        
        if valid_emotions:
            data.append({
                '日期': date,
                '情绪分数': score,
                '情绪标签': '、'.join(valid_emotions)
            })
    
    df = pd.DataFrame(data)
    df['日期'] = pd.to_datetime(df['日期'])
    return df


def load_achievement_data(filepath: Path) -> pd.DataFrame:
    """加载成就数据"""
    content = filepath.read_text(encoding='utf-8')
    blocks = re.split(r'\n---\s*\n', content)
    
    data = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        
        date_match = re.search(r'#\s*(\d{4}-\d{2}-\d{2})', block)
        if not date_match:
            continue
        
        date = date_match.group(1)
        
        # 统计成就条目数
        achievements = re.findall(r'^\d+\.\s*\S', block, re.MULTILINE)
        
        data.append({
            '日期': date,
            '成就数量': len(achievements)
        })
    
    df = pd.DataFrame(data)
    df['日期'] = pd.to_datetime(df['日期'])
    return df


def load_gratitude_data(filepath: Path) -> pd.DataFrame:
    """加载感恩数据"""
    content = filepath.read_text(encoding='utf-8')
    blocks = re.split(r'\n---\s*\n', content)
    
    data = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        
        date_match = re.search(r'#\s*(\d{4}-\d{2}-\d{2})', block)
        if not date_match:
            continue
        
        date = date_match.group(1)
        
        # 统计感恩条目数
        gratitudes = re.findall(r'^\d+\.\s*\S', block, re.MULTILINE)
        
        # 提取人物
        people = re.findall(r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]', block)
        display_names = []
        for p in people:
            if '|' in p:
                display_names.append(p.split('|')[1])
            else:
                display_names.append(p)
        
        data.append({
            '日期': date,
            '感恩数量': len(gratitudes),
            '感恩人物数': len(set(display_names))
        })
    
    df = pd.DataFrame(data)
    df['日期'] = pd.to_datetime(df['日期'])
    return df


def merge_data(emotion_df: pd.DataFrame, achievement_df: pd.DataFrame, 
               gratitude_df: pd.DataFrame) -> pd.DataFrame:
    """合并三个数据源"""
    # 以情绪数据为基准（通常最全）
    merged = emotion_df.copy()
    
    # 合并成就数据
    merged = merged.merge(achievement_df, on='日期', how='outer')
    
    # 合并感恩数据
    merged = merged.merge(gratitude_df, on='日期', how='outer')
    
    # 填充缺失值
    merged['情绪分数'] = merged['情绪分数'].fillna(0)
    merged['成就数量'] = merged['成就数量'].fillna(0)
    merged['感恩数量'] = merged['感恩数量'].fillna(0)
    merged['感恩人物数'] = merged['感恩人物数'].fillna(0)
    merged['情绪标签'] = merged['情绪标签'].fillna('')
    
    merged = merged.sort_values('日期').reset_index(drop=True)
    return merged


def analyze_correlation(df: pd.DataFrame):
    """分析相关性"""
    print("\n" + "="*70)
    print("三者关联分析")
    print("="*70)
    
    # 1. 基础统计
    print(f"\n数据覆盖: {df['日期'].min().strftime('%Y-%m-%d')} 至 {df['日期'].max().strftime('%Y-%m-%d')}")
    print(f"总记录天数: {len(df)} 天")
    
    # 2. 相关系数
    print("\n【相关性分析】")
    corr_emotion_achievement = df['情绪分数'].corr(df['成就数量'])
    corr_emotion_gratitude = df['情绪分数'].corr(df['感恩数量'])
    corr_achievement_gratitude = df['成就数量'].corr(df['感恩数量'])
    
    print(f"情绪分数 vs 成就数量: {corr_emotion_achievement:.3f} {'(正相关)' if corr_emotion_achievement > 0 else '(负相关)'}")
    print(f"情绪分数 vs 感恩数量: {corr_emotion_gratitude:.3f} {'(正相关)' if corr_emotion_gratitude > 0 else '(负相关)'}")
    print(f"成就数量 vs 感恩数量: {corr_achievement_gratitude:.3f} {'(正相关)' if corr_achievement_gratitude > 0 else '(负相关)'}")
    
    # 3. 高情绪日的成就表现
    print("\n【高情绪日分析】（情绪分数 > 3）")
    high_emotion = df[df['情绪分数'] > 3]
    print(f"高情绪天数: {len(high_emotion)} 天")
    print(f"高情绪日平均成就数: {high_emotion['成就数量'].mean():.2f} (总体平均: {df['成就数量'].mean():.2f})")
    print(f"高情绪日平均感恩数: {high_emotion['感恩数量'].mean():.2f} (总体平均: {df['感恩数量'].mean():.2f})")
    
    # 4. 低情绪日的表现
    print("\n【低情绪日分析】（情绪分数 < 0）")
    low_emotion = df[df['情绪分数'] < 0]
    print(f"低情绪天数: {len(low_emotion)} 天")
    print(f"低情绪日平均成就数: {low_emotion['成就数量'].mean():.2f}")
    print(f"低情绪日平均感恩数: {low_emotion['感恩数量'].mean():.2f}")
    
    # 5. 高成就日的情绪
    print("\n【高成就日分析】（成就数量 >= 5）")
    high_achievement = df[df['成就数量'] >= 5]
    print(f"高成就天数: {len(high_achievement)} 天")
    print(f"高成就日平均情绪分数: {high_achievement['情绪分数'].mean():.2f} (总体平均: {df['情绪分数'].mean():.2f})")
    
    # 6. 高感恩日的情绪
    print("\n【高感恩日分析】（感恩数量 >= 3）")
    high_gratitude = df[df['感恩数量'] >= 3]
    print(f"高感恩天数: {len(high_gratitude)} 天")
    print(f"高感恩日平均情绪分数: {high_gratitude['情绪分数'].mean():.2f}")
    
    # 7. 统计检验
    print("\n【统计显著性检验】")
    if len(high_emotion) > 5 and len(df[df['情绪分数'] <= 3]) > 5:
        t_stat, p_value = stats.ttest_ind(
            high_emotion['成就数量'], 
            df[df['情绪分数'] <= 3]['成就数量']
        )
        print(f"高情绪 vs 普通情绪日的成就差异: t={t_stat:.3f}, p={p_value:.3f}")
        if p_value < 0.05:
            print("  -> 差异显著 (p < 0.05)")
        else:
            print("  -> 差异不显著")


def plot_correlation(df: pd.DataFrame):
    """绘制关联分析图表"""
    fig = plt.figure(figsize=(18, 12))
    
    # 1. 三者趋势对比
    ax1 = plt.subplot(2, 3, 1)
    ax1_twin = ax1.twinx()
    ax1_triple = ax1.twinx()
    ax1_triple.spines['right'].set_position(('outward', 60))
    
    line1 = ax1.plot(df['日期'], df['情绪分数'], 'b-', label='情绪分数', alpha=0.7)
    line2 = ax1_twin.plot(df['日期'], df['成就数量'], 'g-', label='成就数量', alpha=0.7)
    line3 = ax1_triple.plot(df['日期'], df['感恩数量'], 'r-', label='感恩数量', alpha=0.7)
    
    ax1.set_xlabel('日期')
    ax1.set_ylabel('情绪分数', color='b')
    ax1_twin.set_ylabel('成就数量', color='g')
    ax1_triple.set_ylabel('感恩数量', color='r')
    ax1.set_title('三者趋势对比')
    
    # 合并图例
    lines = line1 + line2 + line3
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper left')
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # 2. 散点图：情绪 vs 成就
    ax2 = plt.subplot(2, 3, 2)
    ax2.scatter(df['情绪分数'], df['成就数量'], alpha=0.5, c='blue', edgecolors='black')
    z = np.polyfit(df['情绪分数'], df['成就数量'], 1)
    p = np.poly1d(z)
    ax2.plot(df['情绪分数'].sort_values(), p(df['情绪分数'].sort_values()), "r--", alpha=0.8)
    ax2.set_xlabel('情绪分数')
    ax2.set_ylabel('成就数量')
    ax2.set_title(f'情绪 vs 成就 (r={df["情绪分数"].corr(df["成就数量"]):.3f})')
    ax2.grid(True, alpha=0.3)
    
    # 3. 散点图：情绪 vs 感恩
    ax3 = plt.subplot(2, 3, 3)
    ax3.scatter(df['情绪分数'], df['感恩数量'], alpha=0.5, c='green', edgecolors='black')
    z = np.polyfit(df['情绪分数'], df['感恩数量'], 1)
    p = np.poly1d(z)
    ax3.plot(df['情绪分数'].sort_values(), p(df['情绪分数'].sort_values()), "r--", alpha=0.8)
    ax3.set_xlabel('情绪分数')
    ax3.set_ylabel('感恩数量')
    ax3.set_title(f'情绪 vs 感恩 (r={df["情绪分数"].corr(df["感恩数量"]):.3f})')
    ax3.grid(True, alpha=0.3)
    
    # 4. 热力图：星期 vs 月份的情绪均值
    ax4 = plt.subplot(2, 3, 4)
    df['星期'] = df['日期'].dt.dayofweek
    df['月份'] = df['日期'].dt.month
    pivot = df.pivot_table(values='情绪分数', index='星期', columns='月份', aggfunc='mean')
    sns.heatmap(pivot, annot=True, fmt='.1f', cmap='RdYlGn', center=0, ax=ax4)
    ax4.set_yticklabels(['周一', '周二', '周三', '周四', '周五', '周六', '周日'], rotation=0)
    ax4.set_title('情绪热力图（星期 vs 月份）')
    
    # 5. 箱线图：不同成就数量的情绪分布
    ax5 = plt.subplot(2, 3, 5)
    # 分组
    df['成就分组'] = pd.cut(df['成就数量'], bins=[0, 2, 4, 6, 10], 
                          labels=['1-2件', '3-4件', '5-6件', '7件+'], include_lowest=True)
    df.boxplot(column='情绪分数', by='成就分组', ax=ax5)
    ax5.set_xlabel('每日成就数')
    ax5.set_ylabel('情绪分数')
    ax5.set_title('不同成就数量区间的情绪分布')
    plt.suptitle('')
    
    # 6. 三维气泡图
    ax6 = plt.subplot(2, 3, 6)
    scatter = ax6.scatter(df['情绪分数'], df['成就数量'], 
                         s=df['感恩数量']*50,  # 感恩数量决定气泡大小
                         c=df['感恩数量'], cmap='YlOrRd', 
                         alpha=0.6, edgecolors='black')
    ax6.set_xlabel('情绪分数')
    ax6.set_ylabel('成就数量')
    ax6.set_title('情绪-成就-感恩三维关系\n(气泡大小=感恩数量)')
    plt.colorbar(scatter, ax=ax6, label='感恩数量')
    ax6.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('correlation_analysis.png', dpi=300, bbox_inches='tight')
    print("\n图表已保存为 correlation_analysis.png")


def main():
    root = Path(__file__).parent
    
    # 加载数据
    print("正在加载数据...")
    emotion_df = load_emotion_data(root / '情绪_merged.md')
    achievement_df = load_achievement_data(root / '成就_merged.md')
    gratitude_df = load_gratitude_data(root / '感恩_merged.md')
    
    print(f"情绪数据: {len(emotion_df)} 天")
    print(f"成就数据: {len(achievement_df)} 天")
    print(f"感恩数据: {len(gratitude_df)} 天")
    
    # 合并数据
    merged_df = merge_data(emotion_df, achievement_df, gratitude_df)
    
    # 分析
    analyze_correlation(merged_df)
    
    # 绘图
    plot_correlation(merged_df)
    
    # 保存Excel
    excel_data = merged_df[['日期', '情绪分数', '成就数量', '感恩数量', '感恩人物数', '情绪标签']].copy()
    excel_data['日期'] = excel_data['日期'].dt.strftime('%Y-%m-%d')
    excel_data.to_excel("correlation_data.xlsx", index=False)
    print("\n数据已保存到 correlation_data.xlsx")


if __name__ == '__main__':
    main()
