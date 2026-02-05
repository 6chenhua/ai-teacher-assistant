"""
解析对博统筹题目文件（改进版）
"""
import json
import re

def parse_duibo_questions():
    """解析对博统筹题目"""

    # 读取题目文件
    with open('data/src/questions/对博统筹题目.md', 'r', encoding='utf-8') as f:
        content = f.read()

    questions = []

    # 按问号分割
    lines = content.split('\n')

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # 检测单选题
        if '**单选题**' in line:
            q_num = 1
            # 提取题号
            num_match = re.match(r'^(\d+)\.', line)
            if num_match:
                q_num = num_match.group(1)

            # 提取问题内容
            question = re.search(r'\*\*单选题\*\*：\s*(.+)', line)
            if question:
                question_text = question.group(1).strip()
            else:
                question_text = ""

            # 等待选项
            i += 1
            options = []

            # 收集4个选项
            while i < len(lines) and len(options) < 4:
                opt_line = lines[i].strip()
                if opt_line.startswith('*'):
                    opt_match = re.match(r'\*\s*([ABCD])\.\s*(.+)', opt_line)
                    if opt_match:
                        opt_letter = opt_match.group(1)
                        opt_text = opt_match.group(2).strip()
                        options.append((opt_letter, opt_text))
                i += 1

            # 等待答案
            answer = None
            while i < len(lines):
                ans_line = lines[i].strip()
                if '**答案：' in ans_line:
                    ans_match = re.search(r'\*\*\*答案：\*\*\s*([ABCD])', ans_line)
                    if ans_match:
                        answer = ans_match.group(1)
                    break
                i += 1

            # 如果有4个选项和答案，添加题目
            if len(options) == 4 and answer:
                options_dict = {'A': '', 'B': '', 'C': '', 'D': ''}
                for letter, text in options:
                    options_dict[letter] = text

                questions.append({
                    "id": f"duibo_q{str(q_num).zfill(2)}",
                    "question": question_text,
                    "options": [
                        options_dict.get('A', ''),
                        options_dict.get('B', ''),
                        options_dict.get('C', ''),
                        options_dict.get('D', '')
                    ],
                    "correct_answer": ord(answer) - ord('A'),
                    "explanation": ""
                })
        
        # 检测判断题，跳过
        elif '**判断题**' in line:
            # 跳过判断题和答案行
            i += 1
            while i < len(lines):
                ans_line = lines[i].strip()
                if '答' in ans_line:
                    break
                i += 1
        else:
            i += 1

    print(f"解析到 {len(questions)} 道单选题")

    # 生成题目JSON
    questions_json = {
        "questions": questions
    }

    # 保存题目JSON
    output_path = 'data/questions/duibo_coordinated_deployment.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(questions_json, f, ensure_ascii=False, indent=2)

    print(f"题目已保存到: {output_path}")

    # 生成课程JSON
    course_json = {
        "id": "duibo_coordinated_deployment",
        "name": "对博统筹：智能体拆分与编排",
        "description": "通过实例演示如何拆分AI提示词、设计调度逻辑、构建可落地的智能体系统。课程包含初级、进阶、高级三个阶段。",
        "tags": ["AI", "智能体", "Prompt工程", "系统设计"],
        "type": "pdf",
        "content": "",
        "source_file": "刘晨华-对博统筹沉淀.pdf",
        "file_size": 2687000,
        "upload_date": "2025-02-05",
        "indexed": False
    }

    # 保存课程JSON
    course_path = 'data/lectures/duibo_coordinated_deployment.json'
    with open(course_path, 'w', encoding='utf-8') as f:
        json.dump(course_json, f, ensure_ascii=False, indent=2)

    print(f"课程元数据已保存到: {course_path}")
    print(f"\n课程包含 {len(questions)} 道题目")

    return len(questions)

if __name__ == '__main__':
    count = parse_duibo_questions()
    print(f"\nDone! {count} questions imported")
