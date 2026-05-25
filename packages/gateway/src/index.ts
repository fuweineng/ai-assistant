import express, { Request, Response } from 'express';
import { WebSocketServer, WebSocket } from 'ws';
import { v4 as uuidv4 } from 'uuid';

const app = express();
app.use(express.json());

interface Session {
  id: string;
  ws: WebSocket;
  userId: string;
  createdAt: number;
  messageCount: number;
}

interface Message {
  type: 'chat' | 'ping' | 'config';
  sessionId?: string;
  content?: string;
  config?: Record<string, unknown>;
}

const sessions = new Map<string, Session>();
const MESSAGE_QUEUE_LIMIT = 100;

// Lane management: serialize messages per session
const lanes = new Map<string, Promise<void>>();

app.get('/health', (_req: Request, res: Response) => {
  res.json({ status: 'ok', sessions: sessions.size });
});

app.post('/api/chat', async (req: Request, res: Response) => {
  const { message, sessionId, userId = 'default' } = req.body;
  
  if (!message) {
    return res.status(400).json({ error: 'message required' });
  }

  // Create or use session
  let sid = sessionId;
  if (!sid || !sessions.has(sid)) {
    sid = uuidv4();
  }

  const response = await processMessage(sid, message, userId);
  res.json({ sessionId: sid, response });
});

async function processMessage(sessionId: string, message: string, userId: string): Promise<string> {
  // In production, this would call agent-core via gRPC
  // For now, echo with intent classification simulation
  const intents = ['file', 'system', 'app', 'browser', 'search'];
  const keywords: Record<string, string[]> = {
    file: ['文件', '列出', '读取', '搜索'],
    system: ['系统', '进程', '内存', 'CPU'],
    app: ['启动', '关闭', '打开'],
    browser: ['网页', '浏览器', '网站'],
    search: ['搜索', '联网', '查询']
  };

  let intent = 'general';
  for (const [i, kws] of Object.entries(keywords)) {
    if (kws.some(k => message.includes(k))) {
      intent = i;
      break;
    }
  }

  return `[${intent}-agent] 处理: ${message}`;
}

const server = app.listen(8080, () => {
  console.log('Gateway listening on :8080');
  console.log('HTTP endpoints:');
  console.log('  GET  /health - Health check');
  console.log('  POST /api/chat - Send message');
  console.log('WebSocket: ws://localhost:8080');
});

const wss = new WebSocketServer({ server });

wss.on('connection', (ws) => {
  const sessionId = uuidv4();
  const session: Session = {
    id: sessionId,
    ws,
    userId: 'default',
    createdAt: Date.now(),
    messageCount: 0
  };
  sessions.set(sessionId, session);
  console.log(`Session connected: ${sessionId}`);

  ws.on('message', (data) => {
    try {
      const msg: Message = JSON.parse(data.toString());
      handleMessage(sessionId, msg);
    } catch (e) {
      ws.send(JSON.stringify({ type: 'error', error: 'Invalid JSON' }));
    }
  });

  ws.on('close', () => {
    sessions.delete(sessionId);
    console.log(`Session disconnected: ${sessionId}`);
  });

  // Send welcome
  ws.send(JSON.stringify({ type: 'connected', sessionId }));
});

async function handleMessage(sessionId: string, msg: Message) {
  const session = sessions.get(sessionId);
  if (!session) return;

  if (msg.type === 'ping') {
    session.ws.send(JSON.stringify({ type: 'pong' }));
    return;
  }

  if (msg.type === 'chat' && msg.content) {
    session.messageCount++;
    
    // Check rate limit
    if (session.messageCount > MESSAGE_QUEUE_LIMIT) {
      session.ws.send(JSON.stringify({
        type: 'error',
        error: 'Rate limit exceeded'
      }));
      return;
    }

    const response = await processMessage(sessionId, msg.content, session.userId);
    session.ws.send(JSON.stringify({
      type: 'response',
      sessionId,
      content: response,
      timestamp: Date.now()
    }));
  }
}
