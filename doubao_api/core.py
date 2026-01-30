import os
import time
from playwright.sync_api import sync_playwright
from .config import load_config

class DoubaoAPI:
    """
    豆包API类，用于与豆包进行交互
    """
    
    def __init__(self, config_path=None, **kwargs):
        """
        初始化豆包API
        
        Args:
            config_path (str, optional): 配置文件路径. 默认为 None
            **kwargs: 额外的配置参数，会覆盖配置文件中的设置
        """
        # 加载配置
        self.config = load_config(config_path)
        
        # 应用额外的配置参数
        for key, value in kwargs.items():
            if '.' in key:
                # 处理嵌套配置，如 browser.type
                parts = key.split('.')
                current = self.config
                for part in parts[:-1]:
                    if part not in current:
                        current[part] = {}
                    current = current[part]
                current[parts[-1]] = value
            else:
                self.config[key] = value
        
        # 初始化属性
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None
    
    def start(self):
        """
        启动浏览器并打开豆包
        
        Returns:
            bool: 是否成功启动
        """
        try:
            # 启动Playwright
            self.playwright = sync_playwright().start()
            
            # 获取配置
            browser_config = self.config.get('browser', {})
            browser_type = browser_config.get('type', 'edge')
            headless = browser_config.get('headless', False)
            width = browser_config.get('width', 1920)
            height = browser_config.get('height', 1080)
            browser_path = browser_config.get('path', '')
            cache_dir = browser_config.get('cache_dir', '')
            
            # 处理缓存目录
            if not cache_dir:
                cache_dir = os.path.join(os.getcwd(), 'browser_cache')
                print(f"使用默认缓存目录: {cache_dir}")
            else:
                print(f"使用指定缓存目录: {cache_dir}")
            
            # 确保缓存目录存在
            os.makedirs(cache_dir, exist_ok=True)
            
            # 自动检测浏览器路径
            if not browser_path:
                if browser_type == 'edge':
                    # Edge浏览器默认路径
                    edge_paths = [
                        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
                    ]
                    for path in edge_paths:
                        if os.path.exists(path):
                            browser_path = path
                            break
                elif browser_type == 'firefox':
                    # Firefox浏览器默认路径
                    firefox_paths = [
                        r"C:\Program Files\Mozilla Firefox\firefox.exe",
                        r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe"
                    ]
                    for path in firefox_paths:
                        if os.path.exists(path):
                            browser_path = path
                            break
            
            # 启动浏览器并创建上下文
            launch_options = {"headless": headless}
            if browser_path:
                launch_options["executable_path"] = browser_path
            
            # 创建持久化上下文
            if browser_type == 'edge' or browser_type == 'chrome':
                self.context = self.playwright.chromium.launch_persistent_context(
                    cache_dir,
                    **launch_options,
                    viewport={"width": width, "height": height}
                )
            elif browser_type == 'firefox':
                self.context = self.playwright.firefox.launch_persistent_context(
                    cache_dir,
                    **launch_options,
                    viewport={"width": width, "height": height}
                )
            elif browser_type == 'webkit':
                self.context = self.playwright.webkit.launch_persistent_context(
                    cache_dir,
                    **launch_options,
                    viewport={"width": width, "height": height}
                )
            else:
                print(f"不支持的浏览器类型: {browser_type}")
                return False
            
            # 创建页面并打开豆包
            self.page = self.context.new_page()
            self.page.goto("https://www.doubao.com/")
            print(f"已打开{browser_type}浏览器，访问豆包")
            if browser_path:
                print(f"使用的浏览器路径: {browser_path}")
            else:
                print("使用的是Playwright默认浏览器")
            
            # 等待页面加载
            print("等待页面加载...")
            try:
                self.page.wait_for_load_state("load", timeout=60000)
                print("页面基本加载完成")
            except Exception as e:
                print(f"页面加载超时，继续执行: {e}")
            
            # 等待一段时间，让页面完全加载
            time.sleep(3)
            
            # 检查登录状态
            print("检查登录状态...")
            
            # 检查是否存在登录按钮
            login_button_selector = "button:has-text('登录')", "button:has-text('Sign in')"
            is_logged_in = True
            
            for selector in login_button_selector:
                try:
                    if self.page.query_selector(selector):
                        is_logged_in = False
                        break
                except:
                    pass
            
            if not is_logged_in:
                print("未登录，请先登录豆包...")
                print("请在浏览器中完成登录操作，登录完成后按回车键继续...")
                input("按回车键继续...")
                # 等待登录完成后页面加载
                print("等待登录后页面加载...")
                try:
                    self.page.wait_for_load_state("load", timeout=60000)
                    print("登录后页面基本加载完成")
                except Exception as e:
                    print(f"登录后页面加载超时，继续执行: {e}")
                time.sleep(3)
            else:
                print("已登录，正在开启新对话...")
                
                # 尝试点击新对话按钮
                try:
                    # 从配置文件读取新对话按钮选择器
                    selectors_config = self.config.get('selectors', {})
                    new_chat_selectors = selectors_config.get('new_chat', [
                        "button:has-text('新对话')",
                        "button:has-text('New Chat')",
                        "[data-testid='new-chat-button']",
                        ".new-chat-button"
                    ])
                    
                    for selector in new_chat_selectors:
                        try:
                            button = self.page.query_selector(selector)
                            if button:
                                button.click()
                                print("已开启新对话")
                                break
                        except:
                            pass
                    else:
                        print("未找到新对话按钮，已进入豆包主页")
                except Exception as e:
                    print(f"开启新对话时出错: {e}")
            
            return True
        except Exception as e:
            print(f"启动浏览器时出错: {e}")
            self.stop()
            return False
    
    def send_message(self, message):
        """
        发送消息给豆包
        
        Args:
            message (str): 要发送的消息
            
        Returns:
            str: 豆包的回复
        """
        if not self.page:
            print("浏览器未启动，请先调用 start() 方法")
            return ""
        
        try:
            print(f"发送消息: {message}")
            
            # 从配置文件读取选择器
            selectors_config = self.config.get('selectors', {})
            input_selectors = selectors_config.get('input', [
                "textarea",
                "input[type='text']",
                "[data-testid='chat-input']",
                ".chat-input"
            ])
            
            # 找到输入框
            input_element = None
            for selector in input_selectors:
                try:
                    input_element = self.page.query_selector(selector)
                    if input_element:
                        break
                except:
                    pass
            
            if not input_element:
                print("未找到输入框，请检查页面是否加载正确")
                return ""
            
            # 输入消息
            input_element.fill(message)
            
            # 找到发送按钮
            send_selectors = selectors_config.get('send', [
                "button:has-text('发送')",
                "button:has-text('Send')",
                "[data-testid='send-button']",
                ".send-button",
                "button[type='submit']"
            ])
            
            send_button = None
            for selector in send_selectors:
                try:
                    send_button = self.page.query_selector(selector)
                    if send_button:
                        break
                except:
                    pass
            
            if send_button:
                send_button.click()
            else:
                # 如果找不到发送按钮，尝试按Enter键
                input_element.press("Enter")
            
            print("消息已发送，等待回复...")
            
            # 等待加载按钮消失
            print("等待加载按钮消失...")
            try:
                loading_selector = "div[data-testid='chat_input_local_break_button']"
                try:
                    self.page.wait_for_selector(loading_selector, timeout=10000)
                    print("加载按钮已出现")
                except:
                    print("未检测到加载按钮出现")
                
                self.page.wait_for_selector(loading_selector, state="hidden", timeout=60000)
                print("加载按钮已消失，回复已完成")
            except Exception as e:
                print(f"等待加载按钮消失时出错: {e}")
                print("继续等待一段时间...")
                time.sleep(5)
            
            print("等待完成，开始查找回复内容...")
            
            # 尝试重新加载页面或等待稳定
            try:
                self.page.title()
            except Exception as e:
                print(f"页面可能已导航，重新获取页面...: {e}")
                time.sleep(2)
            
            # 从配置文件读取回复内容选择器
            reply_selectors = selectors_config.get('reply', [
                "//*[@id='chat-route-layout']/div/main/div/div[2]/div[1]/div/div[1]/div/div/div[2]/div[2]/div/div/div/div/div/div/div[1]/div/div[2]/div",
                "[data-testid='message_text_content']",
                ".reply-content",
                ".message-content",
                "[data-testid='message-content']",
                ".chat-message"
            ])
            
            # 添加更多通用的选择器
            reply_selectors.extend([
                ".markdown",
                ".prose",
                ".rich-text",
                "div[class*='message']",
                "div[class*='reply']",
                "//div[contains(@class, 'message')]",
                "//div[contains(@class, 'reply')]"
            ])
            
            reply_elements = []
            found_selector = ""
            
            for selector in reply_selectors:
                try:
                    print(f"尝试选择器: {selector}")
                    # 尝试使用XPath或CSS选择器
                    if selector.startswith('//'):
                        # 使用XPath
                        elements = self.page.query_selector_all(selector)
                    else:
                        # 使用CSS选择器
                        elements = self.page.query_selector_all(selector)
                    
                    print(f"找到 {len(elements)} 个元素")
                    
                    if elements:
                        reply_elements = elements
                        found_selector = selector
                        break
                except Exception as e:
                    print(f"尝试选择器 {selector} 时出错: {e}")
                    if "Execution context was destroyed" in str(e):
                        print("执行上下文被销毁，等待后继续...")
                        time.sleep(2)
                    pass
            
            if reply_elements:
                # 获取最后一条回复
                last_reply = reply_elements[-1]
                reply_text = last_reply.text_content().strip()
                print(f"使用选择器 {found_selector} 找到回复")
                
                # 处理回复文本
                lines = reply_text.split('\n')
                cleaned_lines = []
                for line in lines:
                    line = line.strip()
                    if line:
                        cleaned_lines.append(line)
                
                if cleaned_lines:
                    reply_text = '\n'.join(cleaned_lines)
                    print(f"\n豆包: {reply_text}")
                    return reply_text
                else:
                    print("回复内容为空")
                    return ""
            else:
                # 尝试获取页面所有文本内容作为备选方案
                print("尝试获取页面所有文本内容...")
                try:
                    page_text = self.page.text_content()
                    if "豆包" in page_text:
                        lines = page_text.split('\n')
                        reply_lines = []
                        capture = False
                        for line in lines:
                            line = line.strip()
                            if line and "豆包" in line:
                                capture = True
                            if capture and line:
                                reply_lines.append(line)
                            if capture and len(reply_lines) > 5:
                                break
                        if reply_lines:
                            reply_text = '\n'.join(reply_lines)
                            print(f"\n豆包: {reply_text}")
                            return reply_text
                        else:
                            print("未找到回复内容，请检查页面是否加载正确")
                            return ""
                    else:
                        print("未找到回复内容，请检查页面是否加载正确")
                        return ""
                except Exception as e:
                    print(f"获取页面内容时出错: {e}")
                    return ""
        except Exception as e:
            print(f"发送消息时出错: {e}")
            return ""
    
    def stop(self):
        """
        停止浏览器并清理资源
        """
        try:
            if self.page:
                self.page.close()
                self.page = None
            if self.context:
                self.context.close()
                self.context = None
            if self.playwright:
                self.playwright.stop()
                self.playwright = None
            print("浏览器已停止")
        except Exception as e:
            print(f"停止浏览器时出错: {e}")
    
    def __enter__(self):
        """
        进入上下文管理器
        """
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        退出上下文管理器
        """
        self.stop()
