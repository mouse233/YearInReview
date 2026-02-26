# AGENTS.md - Year In Review

本文档为 AI 编程助手提供项目背景、架构和操作指南。

---

## 项目概述

这是一个**个人年度数据分析系统**，用于记录和管理日常生活中的感恩事项、情绪状态和成就记录。项目采用 Markdown 格式存储，使用 Python 脚本进行数据处理和可视化分析，特别适合年终总结和个人成长追踪。

> **隐私说明**：原始日记文件（`日记/YYYY-MM-DD.md`）因涉及隐私**已被移除**，仅保留处理后的结构化数据和统计分析脚本。本地使用时需自行创建 `日记/` 目录并按格式记录。

### 核心功能

1. **三维度日记记录**：每天记录感恩、情绪、成就三个维度
2. **情绪数据分析**：量化情绪标签，生成趋势图表和统计数据
3. **成就分析**：分类统计、生产力趋势、关键词提取
4. **感恩分析**：高频对象统计、月度趋势
5. **三者关联分析**：情绪、成就、感恩之间的相关性分析
6. **数据合并与整理**：将分散的日记文件合并为便于查阅的汇总文档

---

## Build/Lint/Test 命令

### 运行脚本

```bash
# 合并 Markdown 文件
python merge_md.py

# 提取日记分段（从完整日记文件）
python extract_diary_sections.py

# 分析情绪数据
python emotion.py

# 分析成就数据
python achievement.py

# 分析感恩数据
python gratitude.py

# 三者关联分析
python correlation_analysis.py

# 运行所有分析
python merge_md.py && python emotion.py && python achievement.py && python gratitude.py && python correlation_analysis.py
```

### 测试

本项目**暂无单元测试**。所有脚本直接运行即可验证功能。

### 依赖安装

```bash
# 使用 conda（项目默认包管理器）
conda install pandas numpy matplotlib seaborn scipy openpyxl

# 或使用 pip
pip install pandas numpy matplotlib seaborn scipy openpyxl
```

---

## 代码风格指南

### 导入规范

```python
# 标准库导入
import os
import re
from datetime import datetime
from pathlib import Path

# 第三方库导入
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
```

**规则**：
- 标准库 → 第三方库 → 本地模块（按顺序）
- 每组导入空一行分隔
- 避免通配符导入 (`from module import *`)

### 命名约定

```python
# 常量：全大写 + 下划线
CATEGORIES = {'工作学习': [...], '社交人际': [...]}
PERSON_PATTERN = r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]'
ROOT = Path(__file__).parent

# 函数：小写 + 下划线（snake_case）
def extract_emotions_from_merged_md(filepath: Path) -> tuple[pd.DataFrame, set]:
    """从合并后的 Markdown 文件中提取日期和情绪标签"""
    pass

def classify_achievement(text: str) -> list[str]:
    """对单条成就进行分类"""
    pass

# 变量：小写 + 下划线
date_match = re.search(r'#\s*(\d{4}-\d{2}-\d{2})', block)
all_new_emotions = set()
consecutive_positive = 0
```

### 类型注解

**所有函数必须添加返回类型注解**：

```python
# 正确示例
def parse_achievements(filepath: Path) -> list[dict]:
    """解析成就文件，返回每日成就列表"""
    content = filepath.read_text(encoding='utf-8')
    return data

def analyze_gratitude(data: list[dict]) -> tuple[pd.DataFrame, list, list]:
    """分析感恩数据"""
    df = pd.DataFrame(data)
    return df, all_people

# 使用现代类型语法（Python 3.9+）
list[dict]  # 而不是 List[Dict]
tuple[pd.DataFrame, set]  # 而不是 Tuple[DataFrame, Set]
```

### 文件操作

**始终显式指定 UTF-8 编码**：

```python
from pathlib import Path

# 读取文件
content = filepath.read_text(encoding='utf-8')

# 写入文件
with outpath.open("w", encoding="utf-8") as out:
    out.write(text)

# 旧式方式（兼容）
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()
```

### 错误处理

```python
# 文件不存在检查
if not filepath.exists():
    raise FileNotFoundError(f"找不到文件: {filepath}")

# Try-except 用于文件读取兼容性
try:
    text = f.read_text(encoding="utf-8")
except Exception:
    text = f.read_text(encoding="utf-8", errors="ignore")

# 简单的异常捕获
try:
    diary_data = extract_sections(file_path)
    create_section_files(diary_data)
except Exception as e:
    print(f"Error processing {diary_file}: {str(e)}")
```

### 注释和文档字符串

