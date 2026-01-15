#novel_generator/common.py
# -*- coding: utf-8 -*-
"""
通用重试、清洗、日志工具
"""
import logging
import re
import time
import traceback
logging.basicConfig(
    filename='app.log',      # 日志文件名
    filemode='a',            # 追加模式（'w' 会覆盖）
    level=logging.INFO,      # 记录 INFO 及以上级别的日志
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
def call_with_retry(func, max_retries=3, sleep_time=2, fallback_return=None, **kwargs):
    """
    通用的重试机制封装。
    :param func: 要执行的函数
    :param max_retries: 最大重试次数
    :param sleep_time: 重试前的等待秒数
    :param fallback_return: 如果多次重试仍失败时的返回值
    :param kwargs: 传给func的命名参数
    :return: func的结果，若失败则返回 fallback_return
    """
    for attempt in range(1, max_retries + 1):
        try:
            return func(**kwargs)
        except Exception as e:
            logging.warning(f"[call_with_retry] Attempt {attempt} failed with error: {e}")
            traceback.print_exc()
            if attempt < max_retries:
                time.sleep(sleep_time)
            else:
                logging.error("Max retries reached, returning fallback_return.")
                return fallback_return

def remove_think_tags(text: str) -> str:
    """移除 <think>...</think> 包裹的内容"""
    return re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)

def debug_log(prompt: str, response_content: str):
    logging.info(
        f"\n[#########################################  Prompt  #########################################]\n{prompt}\n"
    )
    logging.info(
        f"\n[######################################### Response #########################################]\n{response_content}\n"
    )

def invoke_with_cleaning(llm_adapter, prompt: str, max_retries: int = 3, stream_callback=None) -> str:
    """调用 LLM 并清理返回结果，支持流式输出"""
    print("\n" + "="*100)
    print("📤 发送到 LLM 的提示词:")
    print("-"*100)
    print(prompt[:1000] + "..." if len(prompt) > 1000 else prompt)
    print("="*100 + "\n")
    
    result = ""
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            print(f"🔄 正在调用LLM... (尝试 {retry_count + 1}/{max_retries})")
            print(f"🔍 stream_callback存在: {stream_callback is not None}")
            print(f"🔍 llm_adapter有invoke_stream: {hasattr(llm_adapter, 'invoke_stream')}")
            
            # 判断是否使用流式输出
            if stream_callback and hasattr(llm_adapter, 'invoke_stream'):
                print("🌊 使用流式调用模式")
                # 流式调用
                raw_result = llm_adapter.invoke_stream(prompt, callback=stream_callback)
            else:
                print("📦 使用普通调用模式")
                # 普通调用
                raw_result = llm_adapter.invoke(prompt)
            
            # 详细的调试输出
            print("\n" + "="*100)
            print("📥 LLM 返回的原始内容:")
            print("-"*100)
            print(f"🔍 返回类型: {type(raw_result)}")
            print(f"🔍 返回值: {repr(raw_result)[:200] if raw_result else 'None/空'}")
            
            # 处理返回值
            if raw_result is None:
                result = ""
                print("⚠️ LLM返回None!")
            elif hasattr(raw_result, 'content'):
                # 如果返回的是消息对象
                result = raw_result.content if raw_result.content else ""
                print(f"📦 从消息对象提取content: {result[:200] if result else '空'}...")
            else:
                result = str(raw_result) if raw_result else ""
            
            if result:
                print(f"\n📊 返回内容长度: {len(result)} 字符")
                print(result[:500] + "..." if len(result) > 500 else result)
            else:
                print("⚠️ 返回内容为空!")
            print("="*100 + "\n")
            
            # 清理结果中的特殊格式标记
            if result:
                result = result.replace("```", "").strip()
                # 移除可能的think标签
                result = remove_think_tags(result)
            
            if result:
                logging.info(f"LLM调用成功，返回{len(result)}字符")
                return result
            else:
                print(f"⚠️ 清理后内容为空，重试中... ({retry_count + 1}/{max_retries})")
                logging.warning(f"LLM返回空内容，重试 {retry_count + 1}/{max_retries}")
                retry_count += 1
                time.sleep(1)  # 等待1秒后重试
                
        except Exception as e:
            print(f"❌ 调用失败 ({retry_count + 1}/{max_retries}): {str(e)}")
            logging.error(f"LLM调用异常: {str(e)}")
            import traceback
            error_trace = traceback.format_exc()
            print(f"🐛 详细错误:\n{error_trace}")
            logging.error(f"详细错误: {error_trace}")
            retry_count += 1
            if retry_count >= max_retries:
                raise e
            time.sleep(2)  # 出错后等待2秒再重试
    
    logging.warning(f"LLM调用{max_retries}次后仍返回空内容")
    return result

