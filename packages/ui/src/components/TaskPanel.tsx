import React from 'react';
import './TaskPanel.css';

const mockTasks = [
  { id: 1, text: '列出桌面文件', status: 'done' },
  { id: 2, text: '查看系统信息', status: 'done' },
  { id: 3, text: '搜索文档', status: 'running' },
];

export function TaskPanel() {
  return (
    <aside className="task-panel">
      <h3>当前任务</h3>
      <div className="task-item">
        <span className="status running"></span>
        <span>等待输入</span>
      </div>

      <h3>最近历史</h3>
      {mockTasks.map(task => (
        <div key={task.id} className="task-item">
          <span className={`status ${task.status}`}></span>
          <span>{task.text}</span>
        </div>
      ))}
    </aside>
  );
}
