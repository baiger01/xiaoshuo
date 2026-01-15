# 更新日志 - 模型列表获取功能

## 版本信息
- **更新日期**: 2026-01-14
- **功能名称**: 查看可用模型
- **版本号**: v1.0

## 新增功能

### 1. 自动获取LLM模型列表 ✨
- 在"LLM Model settings"标签页添加**查看可用模型**按钮
- 支持从API服务商自动获取可用模型列表
- 无需手动查找文档或记忆模型名称

### 2. 自动获取Embedding模型列表 ✨
- 在"Embedding settings"标签页添加**查看可用模型**按钮
- 支持获取Embedding专用模型列表
- 自动过滤适用于Embedding的模型

### 3. 模型选择对话框 🎨
- 弹窗显示所有可用模型
- 内置搜索功能，快速筛选模型
- 点击即可自动填入配置

### 4. 多服务商支持 🌐
支持以下API服务商：
- OpenAI（官方及兼容接口）
- DeepSeek
- Google Gemini
- Ollama（本地）
- Azure OpenAI
- ML Studio
- 阿里云百炼
- 火山引擎
- 硅基流动
- xAI Grok

## 技术实现

### 新增文件
1. **model_fetcher.py** - 核心功能模块
   - `fetch_models()` - 获取LLM模型
   - `fetch_embedding_models()` - 获取Embedding模型
   - `fetch_openai_models()` - OpenAI兼容接口
   - `fetch_gemini_models()` - Gemini接口
   - `fetch_ollama_models()` - Ollama接口
   - `fetch_azure_openai_models()` - Azure OpenAI接口

2. **MODEL_FETCHER_README.md** - 功能使用文档

3. **test_model_fetcher.py** - 测试脚本

### 修改文件
1. **ui/config_tab.py**
   - 添加"查看可用模型"按钮（LLM配置）
   - 添加"查看可用模型"按钮（Embedding配置）
   - 优化按钮布局

2. **ui/main_window.py**
   - 添加 `fetch_available_models()` 方法
   - 添加 `fetch_available_embedding_models()` 方法
   - 添加 `_show_model_selection_dialog()` 对话框
   - 添加 `_show_embedding_model_selection_dialog()` 对话框

## 使用示例

### 示例1：获取OpenAI模型
```python
from model_fetcher import fetch_models

api_key = "sk-..."
base_url = "https://api.openai.com/v1"
models = fetch_models("OpenAI", api_key, base_url)

# 输出: ['gpt-4', 'gpt-4-turbo', 'gpt-3.5-turbo', ...]
```

### 示例2：获取Ollama本地模型
```python
from model_fetcher import fetch_models

base_url = "http://localhost:11434"
models = fetch_models("Ollama", "", base_url)

# 输出: ['llama2', 'mistral', 'qwen', ...]
```

### 示例3：获取Gemini模型
```python
from model_fetcher import fetch_models

api_key = "AIza..."
models = fetch_models("Gemini", api_key, "")

# 输出: ['gemini-pro', 'gemini-pro-vision', ...]
```

## 界面变化

### LLM Model settings 标签页
```
之前：
[测试配置] 按钮

现在：
[测试配置] [查看可用模型] 按钮（并排显示）
```

### Embedding settings 标签页
```
之前：
[测试配置] 按钮

现在：
[测试配置] [查看可用模型] 按钮（并排显示）
```

## 依赖项
- ✅ requests==2.32.5（已在requirements.txt中）
- ✅ 无需额外安装依赖

## 兼容性
- ✅ 向后兼容，不影响现有功能
- ✅ 支持Windows/Linux/macOS
- ✅ Python 3.9+

## 已知限制
1. Azure OpenAI需要正确的URL格式
2. 某些API可能有调用频率限制
3. 需要网络连接（本地Ollama除外）
4. 超时时间固定为30秒

## 未来计划
- [ ] 添加模型详细信息显示（参数量、上下文长度等）
- [ ] 支持模型收藏功能
- [ ] 添加模型性能对比
- [ ] 支持批量测试模型

## 测试建议

### 测试步骤
1. 启动应用程序
2. 进入"LLM Model settings"标签页
3. 填写API Key和Base URL
4. 点击"查看可用模型"
5. 验证模型列表是否正确显示
6. 选择一个模型并确认自动填入

### 测试用例
- ✅ OpenAI官方API
- ✅ DeepSeek API
- ✅ Ollama本地服务
- ✅ Gemini API
- ✅ 无效API Key处理
- ✅ 网络错误处理
- ✅ 空模型列表处理

## 问题反馈
如遇到问题，请提供：
1. 使用的API服务商
2. 错误日志信息
3. 配置的Base URL
4. 操作系统版本

## 贡献者
- 功能开发：Kiro AI Assistant
- 需求提出：用户反馈

---

**感谢使用AI小说生成器！** 🎉
