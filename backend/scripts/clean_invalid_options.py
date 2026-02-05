"""
清理题目数据中的无效选项（"无此选项"、"以上都不对"等）
"""
import json
import os

def clean_questions_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if 'questions' not in data:
        return False

    cleaned_count = 0
    for q in data['questions']:
        if 'options' in q:
            original_options = q['options']
            cleaned_options = [
                opt for opt in original_options
                if opt and opt.strip() and
                '无此选项' not in opt and
                '以上都不对' not in opt and
                '选项A' not in opt and
                '选项B' not in opt and
                '选项C' not in opt and
                '选项D' not in opt and
                opt.strip() != '无正确答案'
            ]

            if len(cleaned_options) != len(original_options):
                q['options'] = cleaned_options
                cleaned_count += 1

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return cleaned_count > 0

def main():
    questions_dir = os.path.join(os.path.dirname(__file__), '../data/questions')

    if not os.path.exists(questions_dir):
        print(f"Directory not found: {questions_dir}")
        return

    print(f"Scanning directory: {questions_dir}")
    print("=" * 60)

    total_cleaned = 0
    for filename in os.listdir(questions_dir):
        if filename.endswith('.json'):
            filepath = os.path.join(questions_dir, filename)
            print(f"\nProcessing file: {filename}")
            if clean_questions_file(filepath):
                total_cleaned += 1
                print(f"[OK] {filename} cleaned")
            else:
                print(f"[SKIP] {filename} - no change needed")

    print("\n" + "=" * 60)
    print(f"Done! Cleaned {total_cleaned} files")

if __name__ == '__main__':
    main()
