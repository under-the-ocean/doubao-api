#!/usr/bin/env python3
"""
豆包API使用示例
"""

from doubao_api import DoubaoAPI

# 示例1: 基本用法
print("=== 示例1: 基本用法 ===")
doubao = DoubaoAPI()
try:
    # 启动浏览器
    if doubao.start():
        # 发送消息
        response = doubao.send_message("你好，豆包")
        print(f"回复: {response}")
        
        # 发送第二条消息
        response = doubao.send_message("你能做什么")
        print(f"回复: {response}")
finally:
    # 停止浏览器
    doubao.stop()

print("\n=== 示例2: 使用上下文管理器 ===")
# 示例2: 使用上下文管理器
with DoubaoAPI() as doubao:
    # 发送消息
    response = doubao.send_message("什么是Python")
    print(f"回复: {response}")

print("\n=== 示例3: 自定义配置 ===")
# 示例3: 自定义配置
doubao = DoubaoAPI(
    browser={
        "type": "edge",
        "headless": False,
        "width": 1920,
        "height": 1080
    }
)
try:
    if doubao.start():
        response = doubao.send_message("如何学习Python")
        print(f"回复: {response}")
finally:
    doubao.stop()
