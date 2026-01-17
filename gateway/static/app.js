const statusDot = document.getElementById('statusDot');
const connectionText = document.getElementById('connectionText');
const logContainer = document.getElementById('eventLog');
const publishForm = document.getElementById('publishForm');
const nameInput = document.getElementById('eventName');
const dataInput = document.getElementById('eventData');

// TEMPLATES
const TEMPLATES = {
    signup: {
        name: "user_signup",
        data: {
            "user_id": 8421,
            "email": "alex@example.com",
            "tier": "free",
            "source": "google_ads"
        }
    },
    payment: {
        name: "payment_processed",
        data: {
            "transaction_id": "tx_9921",
            "amount": 49.99,
            "currency": "USD",
            "success": true
        }
    },
    alert: {
        name: "system_alert",
        data: {
            "severity": "high",
            "component": "database",
            "message": "Connection latency high (500ms)"
        }
    }
};

// TAB SWITCHING
function switchTab(tabName) {
    // Remove active class from menu items
    document.querySelectorAll('.menu li').forEach(li => li.classList.remove('active'));
    // Add active class to clicked item (event delegation or simple match)
    const items = document.querySelectorAll('.menu li');
    if (tabName === 'dashboard') items[0].classList.add('active');
    if (tabName === 'guide') items[1].classList.add('active');

    // Show correct view
    document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
    document.getElementById(`view-${tabName}`).classList.add('active');
}

// APPLY TEMPLATE
function applyTemplate(key) {
    const tmpl = TEMPLATES[key];
    if (tmpl) {
        nameInput.value = tmpl.name;
        dataInput.value = JSON.stringify(tmpl.data, null, 4);

        // Switch to dashboard if not already
        switchTab('dashboard');

        // Highlight effect
        nameInput.style.borderColor = '#3b82f6';
        setTimeout(() => nameInput.style.borderColor = '', 500);
    }
}

// WEBSOCKET
let ws;
function connect() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;

    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
        statusDot.classList.add('connected');
        connectionText.textContent = 'Connected';
    };

    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            addLog(data.name, data.data, data.timestamp);
        } catch (e) { console.error(e); }
    };

    ws.onclose = () => {
        statusDot.classList.remove('connected');
        connectionText.textContent = 'Reconnecting...';
        setTimeout(connect, 3000);
    };
}

function addLog(name, payload, timestamp) {
    const timeStr = timestamp
        ? new Date(timestamp * 1000).toLocaleTimeString()
        : new Date().toLocaleTimeString();

    const payloadStr = typeof payload === 'object'
        ? JSON.stringify(payload)
        : payload;

    const entry = document.createElement('div');
    entry.className = 'log-entry';
    entry.innerHTML = `
        <div class="log-header">
            <span class="log-time">[${timeStr}]</span>
            <span class="log-name">${name}</span>
        </div>
        <div class="log-payload">${payloadStr}</div>
    `;

    logContainer.prepend(entry);
    if (logContainer.children.length > 50) logContainer.lastElementChild.remove();
}

function clearLog() {
    logContainer.innerHTML = '';
}

// EVENT LISTENER
publishForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('publishBtn');

    try {
        const payload = JSON.parse(dataInput.value);
        btn.textContent = 'Sending...';
        btn.disabled = true;

        await fetch('/events/publish', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                event: nameInput.value,
                data: payload
            })
        });

    } catch (err) {
        alert('Invalid JSON');
    } finally {
        btn.textContent = 'Publish Event';
        btn.disabled = false;
    }
});

// INIT
connect();
