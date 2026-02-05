"""
测试对客转义AI问答功能
"""
import requests
import json

# 基础URL
BASE_URL = "http://localhost:5050"

# 测试对客转义AI问答
def test_duike_chat():
    url = f"{BASE_URL}/api/chat/duike_escapes"
    data = {"message": "这门课程主要讲什么？"}

    try:
        response = requests.post(url, json=data)
        result = response.json()

        print("=" * 60)
        print("测试对客转义AI问答")
        print("=" * 60)
        print(f"状态码: {response.status_code}")
        print(f"\n问题: {data['message']}")
        print(f"\n回答前200字符:")
        print(result.get('response', '')[:200])
        print()

        # 检查回答是否包含正确的关键词
        response_text = result.get('response', '')
        has_duike = '对客' in response_text or '转义' in response_text
        has_duibo = '对博' in response_text or '博主' in response_text

        print("关键词检查:")
        print(f"  包含「对客」或「转义」: {has_duike}")
        print(f"  包含「对博」或「博主」: {has_duibo}")

        if has_duike and not has_duibo:
            print("\n✓ AI问答功能正常！")
            return True
        elif has_duibo:
            print("\n✗ 警告：回答中包含对博统筹的内容！")
            return False
        else:
            print("\n? 回答中没有明显的课程标识")
            return False

    except Exception as e:
        print(f"\n✗ 请求失败: {e}")
        return False

if __name__ == '__main__':
    test_duike_chat()
