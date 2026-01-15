# model_fetcher.py
# -*- coding: utf-8 -*-
"""
获取API服务商的可用模型列表
"""
import requests
import logging
from typing import List, Dict, Optional


def fetch_openai_models(api_key: str, base_url: str, timeout: int = 30) -> List[str]:
    """
    获取OpenAI兼容接口的模型列表
    """
    try:
        # 确保base_url格式正确
        base_url = base_url.rstrip('/')
        if not base_url.endswith('/v1'):
            base_url = base_url + '/v1'
        
        url = f"{base_url}/models"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        data = response.json()
        models = []
        
        if "data" in data:
            for model in data["data"]:
                if isinstance(model, dict) and "id" in model:
                    models.append(model["id"])
        
        return sorted(models)
    except Exception as e:
        logging.error(f"获取OpenAI模型列表失败: {str(e)}")
        raise


def fetch_gemini_models(api_key: str, timeout: int = 30) -> List[str]:
    """
    获取Google Gemini模型列表
    """
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        data = response.json()
        models = []
        
        if "models" in data:
            for model in data["models"]:
                if isinstance(model, dict) and "name" in model:
                    # 提取模型名称（去掉 "models/" 前缀）
                    model_name = model["name"].replace("models/", "")
                    # 只添加支持生成内容的模型
                    if "generateContent" in model.get("supportedGenerationMethods", []):
                        models.append(model_name)
        
        return sorted(models)
    except Exception as e:
        logging.error(f"获取Gemini模型列表失败: {str(e)}")
        raise


def fetch_ollama_models(base_url: str, timeout: int = 30) -> List[str]:
    """
    获取Ollama本地模型列表
    """
    try:
        # Ollama的API端点
        base_url = base_url.rstrip('/')
        # 移除可能的 /v1 或 /api 后缀
        if base_url.endswith('/v1'):
            base_url = base_url[:-3]
        if base_url.endswith('/api'):
            base_url = base_url[:-4]
            
        url = f"{base_url}/api/tags"
        
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        data = response.json()
        models = []
        
        if "models" in data:
            for model in data["models"]:
                if isinstance(model, dict) and "name" in model:
                    models.append(model["name"])
        
        return sorted(models)
    except Exception as e:
        logging.error(f"获取Ollama模型列表失败: {str(e)}")
        raise


def fetch_azure_openai_models(api_key: str, base_url: str, timeout: int = 30) -> List[str]:
    """
    获取Azure OpenAI部署列表
    注意：Azure OpenAI使用部署名称而不是模型名称
    """
    try:
        import re
        # 从base_url提取endpoint和api_version
        match = re.match(r'https://(.+?)/openai/deployments/(.+?)/chat/completions\?api-version=(.+)', base_url)
        if not match:
            raise ValueError("Azure OpenAI URL格式不正确")
        
        endpoint = f"https://{match.group(1)}"
        api_version = match.group(3)
        
        url = f"{endpoint}/openai/deployments?api-version={api_version}"
        headers = {
            "api-key": api_key
        }
        
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        data = response.json()
        models = []
        
        if "data" in data:
            for deployment in data["data"]:
                if isinstance(deployment, dict) and "id" in deployment:
                    models.append(deployment["id"])
        
        return sorted(models)
    except Exception as e:
        logging.error(f"获取Azure OpenAI部署列表失败: {str(e)}")
        raise


def fetch_models(interface_format: str, api_key: str, base_url: str, timeout: int = 30) -> List[str]:
    """
    根据接口格式获取可用模型列表
    
    Args:
        interface_format: 接口格式（OpenAI, Gemini, Ollama等）
        api_key: API密钥
        base_url: API基础URL
        timeout: 请求超时时间（秒）
    
    Returns:
        模型名称列表
    """
    fmt = interface_format.strip().lower()
    
    try:
        if fmt in ["openai", "deepseek", "ml studio", "阿里云百炼", "火山引擎", "硅基流动", "grok"]:
            return fetch_openai_models(api_key, base_url, timeout)
        elif fmt == "gemini":
            return fetch_gemini_models(api_key, timeout)
        elif fmt == "ollama":
            return fetch_ollama_models(base_url, timeout)
        elif fmt == "azure openai":
            return fetch_azure_openai_models(api_key, base_url, timeout)
        else:
            raise ValueError(f"不支持的接口格式: {interface_format}")
    except Exception as e:
        logging.error(f"获取模型列表失败: {str(e)}")
        raise


def fetch_embedding_models(interface_format: str, api_key: str, base_url: str, timeout: int = 30) -> List[str]:
    """
    获取Embedding模型列表
    """
    fmt = interface_format.strip().lower()
    
    try:
        if fmt in ["openai", "deepseek", "阿里云百炼", "硅基流动"]:
            return fetch_openai_models(api_key, base_url, timeout)
        elif fmt == "gemini":
            # Gemini的embedding模型
            models = fetch_gemini_models(api_key, timeout)
            # 过滤出embedding模型
            return [m for m in models if "embedding" in m.lower()]
        elif fmt == "ollama":
            return fetch_ollama_models(base_url, timeout)
        else:
            raise ValueError(f"不支持的Embedding接口格式: {interface_format}")
    except Exception as e:
        logging.error(f"获取Embedding模型列表失败: {str(e)}")
        raise
