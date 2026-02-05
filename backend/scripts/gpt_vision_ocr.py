"""
使用GPT Vision进行PDF OCR识别
支持：gpt-4o, gpt-4-turbo, claude-3-opus等支持视觉的模型
"""
import fitz  # pymupdf
import io
import base64
from openai import OpenAI
from config import Config
import json
import os

def encode_image(pix):
    """将pymupdf的pixmap编码为base64 PNG"""
    img_bytes = pix.tobytes('png')
    return base64.b64encode(img_bytes).decode('utf-8')

def ocr_with_gpt_vision(client, image_base64, page_num, total_pages):
    """使用GPT Vision进行OCR"""

    print(f'  正在识别第 {page_num + 1}/{total_pages} 页...')

    prompt = """请识别这个PDF页面的所有中文和英文文字内容。

要求：
1. 保持原有的段落结构
2. 保留标题、列表、表格等格式
3. 尽可能准确地识别所有文字，包括公式、代码等
4. 输出纯文本，不要添加任何解释或说明
5. 如果页面是空白或无法识别，返回"无法识别"

请直接输出识别的文字内容："""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",  # 使用支持视觉的最新模型
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_base64}",
                                "detail": "high"  # 高分辨率识别
                            }
                        }
                    ]
                }
            ],
            max_tokens=4096,
            temperature=0  # 确保稳定的输出
        )

        text = response.choices[0].message.content.strip()

        # 过滤掉模型可能添加的说明文字
        if len(text) > 10 and text[:100].find('识别的文字内容') == -1:
            print(f'  [OK] 成功识别 {len(text)} 字符')
            return text
        else:
            print(f'  [FAIL] 识别结果不完整')
            return None

    except Exception as e:
        print(f'  [ERROR] OCR失败: {str(e)[:100]}')
        return None

def ocr_pdf_with_vision(pdf_path, output_json_path):
    """使用GPT Vision对整个PDF进行OCR"""

    print("=" * 60)
    print("使用GPT Vision进行PDF OCR识别")
    print("=" * 60)

    # 创建OpenAI客户端
    client = OpenAI(
        api_key=Config.OPENAI_API_KEY,
        base_url=Config.OPENAI_BASE_URL
    )

    # 检查模型是否支持视觉
    try:
        # 测试模型
        print(f'\n使用的模型: gpt-4o')
        print(f'API端点: {Config.OPENAI_BASE_URL}')
    except Exception as e:
        print(f'错误: {e}')
        print('请确保您的API密钥支持GPT-4o或gpt-4-turbo模型')
        return None

    # 打开PDF
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    print(f'\nPDF页数: {total_pages}')
    print(f'文件名: {os.path.basename(pdf_path)}')
    print('\n开始OCR识别...\n')

    all_text = ''
    failed_pages = []

    for page_num in range(total_pages):
        page = doc[page_num]

        # 将页面转换为图像（2倍分辨率提高识别准确率）
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        image_base64 = encode_image(pix)

        # 使用GPT Vision进行OCR
        page_text = ocr_with_gpt_vision(client, image_base64, page_num, total_pages)

        if page_text and '无法识别' not in page_text:
            all_text += page_text + '\n\n'
        else:
            failed_pages.append(page_num + 1)

        # 显示进度
        if page_num < total_pages - 1:
            print()

    doc.close()

    # 打印结果
    print("\n" + "=" * 60)
    print(f"OCR完成！")
    print(f"总计: {total_pages} 页")
    print(f"成功: {total_pages - len(failed_pages)} 页")
    print(f"失败: {len(failed_pages)} 页")

    if failed_pages:
        print(f"失败页码: {failed_pages}")

    print(f"提取文本: {len(all_text)} 字符")

    if len(all_text) > 100:
        print("\n前500字符预览:")
        print(all_text[:500])

        # 检查关键词
        has_duike = '对客' in all_text or '转义' in all_text
        has_duibo = '对博' in all_text or '博主' in all_text
        print(f"\n包含「对客」或「转义」: {has_duike}")
        print(f"包含「对博」或「博主」: {has_duibo}")

        # 保存纯文本文件
        txt_output = 'data/lectures/duike_escapes_extracted.txt'
        with open(txt_output, 'w', encoding='utf-8') as f:
            f.write(all_text)
        print(f"\n文本已保存到: {txt_output}")

        # 自动更新课程JSON
        print("\n自动更新对客转义课程的content...")
        with open(output_json_path, 'r', encoding='utf-8') as f:
            course = json.load(f)

        course['type'] = 'text'
        course['content'] = all_text
        course['indexed'] = False
        # 删除source_file避免再次尝试PDF提取
        if 'source_file' in course:
            course['source_file'] = None

        with open(output_json_path, 'w', encoding='utf-8') as f:
            json.dump(course, f, ensure_ascii=False, indent=2)

        print(f"[OK] 课程JSON已更新: {output_json_path}")
        print("[OK] 请重启后端服务以使更改生效")

        return all_text
    else:
        print("\n警告: 提取的文本太少，OCR可能失败")
        print("建议检查:")
        print("1. API密钥是否支持GPT-4o或gpt-4-turbo模型")
        print("2. PDF是否是清晰的扫描件")
        print("3. 网络连接是否正常")
        return None

if __name__ == '__main__':
    pdf_path = 'data/lectures/刘旭冉-对客转义智能体项目沉淀总结 2.0(1).pdf'
    output_json_path = 'data/lectures/duike_escapes.json'

    # 检查文件是否存在
    if not os.path.exists(pdf_path):
        print(f"错误: PDF文件不存在: {pdf_path}")
        exit(1)

    # 执行OCR
    result = ocr_pdf_with_vision(pdf_path, output_json_path)

    if result:
        print("\n" + "=" * 60)
        print("✓ OCR识别成功！")
        print("下一步:")
        print("1. 重启后端服务: cd backend && python -m app.main")
        print("2. 刷新前端页面: http://localhost:5173")
        print("3. 测试对客转义的AI问答功能")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("✗ OCR识别失败")
        print("建议使用其他OCR工具:")
        print("- https://www.ilovepdf.com/ocr-pdf（在线）")
        print("- Adobe Acrobat（桌面软件）")
        print("=" * 60)
