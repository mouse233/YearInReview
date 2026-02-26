import os
import re
import shutil
from datetime import datetime

def extract_sections(file_path):
    """Extract gratitude, emotions, and achievements sections from a diary file."""
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Extract the date from the filename
    filename = os.path.basename(file_path)
    date_str = filename.replace('.md', '')
    
    # Define the section patterns
    gratitude_pattern = r'#### 感恩：\n(.*?)(?=\n####|\n###|\n##|$)'
    emotions_pattern = r'#### 情绪：\n(.*?)(?=\n####|\n###|\n##|$)'
    achievements_pattern = r'#### 成就：\n(.*?)(?=\n####|\n###|\n##|$)'
    
    # Extract sections
    gratitude_match = re.search(gratitude_pattern, content, re.DOTALL)
    emotions_match = re.search(emotions_pattern, content, re.DOTALL)
    achievements_match = re.search(achievements_pattern, content, re.DOTALL)
    
    gratitude_content = gratitude_match.group(1).strip() if gratitude_match else ""
    emotions_content = emotions_match.group(1).strip() if emotions_match else ""
    achievements_content = achievements_match.group(1).strip() if achievements_match else ""
    
    return {
        'date': date_str,
        'gratitude': gratitude_content,
        'emotions': emotions_content,
        'achievements': achievements_content
    }

def create_section_files(diary_data):
    """Create individual files for each section type."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Create directories for each section type
    gratitude_dir = os.path.join(base_dir, '感恩')
    emotions_dir = os.path.join(base_dir, '情绪')
    achievements_dir = os.path.join(base_dir, '成就')
    
    for directory in [gratitude_dir, emotions_dir, achievements_dir]:
        os.makedirs(directory, exist_ok=True)
    
    # Write gratitude content
    if diary_data['gratitude']:
        gratitude_file = os.path.join(gratitude_dir, f"{diary_data['date']}.md")
        with open(gratitude_file, 'w', encoding='utf-8') as f:
            f.write(f"# {diary_data['date']}\n\n")
            f.write(diary_data['gratitude'])
    
    # Write emotions content
    if diary_data['emotions']:
        emotions_file = os.path.join(emotions_dir, f"{diary_data['date']}.md")
        with open(emotions_file, 'w', encoding='utf-8') as f:
            f.write(f"# {diary_data['date']}\n\n")
            f.write(diary_data['emotions'])
    
    # Write achievements content
    if diary_data['achievements']:
        achievements_file = os.path.join(achievements_dir, f"{diary_data['date']}.md")
        with open(achievements_file, 'w', encoding='utf-8') as f:
            f.write(f"# {diary_data['date']}\n\n")
            f.write(diary_data['achievements'])

def main():
    """Main function to process all diary files."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    diary_dir = os.path.join(base_dir, '日记')  # 原始日记放在 '日记' 子目录
    
    # 确保日记目录存在
    if not os.path.exists(diary_dir):
        os.makedirs(diary_dir)
        print(f"创建日记目录: {diary_dir}")
        print("请将原始日记文件 (2025-*.md) 放入此目录")
        return

    # Get all diary files
    diary_files = [f for f in os.listdir(diary_dir) if f.endswith('.md') and f.startswith('2025-')]
    
    print(f"在 '{diary_dir}' 中找到 {len(diary_files)} 个日记文件待处理。")
    
    for diary_file in diary_files:
        file_path = os.path.join(diary_dir, diary_file)
        print(f"Processing {diary_file}...")
        
        try:
            diary_data = extract_sections(file_path)
            create_section_files(diary_data)
        except Exception as e:
            print(f"Error processing {diary_file}: {str(e)}")
    
    print("处理完成！")

if __name__ == "__main__":
    main()