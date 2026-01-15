# test_model_fetcher.py
# -*- coding: utf-8 -*-
"""
测试模型获取功能
"""
from model_fetcher import fetch_models, fetch_embedding_models


def test_openai_compatible():
    """测试OpenAI兼容接口（需要有效的API Key）"""
    print("=" * 50)
    print("测试 OpenAI 兼容接口")
    print("=" * 50)
    
    # 请替换为你的实际API Key和Base URL
    api_key = "your-api-key-here"
    base_url = "https://api.openai.com/v1"
    
    try:
        models = fetch_models("OpenAI", api_key, base_url)
        print(f"✅ 成功获取 {len(models)} 个模型:")
        for i, model in enumerate(models[:10], 1):  # 只显示前10个
            print(f"  {i}. {model}")
        if len(models) > 10:
            print(f"  ... 还有 {len(models) - 10} 个模型")
    except Exception as e:
        print(f"❌ 获取失败: {str(e)}")


def test_ollama():
    """测试Ollama本地服务"""
    print("\n" + "=" * 50)
    print("测试 Ollama 本地服务")
    print("=" * 50)
    
    base_url = "http://localhost:11434"
    
    try:
        models = fetch_models("Ollama", "", base_url)
        print(f"✅ 成功获取 {len(models)} 个本地模型:")
        for i, model in enumerate(models, 1):
            print(f"  {i}. {model}")
    except Exception as e:
        print(f"❌ 获取失败: {str(e)}")
        print("提示：请确保Ollama服务已启动（运行 'ollama serve'）")


def test_gemini():
    """测试Gemini API（需要有效的API Key）"""
    print("\n" + "=" * 50)
    print("测试 Gemini API")
    print("=" * 50)
    
    # 请替换为你的实际API Key
    api_key = "your-gemini-api-key-here"
    
    try:
        models = fetch_models("Gemini", api_key, "")
        print(f"✅ 成功获取 {len(models)} 个Gemini模型:")
        for i, model in enumerate(models, 1):
            print(f"  {i}. {model}")
    except Exception as e:
        print(f"❌ 获取失败: {str(e)}")


def test_embedding_models():
    """测试Embedding模型获取"""
    print("\n" + "=" * 50)
    print("测试 Embedding 模型获取")
    print("=" * 50)
    
    # Ollama Embedding测试
    try:
        base_url = "http://localhost:11434"
        models = fetch_embedding_models("Ollama", "", base_url)
        print(f"✅ Ollama Embedding模型 ({len(models)} 个):")
        for i, model in enumerate(models, 1):
            print(f"  {i}. {model}")
    except Exception as e:
        print(f"❌ Ollama Embedding获取失败: {str(e)}")


if __name__ == "__main__":
    print("模型获取功能测试")
    print("=" * 50)
    print("注意：请先配置有效的API Key再运行测试")
    print("=" * 50)
    
    # 取消注释你想测试的功能
    # test_openai_compatible()
    test_ollama()
    # test_gemini()
    test_embedding_models()
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)
