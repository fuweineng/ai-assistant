import React from 'react';
import './Sidebar.css';

interface SidebarProps {
  currentView: string;
  onViewChange: (view: string) => void;
}

const navItems = [
  { id: 'chat', icon: '💬', label: '对话' },
  { id: 'files', icon: '📁', label: '文件库' },
  { id: 'tasks', icon: '📋', label: '任务' },
  { id: 'knowledge', icon: '🧠', label: '知识库' },
  { id: 'settings', icon: '⚙️', label: '设置' },
];

export function Sidebar({ currentView, onViewChange }: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="sidebar-title">AI Assistant</div>
      <nav className="nav-list">
        {navItems.map(item => (
          <div
            key={item.id}
            className={`nav-item ${currentView === item.id ? 'active' : ''}`}
            onClick={() => onViewChange(item.id)}
          >
            <span className="nav-icon">{item.icon}</span>
            <span className="nav-label">{item.label}</span>
          </div>
        ))}
      </nav>
    </aside>
  );
}
