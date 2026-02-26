import pandas as pd
import numpy as np
import re
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter

plt.rcParams['font.family'] = 'LXGW WenKai'
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

# 感恩对象类型分类
GRATITUDE_CATEGORIES = {
    '家人亲人': ['妈妈', '爸爸', '父母', '家人', '亲人', '奶奶', '爷爷'],
    '朋友同事': ['朋友', '同事', '同学', '室友'],
    '导师老师': ['老师', '导师', '教练'],
    '工具技术': ['Claude', 'GPT', 'AI', 'Obsidian', '脚本', '工具', '技术'],
    '生活体验': ['美食', '天气', '风景', '电影', '游戏', '音乐'],
    '自我成长': ['自己', '坚持', '努力', '进步'],
}

PERSON_PATTERN = r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]'


def parse_gratitude(filepath: Path) -> list[dict]:
    """解析感恩文件"""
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
        
        # 提取感恩条目
        items = []
        for line in block.split('\n'):
            line = line.strip()
            if re.match(r'^\d+\.\s*', line):
                content_text = re.sub(r'^\d+\.\s*', '', line)
                if content_text:
                    items.append(content_text)
        
        if items:
            data.append({
                '日期': date,
                '感恩数量': len(items),
                '感恩列表': items,
                '原始文本': '\n'.join(items)
            })
    
    return data


def analyze_gratitude(data: list[dict]) -> tuple[pd.DataFrame, list, list]:
    """分析感恩数据"""
    df = pd.DataFrame(data)
    df['日期'] = pd.to_datetime(df['日期'])
    df['月份'] = df['日期'].dt.month
    df['星期'] = df['日期'].dt.dayofweek
    
    all_people = []
    for idx, row in df.iterrows():
        text = row['原始文本']
        people = re.findall(PERSON_PATTERN, text)
        display_names = []
        for p in people:
            if '|' in p:
                display_names.append(p.split('|')[1])
            else:
                display_names.append(p)
        all_people.extend(display_names)
        df.at[idx, '提及人物'] = '、'.join(display_names) if display_names else ''
    
    return df, all_people


