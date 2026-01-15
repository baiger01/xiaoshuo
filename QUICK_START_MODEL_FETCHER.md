# 快速开始 - 查看可用模型功能

## 🚀 5分钟快速上手

### 第一步：打开配置页面
1. 启动AI小说生成器
2. 点击顶部的 **"LLM Model settings"** 标签页

### 第二步：填写基本配置
```
API Key: sk-xxxxxxxxxxxxxxxx
Base URL: https://api.openai.com/v1
接口格式: OpenAI
```

### 第三步：获取模型列表
1. 点击绿色的 **"查看可用模型"** 按钮
2. 等待几秒钟，系统会自动连接API
3. 日志区域会显示：`✅ 成功获取 XX 个可用模型`

### 第四步：选择模型
1. 弹出的对话框会显示所有可用模型
2. 可以在搜索框输入关键词快速筛选
3. 点击想要的模型名称
4. 模型会自动填入"模型名称"输入框

### 完成！🎉
现在你可以使用选中的模型开始创作小说了！

---

## 📋 常用服务商配置示例

### OpenAI 官方
```
接口格式: OpenAI
Base URL: https://api.openai.com/v1
API Key: sk-proj-xxxxx
常见模型: gpt-4, gpt-4-turbo, gpt-3.5-turbo
```

### DeepSeek
```
接口格式: DeepSeek
Base URL: https://api.deepseek.com/v1
API Key: sk-xxxxx
常见模型: deepseek-chat, deepseek-coder
```

### Ollama 本地
```
接口格式: Ollama
Base URL: http://localhost:11434
API Key: （留空）
常见模型: llama2, mistral, qwen, gemma
```

### Google Gemini
```
接口格式: Gemini
Base URL: （留空或默认）
API Key: AIzaxxxxx
常见模型: gemini-pro, gemini-pro-vision
```

### Azure OpenAI
```
接口格式: Azure OpenAI
Base URL: https://your-resource.openai.azure.com/openai/deployments/your-deployment/chat/completions?api-version=2024-02-15-preview
API Key: your-azure-key
注意: 显示的是部署名称，不是模型名称
```

---

## 🔧 Embedding模型配置

### 步骤相同，位置不同
1. 点击 **"Embedding settings"** 标签页
2. 填写Embedding API配置
3. 点击 **"查看可用模型"** 按钮
4. 选择Embedding模型

### OpenAI Embedding
```
接口格式: OpenAI
Base URL: https://api.openai.com/v1
API Key: sk-xxxxx
常见模型: text-embedding-ada-002, text-embedding-3-small
```

### Ollama Embedding
```
接口格式: Ollama
Base URL: http://localhost:11434
API Key: （留空）
常见模型: nomic-embed-text, mxbai-embed-large
```

---

## ⚠️ 常见问题快速解决

### 问题1：点击按钮没反应
**解决方案：**
- 检查API Key是否填写
- 检查Base URL格式是否正确
- 查看日志区域的错误信息

### 问题2：提示"获取失败"
**解决方案：**
- 验证API Key是否有效
- 检查网络连接
- 如需代理，在"Proxy setting"配置

### 问题3：Ollama获取不到模型
**解决方案：**
```bash
# 1. 启动Ollama服务
ollama serve

# 2. 下载至少一个模型
ollama pull llama2

# 3. 验证模型列表
ollama list
```

### 问题4：模型列表为空
**解决方案：**
- 确认API服务商支持模型列表接口
- 检查API权限是否足够
- 尝试手动输入已知的模型名称

---

## 💡 使用技巧

### 技巧1：快速搜索模型
在模型选择对话框中：
- 输入 `gpt-4` 快速找到GPT-4系列
- 输入 `turbo` 找到所有turbo版本
- 输入 `embed` 找到embedding模型

### 技巧2：测试配置
在选择模型后：
1. 点击"测试配置"按钮
2. 验证模型是否可用
3. 查看响应速度

### 技巧3：保存配置
选择模型后记得：
1. 点击"💾 保存"按钮
2. 配置会持久化到config.json
3. 下次启动自动加载

### 技巧4：多配置管理
可以创建多个配置：
1. 点击"➕ 新增"创建新配置
2. 为不同任务使用不同模型
3. 在"Config choose"选择使用哪个配置

---

## 📊 推荐配置方案

### 方案1：高质量创作（推荐）
```
生成架构: GPT-4 或 Gemini 2.5 Pro
生成大目录: GPT-4 或 DeepSeek V3
生成草稿: DeepSeek V3（性价比高）
定稿章节: GPT-4 或 Claude
一致性审校: DeepSeek V3
```

### 方案2：经济实惠
```
全部使用: DeepSeek V3
Embedding: text-embedding-ada-002
```

### 方案3：本地离线
```
全部使用: Ollama (llama2/mistral)
Embedding: nomic-embed-text
注意: 需要较好的硬件配置
```

---

## 🎯 下一步

配置完成后，你可以：
1. 前往"Main"标签页开始创作
2. 设置小说主题和参数
3. 点击"Step1. 生成设定"开始

**祝你创作愉快！** ✨

---

## 📞 需要帮助？

- 查看完整文档：`MODEL_FETCHER_README.md`
- 查看更新日志：`CHANGELOG_MODEL_FETCHER.md`
- 运行测试脚本：`python test_model_fetcher.py`
