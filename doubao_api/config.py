import json
import os

def load_config(config_path=None):
    """
    加载配置文件
    
    Args:
        config_path (str, optional): 配置文件路径. 默认为 None，使用默认路径
    
    Returns:
        dict: 配置字典
    """
    if config_path is None:
        # 使用默认配置路径
        config_path = os.path.join(os.getcwd(), 'config.json')
    
    if not os.path.exists(config_path):
        # 返回默认配置
        return {
            "browser": {
                "type": "edge",
                "headless": False,
                "width": 1920,
                "height": 1080,
                "path": "",
                "cache_dir": ""
            },
            "selectors": {
                "input": [
                    "textarea",
                    "input[type='text']",
                    "[data-testid='chat-input']",
                    ".chat-input"
                ],
                "send": [
                    "button:has-text('发送')",
                    "button:has-text('Send')",
                    "[data-testid='send-button']",
                    ".send-button",
                    "button[type='submit']"
                ],
                "reply": [
                    "//*[@id='chat-route-layout']/div/main/div/div[2]/div[1]/div/div[1]/div/div/div[2]/div[2]/div/div/div/div/div/div/div[1]/div/div[2]/div",
                    "[data-testid='message_text_content']",
                    "//*[@id='chat-route-layout']/div/main/div/div[2]/div[1]/div/div[1]/div/div/div[2]/div[4]/div/div/div/div/div/div/div[1]/div/div/div/div[1]",
                    ".reply-content",
                    ".message-content",
                    "[data-testid='message-content']",
                    ".chat-message"
                ]
            }
        }
    
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)