def plot_gratitude(df: pd.DataFrame, all_people: list):
    """绘制感恩分析图表"""
    fig = plt.figure(figsize=(16, 10))
    
    # 1. 每日感恩数量趋势
    ax1 = plt.subplot(2, 3, 1)
    ax1.plot(df['日期'], df['感恩数量'], marker='o', markersize=3, linewidth=1, color='#e74c3c', alpha=0.7)
    ax1.axhline(y=df['感恩数量'].mean(), color='red', linestyle='--', 
                label=f'平均: {df["感恩数量"].mean():.1f}条/天')
    ax1.fill_between(df['日期'], 0, df['感恩数量'], alpha=0.3, color='#e74c3c')
    ax1.set_xlabel('日期')
    ax1.set_ylabel('感恩数量')
    ax1.set_title('每日感恩数量趋势')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # 2. 月度感恩统计
    ax2 = plt.subplot(2, 3, 2)
    monthly = df.groupby('月份')['感恩数量'].sum()
    months = range(1, 13)
    totals = [monthly.get(m, 0) for m in months]
    bars = ax2.bar([f'{m}月' for m in months], totals, color='#3498db', alpha=0.7, edgecolor='black')
    ax2.set_xlabel('月份')
    ax2.set_ylabel('感恩总数')
    ax2.set_title('月度感恩统计')
    ax2.grid(True, alpha=0.3, axis='y')
    for bar in bars:
        if bar.get_height() > 0:
            ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height(),
                     f'{int(bar.get_height())}', ha='center', va='bottom', fontsize=9)
    
    # 3. 高频感恩对象 Top 10
    ax3 = plt.subplot(2, 3, 3)
    if all_people:
        person_counter = Counter(all_people)
        top_people = person_counter.most_common(10)
        names, counts = zip(*top_people)
        bars = ax3.barh(range(len(names)), counts, color='#2ecc71', alpha=0.7, edgecolor='black')
        ax3.set_yticks(range(len(names)))
        ax3.set_yticklabels(names)
        ax3.invert_yaxis()
        ax3.set_xlabel('提及次数')
        ax3.set_title('高频感恩对象 Top 10')
        ax3.grid(True, alpha=0.3, axis='x')
    
    # 4. 感恩数量分布
    ax4 = plt.subplot(2, 3, 4)
    ax4.hist(df['感恩数量'], bins=range(1, df['感恩数量'].max()+2), 
             edgecolor='black', color='#9b59b6', alpha=0.7, align='left')
    ax4.axvline(x=df['感恩数量'].mean(), color='red', linestyle='--', linewidth=2,
                label=f'平均: {df["感恩数量"].mean():.1f}')
    ax4.set_xlabel('每日感恩数')
    ax4.set_ylabel('天数')
    ax4.set_title('每日感恩数量分布')
    ax4.legend()
    ax4.grid(True, alpha=0.3, axis='y')
    
    # 5. 星期分布
    ax5 = plt.subplot(2, 3, 5)
    weekday_avg = df.groupby('星期')['感恩数量'].mean()
    weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    colors = ['#f39c12' if x >= df['感恩数量'].mean() else '#95a5a6' for x in weekday_avg.values]
    bars = ax5.bar(weekday_names, weekday_avg.values, color=colors, alpha=0.7, edgecolor='black')
    ax5.axhline(y=df['感恩数量'].mean(), color='red', linestyle='--', label=f'平均: {df["感恩数量"].mean():.1f}')
    ax5.set_xlabel('星期')
    ax5.set_ylabel('平均感恩数')
    ax5.set_title('按星期的平均感恩数')
    ax5.legend()
    ax5.grid(True, alpha=0.3, axis='y')
    
    # 6. 累计感恩曲线
    ax6 = plt.subplot(2, 3, 6)
    df_sorted = df.sort_values('日期')
    cumulative = df_sorted['感恩数量'].cumsum()
    ax6.plot(df_sorted['日期'], cumulative, linewidth=2, color='#1abc9c')
    ax6.fill_between(df_sorted['日期'], 0, cumulative, alpha=0.3, color='#1abc9c')
    ax6.set_xlabel('日期')
    ax6.set_ylabel('累计感恩数')
    ax6.set_title('累计感恩曲线')
    ax6.grid(True, alpha=0.3)
    plt.setp(ax6.xaxis.get_majorticklabels(), rotation=45, ha='right')
    ax6.text(df_sorted['日期'].iloc[-1], cumulative.iloc[-1], 
             f' 总计: {cumulative.iloc[-1]}', fontsize=10, va='center')
    
    plt.tight_layout()
    plt.savefig('gratitude_analysis.png', dpi=300, bbox_inches='tight')
    print("图表已保存为 gratitude_analysis.png")


def main():
    filepath = Path(__file__).parent / '感恩_merged.md'
    
    if not filepath.exists():
        print(f"找不到文件: {filepath}")
        return
    
    print(f"正在读取: {filepath}")
    data = parse_gratitude(filepath)
    
    if not data:
        print("未找到任何感恩数据")
        return
    
    print(f"成功提取 {len(data)} 天的感恩记录")
    
    df, all_people = analyze_gratitude(data)
    
    # 输出统计
    print("\n" + "="*60)
    print("感恩数据统计摘要")
    print("="*60)
    print(f"\n数据时间范围: {df['日期'].min().strftime('%Y-%m-%d')} 至 {df['日期'].max().strftime('%Y-%m-%d')}")
    print(f"总记录天数: {len(df)} 天")
    print(f"总感恩数: {df['感恩数量'].sum()} 条")
    print(f"日均感恩: {df['感恩数量'].mean():.2f} 条")
    
    print(f"\n高频感恩对象 Top 10:")
    person_counter = Counter(all_people)
    for person, count in person_counter.most_common(10):
        print(f"  - {person}: {count} 次")
    
    print(f"\n月度统计:")
    monthly = df.groupby('月份')['感恩数量'].sum().sort_index()
    for month, total in monthly.items():
        days = df[df['月份'] == month].shape[0]
        print(f"  - {month}月: {total} 条 (记录 {days} 天)")
    
    print("\n" + "="*60)
    
    # 绘制图表
    plot_gratitude(df, all_people)
    
    # 保存Excel
    excel_data = df[['日期', '感恩数量', '提及人物']].copy()
    excel_data['日期'] = excel_data['日期'].dt.strftime('%Y-%m-%d')
    excel_data.to_excel("gratitude_stats.xlsx", index=False)
    print("\nExcel文件已保存: gratitude_stats.xlsx")


if __name__ == '__main__':
    main()
