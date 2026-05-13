// WebSocket connection for real-time updates
let ws = null;
let reconnectAttempts = 0;
const MAX_RECONNECT_ATTEMPTS = 5;

// Initialize WebSocket
function initWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    ws = new WebSocket(`${protocol}//${window.location.host}`);

    ws.onopen = () => {
        console.log('Connected to server');
        updateConnectionStatus(true);
        reconnectAttempts = 0;
        loadContracts();
        loadStats();
    };

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        handleWebSocketMessage(data);
    };

    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        updateConnectionStatus(false);
    };

    ws.onclose = () => {
        console.log('Disconnected from server');
        updateConnectionStatus(false);
        
        // Attempt to reconnect
        if (reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
            setTimeout(() => {
                reconnectAttempts++;
                console.log(`Reconnecting... (attempt ${reconnectAttempts})`);
                initWebSocket();
            }, 3000);
        }
    };
}

// Update connection status indicator
function updateConnectionStatus(connected) {
    const statusDot = document.getElementById('connection-status');
    const statusText = document.getElementById('status-text');
    
    if (connected) {
        statusDot.classList.add('connected');
        statusText.textContent = 'Connected';
    } else {
        statusDot.classList.remove('connected');
        statusText.textContent = 'Disconnected';
    }
}

// Handle WebSocket messages
function handleWebSocketMessage(data) {
    if (data.type === 'contract_updated') {
        loadContracts();
        loadStats();
        showNotification('Contract updated!', 'success');
    }
}

// Load contracts from API
async function loadContracts() {
    try {
        const response = await fetch('/api/contracts');
        const contracts = await response.json();
        displayContracts(contracts);
    } catch (error) {
        console.error('Error loading contracts:', error);
        showNotification('Failed to load contracts', 'error');
    }
}

// Load dashboard statistics
async function loadStats() {
    try {
        const response = await fetch('/api/dashboard/stats');
        const stats = await response.json();
        updateStats(stats);
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Display contracts in the grid
function displayContracts(contracts) {
    const container = document.getElementById('contracts-container');
    
    if (!contracts || contracts.length === 0) {
        container.innerHTML = '<div class="loading">No contracts available</div>';
        return;
    }

    container.innerHTML = contracts.map(contract => `
        <div class="contract-card" onclick="showContractDetail('${contract.id}', ${JSON.stringify(contract).replace(/'/g, '&apos;')})">
            <div class="contract-header">
                <div class="contract-title">${contract.title}</div>
                <div class="platform-badge">${contract.platform.toUpperCase()}</div>
            </div>
            <div class="contract-meta">
                <div class="meta-item">💰 $${contract.budget}</div>
                <div class="meta-item">📊 ${contract.scope}</div>
                <div class="meta-item">⭐ Score: ${contract.score}/100</div>
            </div>
            <div class="contract-description">${contract.description.substring(0, 100)}...</div>
            <div class="contract-score">
                <strong>Fit Score:</strong> ${contract.score}% - ${contract.score >= 75 ? 'Excellent' : contract.score >= 50 ? 'Good' : 'Fair'}
            </div>
            <div class="contract-actions">
                <button class="btn btn-primary" onclick="event.stopPropagation(); approveContract('${contract.id}')">Approve</button>
            </div>
        </div>
    `).join('');
}

// Update statistics display
function updateStats(stats) {
    document.getElementById('total-contracts').textContent = stats.total_contracts || 0;
    document.getElementById('pending-contracts').textContent = stats.pending || 0;
    document.getElementById('approved-contracts').textContent = stats.approved || 0;
    document.getElementById('total-earnings').textContent = `$${stats.earnings || 0}`;
}

// Show contract detail modal
function showContractDetail(id, contract) {
    const modal = document.getElementById('contract-modal');
    const modalBody = document.getElementById('modal-body');
    
    modalBody.innerHTML = `
        <p><strong>Platform:</strong> ${contract.platform}</p>
        <p><strong>Budget:</strong> $${contract.budget}</p>
        <p><strong>Scope:</strong> ${contract.scope}</p>
        <p><strong>Description:</strong> ${contract.description}</p>
        <p><strong>Fit Score:</strong> ${contract.score}%</p>
        <p><strong>Status:</strong> ${contract.status}</p>
    `;
    
    document.getElementById('approve-btn').onclick = () => approveContract(id);
    document.getElementById('reject-btn').onclick = () => rejectContract(id);
    
    modal.classList.add('active');
}

// Approve contract
async function approveContract(id) {
    try {
        const response = await fetch(`/api/contracts/${id}/approve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ approved: true, notes: 'Approved from dashboard' })
        });
        
        if (response.ok) {
            showNotification('Contract approved!', 'success');
            closeModal();
            loadContracts();
            loadStats();
        }
    } catch (error) {
        console.error('Error approving contract:', error);
        showNotification('Failed to approve contract', 'error');
    }
}

// Reject contract
async function rejectContract(id) {
    try {
        const response = await fetch(`/api/contracts/${id}/approve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ approved: false, notes: 'Rejected from dashboard' })
        });
        
        if (response.ok) {
            showNotification('Contract rejected', 'success');
            closeModal();
            loadContracts();
            loadStats();
        }
    } catch (error) {
        console.error('Error rejecting contract:', error);
        showNotification('Failed to reject contract', 'error');
    }
}

// Show notification
function showNotification(message, type = 'info') {
    const container = document.getElementById('notification-container');
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    container.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Close modal
function closeModal() {
    document.getElementById('contract-modal').classList.remove('active');
}

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
    initWebSocket();
    
    // Modal close button
    document.querySelector('.close').addEventListener('click', closeModal);
    document.getElementById('close-modal-btn').addEventListener('click', closeModal);
    document.getElementById('contract-modal').addEventListener('click', (e) => {
        if (e.target.id === 'contract-modal') closeModal();
    });
    
    // Filter event listeners
    document.getElementById('search-filter').addEventListener('input', filterContracts);
    document.getElementById('platform-filter').addEventListener('change', filterContracts);
    document.getElementById('status-filter').addEventListener('change', filterContracts);
});

// Filter contracts
function filterContracts() {
    const search = document.getElementById('search-filter').value.toLowerCase();
    const platform = document.getElementById('platform-filter').value;
    const status = document.getElementById('status-filter').value;
    
    document.querySelectorAll('.contract-card').forEach(card => {
        const title = card.querySelector('.contract-title').textContent.toLowerCase();
        const cardPlatform = card.querySelector('.platform-badge').textContent.toLowerCase();
        
        let show = true;
        if (search && !title.includes(search)) show = false;
        if (platform && !cardPlatform.includes(platform)) show = false;
        
        card.style.display = show ? '' : 'none';
    });
}

// Periodic refresh (every 30 seconds)
setInterval(() => {
    if (ws && ws.readyState === WebSocket.OPEN) {
        loadContracts();
        loadStats();
    }
}, 30000);
