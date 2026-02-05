"""
使用pymupdf + pytesseract OCR提取扫描版PDF文本
"""
import fitz  # pymupdf
from PIL import Image
import pytesseract
import io

# 检查tesseract是否安装
try:
    tess_version = pytesseract.get_tesseract_version()
    print(f"Tesseract版本: {tess_version}")
except Exception as e:
    print(f"Tesseract未安装或未在PATH中")
    print("\n请按以下步骤安装Tesseract OCR:")
    print("1. 下载: https://github.com/UB-Mannheim/tesseract/wiki")
    print("2. 安装tesseract-ocr-w64-setup.exe")
    print("3. 默认安装路径: C:\\Program Files\\Tesseract-OCR\\")
    print("4. 或在代码中指定路径: pytesseract.pytesseract.tesseract_cmd = r'你的路径\\tesseract.exe'")
    print("\n或使用在线OCR服务:")
    print("- https://www.ilovepdf.com/ocr-pdf")
    print("- https://convertio.co/zh/pdf-txt/")
    exit(1)

# 尝试中文语言包
pdf_path = 'data/lectures/刘旭冉-对客转义智能体项目沉淀总结 2.0(1).pdf'

print(f'\n处理PDF: {pdf_path}')
print('=' * 60)

doc = fitz.open(pdf_path)
total_text = ''

for page_num, page in enumerate(doc):
    print(f'\n处理第 {page_num + 1}/{len(doc)} 页...')

    # 方法1: 使用pymupdf的get_image提取图像
    images = page.get_images()
    if images:
        print(f'  检测到 {len(images)} 个图像')

        # 提取页面为图像
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2倍分辨率提高OCR准确率
        img_data = pix.tobytes('png')
        img = Image.open(io.BytesIO(img_data))

        # OCR识别（先试中文，如果失败再试英文）
        try:
            # 尝试中英混合识别
            page_text = pytesseract.image_to_string(img, lang='chi_sim+eng')
            if len(page_text.strip()) < 10:
                # 如果中文结果太少，尝试纯英文
                page_text = pytesseract.image_to_string(img, lang='eng')

            print(f'  提取文本: {len(page_text)} 字符')

            if page_num == 0:
                print(f'  预览: {page_text[:200]}...')

            total_text += page_text + '\n\n'

        except Exception as e:
            print(f'  OCR失败: {e}')
            continue

doc.close()

print('\n' + '=' * 60)
print(f'总计提取: {len(total_text)} 字符')

if len(total_text) > 100:
    print('\n前500字符:')
    print(total_text[:500])

    # 检查关键词
    has_duike = '对客' in total_text or '转义' in total_text
    has_duibo = '对博' in total_text or '博主' in total_text
    print(f'\n包含对客: {has_duike}')
    print(f'包含对博: {has_duibo}')

    # 保存到文件
    output_path = 'data/lectures/duike_escapes_extracted.txt'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(total_text)
    print(f'\n文本已保存到: {output_path}')
else:
    print('\n警告: 提取的文本太少，可能是Tesseract语言包未安装')
    print('请下载中文语言包:')
    print('https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata')
    print('放到: C:\\Program Files\\Tesseract-OCR\\tessdata\\')