```python
# 中文注释，描述逻辑
# 提取日期: # YYYY-MM-DD
date_match = re.search(r'#\s*(\d{4}-\d{2}-\d{2})', block)

# 函数文档字符串（中文）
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
    pass
```

### Pandas 和 Matplotlib 配置

```python
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Matplotlib 中文字体配置
plt.rcParams['font.family'] = 'LXGW WenKai'
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")
sns.set_palette("husl")
```

### 正则表达式模式

```python
# 中文标签提取
emotions = re.findall(r'#([\u4e00-\u9fa5]+)', block)

# 日期提取
date_match = re.search(r'#\s*(\d{4}-\d{2}-\d{2})', block)

# Obsidian 双向链接提取
PERSON_PATTERN = r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]'

# 数值条目提取
achievements = re.findall(r'^\d+\.\s*\S', block, re.MULTILINE)

# Markdown 分段
blocks = re.split(r'\n---\s*\n', content)
```

### 脚本入口点

```python
def main():
    """主函数逻辑"""
    filepath = Path(__file__).parent / 'data.md'
    if not filepath.exists():
        print(f"找不到文件: {filepath}")
        return
    # ... 处理逻辑

if __name__ == '__main__':
    main()
```

---

## 项目结构

```
YearInReview/
├── 日记/                     # 原始完整日记（本地创建，隐私保护）
├── 情绪/                     # 情绪记录目录（本地创建）
├── 感恩/                     # 感恩记录目录（本地创建）
├── 成就/                     # 成就记录目录（本地创建）
├── examples/                 # 虚构示例数据
│   ├── 情绪/
│   ├── 感恩/
│   ├── 成就/
│   └── README.md
├── 情绪_merged.md            # 情绪记录合并文件（本地生成）
├── 感恩_merged.md            # 感恩记录合并文件（本地生成）
├── 成就_merged.md            # 成就记录合并文件（本地生成）
├── emotion.py                # 情绪数据分析与可视化
├── achievement.py            # 成就数据分析与可视化
├── gratitude.py              # 感恩数据分析与可视化
├── correlation_analysis.py   # 三者关联分析
├── merge_md.py               # Markdown 文件合并脚本
├── extract_diary_sections.py # 日记分段提取脚本
├── README.md                 # 项目介绍（面向用户）
├── AGENTS.md                 # 开发文档（面向开发者）
└── .gitignore                # Git 忽略配置（隐私保护）
```

---

## 文件格式规范

### 日记文件命名

- 格式：`YYYY-MM-DD.md`
- 示例：`2025-01-01.md`

### 分段文件格式

#### 情绪文件示例（`情绪/2025-09-27.md`）

```markdown
# 2025-09-27

- 今天总体来说是非常的 #开心 和 #梦幻 ，可以说整个一天的体验都很美好...
	- 因为要面基了就有点 #激动 吧，所以早上提前自然醒了...
	- 刚开始见到各位的时候有点 #尴尬 ，毕竟之前都是网友...
```

#### 感恩文件示例（`感恩/2025-09-27.md`）

```markdown
# 2025-09-27

1. 感激[[菠萝老师]]、[[CC老师]]和布鲁老师的陪伴...
2. 感激[[夏梦婷|夏夏]]的热情接待，请我们吃下午茶和晚饭...
3. 感激大家准备的精心礼物...
```

#### 成就文件示例（`成就/2025-09-27.md`）

```markdown
# 2025-09-27

1. 成功完成了人生第一次面基，从网友变成了现实中的朋友。
2. 很好地充当了破冰者的角色，帮助大家消除尴尬...
```

---

## 技术栈

| 类别 | 技术/工具 |
|------|----------|
| 编程语言 | Python 3.9+ |
| 数据处理 | pandas, numpy |
| 数据可视化 | matplotlib, seaborn |
| 统计分析 | scipy |
| 数据存储 | Markdown, Excel (.xlsx) |
| 编码格式 | UTF-8 |
| 包管理器 | conda |

---

## 注意事项

1. **文件编码**：所有文件使用 UTF-8 编码，读取/写入时显式指定
2. **相对路径**：脚本使用相对路径，应在项目根目录运行
3. **字体显示**：matplotlib 图表中文字体使用 'LXGW WenKai'，如显示方块不影响数据分析功能
4. **Obsidian 兼容**：项目使用 Obsidian 风格的双向链接语法 `[[人物名]]` 或 `[[人物名|显示名]]`
5. **隐私保护**：原始日记文件涉及隐私，分享前请脱敏
6. **错误处理**：文件操作需检查文件是否存在，关键操作用 try-except 保护
