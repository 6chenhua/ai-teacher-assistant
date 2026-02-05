"""
使用免费在线OCR服务提取PDF文本
"""
import fitz  # pymupdf
import io
import requests
import base64

def ocr_space_api(image_data):
    """使用OCR.space免费API（有限制但免费）"""
    try:
        # 免费API的端点
        url = 'https://api.ocr.space/parse/image'

        # 准备数据
        payload = {
            'base64Image': base64.b64encode(image_data).decode('utf-8'),
            'language': 'chs',  # 中文
            'isOverlayRequired': False,
            'scale': True,
            'detectOrientation': True,
            'OCREngine': 2
        }

        # 获取免费的OCR.space API key（注册免费）
        headers = {
            'apikey': 'helloworld',  # 免费测试key
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        response = requests.post(url, data=payload, headers=headers)
        result = response.json()

        if result['IsErroredOnProcessing']:
            print(f'  OCR错误: {result.get("ErrorMessage", "未知错误")}')
            return None

        parsed_results = result.get('ParsedResults', [])
        if not parsed_results:
            return None

        text = parsed_results[0].get('ParsedText', '')
        return text

    except Exception as e:
        print(f'  OCR.space API失败: {e}')
        return None

def ocr_google_vision(image_data):
    """使用Google Vision API（需要API密钥）"""
    return None

pdf_path = 'data/lectures/刘旭冉-对客转义智能体项目沉淀总结 2.0(1).pdf'

print(f'\n处理PDF: {pdf_path}')
print('使用OCR.space API（免费但有次数限制）')
print('=' * 60)

# 选项：是否使用在线OCR
print('\n请注意：')
print('1. OCR.space免费API有调用限制')
print('2. 推荐使用桌面OCR软件：')
print('   - ABBYY FineReader（精确度高）')
print('   - Adobe Acrobat（内置OCR）')
print('3. 或使用在线工具：')
print('   - https://www.ilovepdf.com/ocr-pdf\n')

user_input = input('是否继续使用在线OCR API？(y/n): ')
if user_input.lower() != 'y':
    print('已取消')
    exit(0)

doc = fitz.open(pdf_path)
total_text = ''

for page_num, page in enumerate(doc):
    print(f'\n处理第 {page_num + 1}/{len(doc)} 页...')

    # 提取页面为图像
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    img_data = pix.tobytes('png')

    # 使用OCR.space API
    page_text = ocr_space_api(img_data)

    if page_text and len(page_text.strip()) > 10:
        print(f'  成功提取: {len(page_text)} 字符')

        if page_num == 0:
            print(f'  预览: {page_text[:200]}...')

        total_text += page_text + '\n\n'
    else:
        print(f'  OCR失败，跳过此页')

    # 免费API每分钟只允许25次调用，所以要慢一点
    if page_num < len(doc) - 1:
        import time
        time.sleep(2)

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

    # 自动更新到课程JSON
    print('\n是否自动更新到对客转义课程？(y/n): ', end='')
    confirm = input()
    if confirm.lower() == 'y':
        import json
        with open('data/lectures/duike_escapes.json', 'r', encoding='utf-8') as f:
            course = json.load(f)

        course['type'] = 'text'
        course['content'] = total_text
        course['indexed'] = False

        with open('data/lectures/duike_escapes.json', 'w', encoding='utf-8') as f:
            json.dump(course, f, ensure_ascii=False, indent=2)

        print('✓ 课程内容已更新！重启后端服务后生效。')
else:
    print('\n警告: OCR提取失败或文本太少')
    print('建议：')
    print('1. 使用专业的OCR软件（如ABBYY FineReader）')
    print('2. 使用Adobe Acrobat的导出文本功能')
    print('3. 访问 https://www.ilovepdf.com/ocr-pdf 在线转换')
