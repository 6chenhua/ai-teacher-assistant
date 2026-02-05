"""
检查PDF类型（可提取文本 vs 扫描版）
"""
import fitz  # pymupdf
import os

pdf_path = 'data/lectures/刘旭冉-对客转义智能体项目沉淀总结 2.0(1).pdf'

if not os.path.exists(pdf_path):
    print('PDF文件不存在，请指定正确的路径')
    print('示例：pdf_path = "你的PDF文件路径.pdf"')
    exit(1)

print('='*60)
print(f'检查PDF: {os.path.basename(pdf_path)}')
print('='*60)

doc = fitz.open(pdf_path)
total_pages = len(doc)
print(f'\nPDF页数: {total_pages}')

# 检查每页
text_pages = 0
image_pages = 0

for page_num, page in enumerate(doc):
    text = page.get_text()
    images = page.get_images()

    has_text = len(text) > 100
    has_images = len(images) > 0

    if has_text:
        text_pages += 1
    else:
        image_pages += 1

    # 打印前2页的详细信息
    if page_num < 2:
        print(f'\n第 {page_num + 1} 页:')
        print(f'  文本长度: {len(text)}')
        print(f'  图像数量: {len(images)}')
        print(f'  文本预览: {text[:100] if text else "(无文本)"}')

doc.close()

print(f'\n' + '='*60)
print('PDF类型判断:')
print('='*60)

if text_pages > total_pages * 0.8:
    print('✓ 可提取文本的PDF')
    print('  系统可以自动提取文本，AI问答功能正常')
elif image_pages > total_pages * 0.8:
    print('⚠ 扫描版PDF（图片PDF）')
    print('  需要使用OCR识别文字')
    print('  建议运行: python gpt_vision_ocr.py')
else:
    print('? 混合PDF')
    print(f'  {text_pages}页有文本，{image_pages}页是图片')
    print('  部分内容需要OCR识别')

print('\n建议：')
if text_pages > 0:
    print('1. 可以直接上传，系统会提取可用的文本')
    print('2. 图片页面内容无法识别，需要OCR补充')

if image_pages > 0:
    print('3. 使用以下命令进行OCR识别:')
    print('   python gpt_vision_ocr.py')
    print('4. OCR后会自动更新课程内容')
