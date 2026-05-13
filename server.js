const express = require('express');
const http = require('http');
const WebSocket = require('ws');
const cors = require('cors');
const dotenv = require('dotenv');
const path = require('path');

dotenv.config();

const app = express();
const server = http.createServer(app);
const wss = new WebSocket.Server({ server });

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

const PORT = process.env.NODE_PORT || 3000;
const PYTHON_API = process.env.PYTHON_API || 'http://localhost:5000';

// Store connected clients
const clients = new Set();

// WebSocket connection handler
wss.on('connection', (ws) => {
  console.log('Client connected');
  clients.add(ws);

  ws.on('close', () => {
    console.log('Client disconnected');
    clients.delete(ws);
  });
});

// Broadcast to all connected clients
function broadcast(data) {
  clients.forEach(client => {
    if (client.readyState === WebSocket.OPEN) {
      client.send(JSON.stringify(data));
    }
  });
}

// Routes
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date() });
});

app.get('/api/contracts', async (req, res) => {
  try {
    const response = await fetch(`${PYTHON_API}/api/contracts`);
    const data = await response.json();
    res.json(data);
  } catch (error) {
    console.error('Error fetching contracts:', error);
    res.status(500).json({ error: 'Failed to fetch contracts' });
  }
});

app.get('/api/dashboard/stats', async (req, res) => {
  try {
    const response = await fetch(`${PYTHON_API}/api/dashboard/stats`);
    const data = await response.json();
    res.json(data);
  } catch (error) {
    console.error('Error fetching stats:', error);
    res.status(500).json({ error: 'Failed to fetch stats' });
  }
});

app.post('/api/contracts/:id/approve', async (req, res) => {
  try {
    const { id } = req.params;
    const { approved, notes } = req.body;
    
    const response = await fetch(`${PYTHON_API}/api/contracts/${id}/approve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ approved, notes })
    });
    
    const data = await response.json();
    broadcast({ type: 'contract_updated', contract: data });
    res.json(data);
  } catch (error) {
    console.error('Error approving contract:', error);
    res.status(500).json({ error: 'Failed to approve contract' });
  }
});

app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

server.listen(PORT, () => {
  console.log(`🦂 Sabertooth Server running on port ${PORT}`);
  console.log(`Dashboard: http://localhost:${PORT}`);
});
