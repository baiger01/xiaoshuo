# 模型列表获取功能说明

## 新增功能

本次更新为AI小说生成器添加了**查看可用模型**功能，让用户可以直接从API服务商获取可用模型列表，无需手动查找文档。

## 功能位置

### 1. LLM模型配置
- 位置：`LLM Model settings` 标签页
- 按钮：**查看可用模型**（绿色按钮，位于"测试配置"按钮旁边）

### 2. Embedding模型配置
- 位置：`Embedding settings` 标签页
- 按钮：**查看可用模型**（绿色按钮，位于"测试配置"按钮旁边）

## 使用方法

### 步骤1：配置API信息
在点击"查看可用模型"之前，请先填写：
- **API Key**：你的API密钥
- **Base URL**：API服务地址
- **接口格式**：选择对应的服务商（OpenAI、DeepSeek、Gemini等）

### 步骤2：获取模型列表
1. 点击**查看可用模型**按钮
2. 系统会自动连接API并获取可用模型列表
3. 日志区域会显示获取进度和结果

### 步骤3：选择模型
1. 获取成功后会弹出模型选择对话框
2. 可以使用搜索框快速筛选模型
3. 点击想要使用的模型名称
4. 模型名称会自动填入配置中

## 支持的服务商

### LLM模型
- ✅ **OpenAI** - 官方API和兼容接口
- ✅ **DeepSeek** - DeepSeek API
- ✅ **Gemini** - Google Gemini API
- ✅ **Ollama** - 本地Ollama服务
- ✅ **Azure OpenAI** - Azure OpenAI部署
- ✅ **ML Studio** - ML Studio服务
- ✅ **阿里云百炼** - 阿里云服务
- ✅ **火山引擎** - 火山引擎服务
- ✅ **硅基流动** - 硅基流动服务
- ✅ **Grok** - xAI Grok服务

### Embedding模型
- ✅ **OpenAI** - text-embedding系列
- ✅ **DeepSeek** - DeepSeek Embedding
- ✅ **Gemini** - Gemini Embedding模型
- ✅ **Ollama** - 本地Embedding模型
- ✅ **阿里云百炼** - 阿里云Embedding
- ✅ **硅基流动** - 硅基流动Embedding

## 常见问题

### Q1: 点击按钮后没有反应？
**A:** 请检查：
1. API Key是否正确填写
2. Base URL格式是否正确
3. 网络连接是否正常
4. 查看日志区域的错误信息

### Q2: 提示"获取模型列表失败"？
**A:** 可能的原因：
1. API Key无效或已过期
2. Base URL配置错误
3. 网络连接问题（可能需要配置代理）
4. API服务商暂时不可用

### Q3: Ollama获取不到模型？
**A:** 请确保：
1. Ollama服务已启动（运行 `ollama serve`）
2. Base URL正确（通常是 `http://localhost:11434`）
3. 已经下载了至少一个模型（运行 `ollama pull <model-name>`）

### Q4: Azure OpenAI如何使用？
**A:** Azure OpenAI显示的是部署名称，不是模型名称：
1. 确保Base URL格式正确
2. API Key使用Azure的api-key格式
3. 选择的是你在Azure门户中创建的部署名称

### Q5: Gemini模型名称很长？
**A:** Gemini的模型名称格式为 `gemini-xxx`，系统会自动过滤：
- LLM模型：显示所有支持generateContent的模型
- Embedding模型：只显示包含"embedding"的模型

## 技术实现

新增文件：`model_fetcher.py`
- `fetch_models()` - 获取LLM模型列表
- `fetch_embedding_models()` - 获取Embedding模型列表
- 支持多种API格式的自动适配

修改文件：
- `ui/config_tab.py` - 添加"查看可用模型"按钮
- `ui/main_window.py` - 添加模型获取和选择对话框逻辑

## 注意事项

1. **API调用限制**：某些服务商可能对API调用有频率限制
2. **网络要求**：需要能够访问对应的API服务
3. **代理设置**：如果需要代理，请在"Proxy setting"标签页配置
4. **超时时间**：默认30秒超时，网络较慢时可能需要等待

## 示例截图说明

使用流程：
1. 填写API配置 → 2. 点击"查看可用模型" → 3. 在弹窗中选择模型 → 4. 模型自动填入

## 更新日志

**v1.0** (2026-01-14)
- ✨ 新增：LLM模型列表获取功能
- ✨ 新增：Embedding模型列表获取功能
- ✨ 新增：模型选择对话框（支持搜索）
- ✨ 支持：10+种主流API服务商
- 🎨 优化：配置界面布局
