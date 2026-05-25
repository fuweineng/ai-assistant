"""Intent Classifier."""

from typing import Literal

IntentType = Literal["file", "system", "app", "browser", "search", "general"]


class IntentClassifier:
    """Classifies user intent."""

    INTENT_PATTERNS = {
        "file": ["列出", "list", "查找", "find", "搜索", "search", "读取", "read", "写入", "write", "文件", "file", "folder", "文件夹", "桌面", "desktop", "documents"],
        "system": ["系统", "system", "设置", "settings", "进程", "process", "服务", "service", "内存", "memory", "CPU", "cpu", "网络", "network", "配置", "config", "关机", "shutdown", "重启", "reboot", "info", "information"],
        "app": ["启动", "launch", "启动应用", "start", "关闭", "close", "quit", "打开", "open", "应用", "app", "程序", "program", "运行", "run", "wechat", "chrome", "微信", "browser"],
        "browser": ["浏览器", "browser", "网页", "webpage", "website", "访问", "visit", "导航", "navigate", "github", "google", "搜索网页"],
        "search": ["搜索", "search", "查询", "query", "联网", "online", "百度", "baidu", "Google", "上网", "web", "lookup", "research"],
    }

    def classify(self, user_input: str) -> IntentType:
        user_lower = user_input.lower()
        for intent, keywords in self.INTENT_PATTERNS.items():
            if any(kw.lower() in user_lower for kw in keywords):
                return intent
        return "general"
