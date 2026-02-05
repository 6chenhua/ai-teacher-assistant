"""
批量课程导入工具
支持批量导入PDF、TXT格式的讲义和题目
"""
import os
import sys
import json
import argparse
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config import Config
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../utils'))
from file_converter import FileConverter, convert_file_to_json

class BatchImporter:
    """批量导入器"""

    def __init__(self):
        self.converter = FileConverter()
        self.supported_formats = ['.pdf', '.txt', '.md']

    def import_from_directory(self, source_dir: str, auto_import: bool = False):
        """
        从目录导入所有课程文件

        Args:
            source_dir: 源目录路径
            auto_import: 是否自动配置课程信息
        """
        source_path = Path(source_dir)

        if not source_path.exists():
            print(f"✗ 目录不存在: {source_dir}")
            return

        # 扫描所有文件
        lecture_files = []
        question_files = []

        for file_path in source_path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                # 智能判断是讲义还是题目
                if 'test' in file_path.name.lower() or 'exam' in file_path.name.lower() or 'question' in file_path.name.lower() or 'quiz' in file_path.name.lower() or '习题' in file_path.name or '试卷' in file_path.name:
                    question_files.append(file_path)
                else:
                    lecture_files.append(file_path)

        print(f"\n发现 {len(lecture_files)} 个讲义文件")
        print(f"发现 {len(question_files)} 个题目文件")

        # 导入讲义
        print("\n" + "=" * 60)
        print("开始导入讲义...")
        print("=" * 60)

        imported_lectures = []
        for lecture_file in lecture_files:
            try:
                print(f"\n处理: {lecture_file.name}")

                # 自动生成课程信息
                course_id = self.converter._generate_id_from_filename(str(lecture_file))
                course_name = lecture_file.stem.replace('_', ' ').title()

                course_info = {
                    "id": course_id,
                    "name": course_name,
                    "description": f"课程: {course_name}",
                    "tags": []
                }

                # 如果有同名题目，自动关联
                matching_question = None
                for qf in question_files:
                    if qf.stem == lecture_file.stem or qf.stem.replace('_questions', '') == lecture_file.stem.replace('_lecture', ''):
                        matching_question = qf
                        break

                output_lecture = convert_file_to_json(
                    str(lecture_file),
                    str(Path(Config.DATA_DIR)),
                    'lecture',
                    course_info
                )

                # 如果有匹配的题目，也导入
                if matching_question:
                    print(f"  发现关联题目: {matching_question.name}")
                    convert_file_to_json(
                        str(matching_question),
                        str(Path(Config.DATA_DIR)),
                        'question'
                    )

                imported_lectures.append(course_id)
                print(f"  ✓ 导入成功")

            except Exception as e:
                print(f"  ✗ 导入失败: {str(e)}")

        # 导入独立的题目文件
        if question_files:
            print("\n" + "=" * 60)
            print("导入独立的题目文件...")
            print("=" * 60)

            for question_file in question_files:
                # 检查是否已关联到讲义
                course_id = self.converter._generate_id_from_filename(str(question_file))

                if course_id in imported_lectures:
                    continue

                try:
                    print(f"\n处理: {question_file.name}")
                    convert_file_to_json(
                        str(question_file),
                        str(Path(Config.DATA_DIR)),
                        'question'
                    )
                    print(f"  ✓ 导入成功")
                except Exception as e:
                    print(f"  ✗ 导入失败: {str(e)}")

        # 总结
        print("\n" + "=" * 60)
        print(f"✓ 批量导入完成！")
        print(f"  成功导入 {len(imported_lectures)} 门课程")
        print("=" * 60)

    def import_single_file(self, file_path: str, file_type: str, course_info: Dict = None):
        """
        导入单个文件

        Args:
            file_path: 文件路径
            file_type: 'lecture' 或 'question'
            course_info: 课程信息（lecture需要）
        """
        print("=" * 60)
        print("文件导入工具")
        print("=" * 60)

        if not os.path.exists(file_path):
            print(f"\n✗ 文件不存在: {file_path}")
            return

        file_ext = Path(file_path).suffix.lower()

        if file_ext not in self.supported_formats:
            print(f"\n✗ 不支持的文件格式: {file_ext}")
            print(f"   支持的格式: {', '.join(self.supported_formats)}")
            return

        try:
            print(f"\n导入文件: {os.path.basename(file_path)}")
            print(f"   类型: {file_type}")
            print(f"   格式: {file_ext}")

            output_path = convert_file_to_json(
                file_path,
                str(Path(Config.DATA_DIR)),
                file_type,
                course_info
            )

            print("\n✓ 导入成功！")
            print(f"\n后续步骤:")
            print(f"  1. 检查生成的JSON文件: {output_path}")
            print(f"  2. 验证内容是否正确")
            print(f"  3. 如果满意，使用后端服务访问课程")

        except Exception as e:
            print(f"\n✗ 导入失败: {str(e)}")
            import traceback
            traceback.print_exc()

    def list_files(self, source_dir: str):
        """列出目录中的所有可导入文件"""
        source_path = Path(source_dir)

        if not source_path.exists():
            print(f"✗ 目录不存在: {source_dir}")
            return

        print(f"\n扫描目录: {source_dir}")
        print("=" * 60)

        files = list(source_path.rglob('*'))
        supported_files = [f for f in files if f.is_file() and f.suffix.lower() in self.supported_formats]

        if not supported_files:
            print("未找到支持的文件")
            return

        lecture_count = 0
        question_count = 0

        for file_path in supported_files:
            file_name = file_path.name.lower()

            if 'test' in file_name or 'exam' in file_name or 'question' in file_name or 'quiz' in file_name or '习题' in file_name or '试卷' in file_name:
                file_type = "题目"
                question_count += 1
            else:
                file_type = "讲义"
                lecture_count += 1

            print(f"\n【{file_type}】")
            print(f"  文件: {file_path.relative_to(source_path)}")
            print(f"  格式: {file_path.suffix}")
            print(f"  大小: {file_path.stat().st_size / 1024:.2f} KB")

        print("\n" + "=" * 60)
        print(f"总计: {lecture_count} 个讲义, {question_count} 个题目")
        print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description='批量课程导入工具')
    parser.add_argument('command', choices=['import', 'list', 'single'],
                       help='命令: import(批量导入), list(列出文件), single(导入单个文件)')
    parser.add_argument('path', help='文件或目录路径')
    parser.add_argument('--type', choices=['lecture', 'question'],
                       help='文件类型（仅single命令需要）')
    parser.add_argument('--name', help='课程名称（仅lecture类型需要）')
    parser.add_argument('--desc', help='课程描述（仅lecture类型需要）')
    parser.add_argument('--tags', help='课程标签，用逗号分隔（仅lecture类型需要）')

    args = parser.parse_args()

    importer = BatchImporter()

    if args.command == 'import':
        importer.import_from_directory(args.path)

    elif args.command == 'list':
        importer.list_files(args.path)

    elif args.command == 'single':
        if not args.type:
            print("✗ 请指定文件类型 --type lecture 或 --type question")
            return

        course_info = None
        if args.type == 'lecture':
            if not args.name:
                print("✗ 请指定课程名称 --name")
                return

            course_info = {
                "id": Path(args.path).stem.lower().replace(' ', '_'),
                "name": args.name,
                "description": args.desc or f"课程: {args.name}",
                "tags": args.tags.split(',') if args.tags else []
            }

        importer.import_single_file(args.path, args.type, course_info)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        print("批量课程导入工具")
        print("\n用法：")
        print("  1. 批量导入目录中的所有文件：")
        print("     python batch_import.py import <目录路径>")
        print("\n  2. 列出目录中的所有文件：")
        print("     python batch_import.py list <目录路径>")
        print("\n  3. 导入单个文件：")
        print("     python batch_import.py single <文件路径> --type lecture --name '课程名称'")
        print("\n示例：")
        print("     python batch_import.py import ./my_courses")
        print("     python batch_import.py single my_lecture.pdf --type lecture --name 'Python入门'")
        print("     python batch_import.py single my_questions.pdf --type question")
        sys.exit(0)

    main()
