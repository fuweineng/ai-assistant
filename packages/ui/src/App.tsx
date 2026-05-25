import React, { useState, useCallback } from 'react';
import { Sidebar } from './components/Sidebar';
import { ChatPanel } from './components/ChatPanel';
import { TaskPanel } from './components/TaskPanel';
import './styles/App.css';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  agent?: string;
  timestamp: number;
}

export function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: '你好！我是 AI Assistant，可以帮助你完成文件操作、系统管理、搜索等任务。有什么我可以帮你的吗？',
      agent: 'system',
      timestamp: Date.now()
    }
  ]);
  const [currentView, setCurrentView] = useState('chat');
  const [mode, setMode] = useState<'efficiency' | 'privacy'>('efficiency');

  const sendMessage = useCallback(async (text: string) => {
    const userMsg: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: text,
      timestamp: Date.now()
    };
    setMessages(prev => [...prev, userMsg]);

    // Simulate agent response
    setTimeout(() => {
      const intents = ['file', 'system', 'app', 'browser', 'search'];
      const keywords: Record<string, string[]> = {
        file: ['文件', '列出', '读取', '搜索'],
        system: ['系统', '进程', '内存', 'CPU'],
        app: ['启动', '关闭', '打开'],
        browser: ['网页', '浏览器', '网站'],
        search: ['搜索', '联网']
      };

      let intent = 'general';
      for (const [i, kws] of Object.entries(keywords)) {
        if (kws.some(k => text.includes(k))) {
          intent = i;
          break;
        }
      }

      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `[${intent}-agent] 处理: ${text}`,
        agent: intent,
        timestamp: Date.now()
      };
      setMessages(prev => [...prev, assistantMsg]);
    }, 500);
  }, []);

  return (
    <div className="app">
      <Sidebar currentView={currentView} onViewChange={setCurrentView} />
      <main className="main-content">
        <header className="header">
          <h1>{currentView === 'chat' ? '新对话' : currentView}</h1>
          <span className={`mode-badge ${mode}`}>
            {mode === 'efficiency' ? '效率模式' : '隐私模式'}
          </span>
        </header>
        <ChatPanel messages={messages} onSend={sendMessage} />
      </main>
      <TaskPanel />
    </div>
  );
}
