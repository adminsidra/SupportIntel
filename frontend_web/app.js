const API_BASE = "http://127.0.0.1:8000/api";

// Context Extraction Logic
const extractBtn = document.getElementById('extractBtn');
const emailInput = document.getElementById('emailInput');
const summaryResults = document.getElementById('summaryResults');
const resIssue = document.getElementById('resIssue');
const resEmotion = document.getElementById('resEmotion');
const resAction = document.getElementById('resAction');

extractBtn.addEventListener('click', async () => {
    const text = emailInput.value.trim();
    if (!text) return;

    // UI Loading state
    const originalBtnHTML = extractBtn.innerHTML;
    extractBtn.innerHTML = '<div class="loader" style="position:relative; right:0; transform:none; display:inline-block;"></div><span style="margin-left:8px;">Extracting...</span>';
    extractBtn.disabled = true;
    summaryResults.classList.add('hidden');

    try {
        const response = await fetch(`${API_BASE}/summarize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });
        
        const data = await response.json();
        const summary = data.summary;

        // Update UI
        resIssue.textContent = summary.key_issue;
        resAction.textContent = summary.required_action;
        
        const emotion = summary.customer_emotion;
        resEmotion.textContent = emotion;
        
        // Reset and set emotion class
        resEmotion.className = 'emotion-badge';
        if (emotion.includes('Frustrated') || emotion.includes('Angry')) {
            resEmotion.classList.add('emotion-frustrated');
        } else if (emotion.includes('Confused') || emotion.includes('Anxious')) {
            resEmotion.classList.add('emotion-confused');
        } else if (emotion.includes('Urgent')) {
            resEmotion.classList.add('emotion-urgent');
        } else {
            resEmotion.classList.add('emotion-neutral');
        }

        // Show results with animation
        summaryResults.classList.remove('hidden');
        // re-trigger animation
        summaryResults.style.animation = 'none';
        summaryResults.offsetHeight; /* trigger reflow */
        summaryResults.style.animation = null; 

    } catch (err) {
        console.error(err);
        resIssue.textContent = "Error extracting insights.";
        summaryResults.classList.remove('hidden');
    } finally {
        extractBtn.innerHTML = originalBtnHTML;
        extractBtn.disabled = false;
    }
});

// Live Inquiry Logic
const liveQuery = document.getElementById('liveQuery');
const searchLoader = document.getElementById('searchLoader');
const searchResults = document.getElementById('searchResults');
const emptySearchState = document.getElementById('emptySearchState');
const noResultsState = document.getElementById('noResultsState');

const policyTitle = document.getElementById('policyTitle');
const policyCategory = document.getElementById('policyCategory');
const policyContent = document.getElementById('policyContent');
const policyId = document.getElementById('policyId');
const aiResponse = document.getElementById('aiResponse');

let debounceTimer;

liveQuery.addEventListener('input', (e) => {
    const query = e.target.value.trim();
    
    clearTimeout(debounceTimer);
    
    if (!query) {
        searchResults.classList.add('hidden');
        noResultsState.classList.add('hidden');
        emptySearchState.classList.remove('hidden');
        searchLoader.classList.add('hidden');
        return;
    }

    searchLoader.classList.remove('hidden');
    
    debounceTimer = setTimeout(() => {
        performSearch(query);
    }, 400); // 400ms debounce
});

async function performSearch(query) {
    try {
        const response = await fetch(`${API_BASE}/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        
        const data = await response.json();
        
        emptySearchState.classList.add('hidden');
        
        if (!data.policy) {
            searchResults.classList.add('hidden');
            noResultsState.classList.remove('hidden');
        } else {
            noResultsState.classList.add('hidden');
            
            // Populate data
            policyTitle.textContent = data.policy.title;
            policyCategory.textContent = data.policy.category;
            policyContent.textContent = data.policy.content;
            policyId.textContent = `ID: ${data.policy.id}`;
            
            // Typewriter effect for AI response
            typeWriterEffect(aiResponse, `"${data.suggested_response}"`);

            searchResults.classList.remove('hidden');
            // re-trigger animation
            searchResults.style.animation = 'none';
            searchResults.offsetHeight;
            searchResults.style.animation = null;
        }
    } catch (err) {
        console.error(err);
    } finally {
        searchLoader.classList.add('hidden');
    }
}

// Typing animation helper
let typewriterInterval;
function typeWriterEffect(element, text, speed = 15) {
    element.textContent = "";
    clearInterval(typewriterInterval);
    let i = 0;
    typewriterInterval = setInterval(() => {
        if (i < text.length) {
            element.textContent += text.charAt(i);
            i++;
        } else {
            clearInterval(typewriterInterval);
        }
    }, speed);
}

// Copy to Clipboard feature
function copyResponse() {
    const textToCopy = aiResponse.textContent.replace(/^"|"$/g, ''); // remove quotes
    navigator.clipboard.writeText(textToCopy).then(() => {
        const btn = document.querySelector('.copy-btn');
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="ph ph-check"></i> Copied!';
        btn.style.backgroundColor = 'var(--success-bg)';
        btn.style.color = 'var(--success)';
        btn.style.borderColor = 'var(--success)';
        
        setTimeout(() => {
            btn.innerHTML = originalText;
            btn.style = ''; // reset styles
        }, 2000);
    });
}

// ============================================
// UI Interactions & Toast System
// ============================================

function showToast(message, icon = 'ph-info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.innerHTML = `<i class="ph ${icon}"></i> <span>${message}</span>`;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.classList.add('fade-out');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Make Sidebar nav items responsive (Routing)
const navItems = document.querySelectorAll('.nav-item');
const views = document.querySelectorAll('.view-section');

navItems.forEach(item => {
    item.addEventListener('click', (e) => {
        // Skip for settings for now
        if (item.textContent.includes('Settings') || item.textContent.includes('Performance')) {
            e.preventDefault();
            showToast('Feature coming soon...', 'ph-info');
            return;
        }

        e.preventDefault();
        navItems.forEach(nav => nav.classList.remove('active'));
        item.classList.add('active');
        
        const text = item.textContent.trim();
        let viewId = 'view-dashboard';
        
        if (text.includes('Ticket')) {
            viewId = 'view-tickets';
            fetchTickets(true);
        } else if (text.includes('Knowledge')) {
            viewId = 'view-knowledge';
            fetchKnowledge();
        } else if (text.includes('Performance')) {
            viewId = 'view-performance';
            renderChart();
        }
        
        // Hide all views, show targeted
        views.forEach(view => view.classList.add('hidden'));
        const targetView = document.getElementById(viewId);
        if (targetView) {
            targetView.classList.remove('hidden');
            // Animate
            targetView.style.animation = 'none';
            targetView.offsetHeight;
            targetView.style.animation = 'fadeIn 0.4s ease forwards';
        }
    });
});

async function fetchTickets(force = false) {
    const tbody = document.getElementById('ticketsTableBody');
    if (!force && tbody.children.length > 0) return; // already loaded
    
    tbody.innerHTML = '<tr><td colspan="6" style="text-align: center;">Loading tickets...</td></tr>';
    
    try {
        const res = await fetch(`${API_BASE}/tickets`);
        const data = await res.json();
        
        tbody.innerHTML = '';
        data.tickets.forEach(t => {
            let statusBadge = `<span class="badge" style="background-color: var(--success-bg); color: var(--success);">${t.status}</span>`;
            if (t.status === 'Open') statusBadge = `<span class="badge" style="background-color: var(--danger-bg); color: var(--danger);">${t.status}</span>`;
            if (t.status === 'Pending') statusBadge = `<span class="badge" style="background-color: var(--warning-bg); color: var(--warning);">${t.status}</span>`;
            
            tbody.innerHTML += `
                <tr onclick="showToast('Opening ticket ${t.id}', 'ph-ticket')">
                    <td style="font-weight: 500; color: var(--accent);">${t.id}</td>
                    <td>${t.customer}</td>
                    <td>${t.issue}</td>
                    <td>${statusBadge}</td>
                    <td>${t.priority}</td>
                    <td style="color: var(--text-tertiary);">${t.time}</td>
                </tr>
            `;
        });
    } catch (err) {
        tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: var(--danger);">Failed to load tickets.</td></tr>';
    }
}

async function fetchKnowledge() {
    const grid = document.getElementById('kbGrid');
    if (grid.children.length > 0) return; // already loaded
    
    grid.innerHTML = '<p>Loading knowledge base...</p>';
    
    try {
        const res = await fetch(`${API_BASE}/knowledge`);
        const data = await res.json();
        
        grid.innerHTML = '';
        data.policies.forEach(p => {
            grid.innerHTML += `
                <div class="panel policy-card" style="margin-bottom: 0;">
                    <div class="card-top">
                        <h3 style="color: var(--text-primary);">${p.title}</h3>
                        <span class="badge category-badge">${p.category}</span>
                    </div>
                    <p style="color: var(--text-secondary); font-size: 0.9rem; flex: 1;">${p.content.substring(0, 100)}...</p>
                    <div class="card-footer">
                        <span class="text-muted">ID: ${p.id}</span>
                        <button class="secondary-btn" style="padding: 4px 12px; font-size: 0.8rem; margin-top: 12px; width: 100%; justify-content: center;" onclick="showToast('Viewing policy ${p.id}', 'ph-book-open')">Read More</button>
                    </div>
                </div>
            `;
        });
    } catch (err) {
        grid.innerHTML = '<p style="color: var(--danger);">Failed to load knowledge base.</p>';
    }
}

// Chart.js Performance Logic
let chartInstance = null;
function renderChart() {
    const ctx = document.getElementById('performanceChart');
    if (!ctx || chartInstance) return;

    chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Tickets Resolved',
                data: [42, 59, 45, 68, 71, 35, 29],
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { grid: { color: '#334155' }, ticks: { color: '#94a3b8' } },
                x: { grid: { color: '#334155' }, ticks: { color: '#94a3b8' } }
            }
        }
    });
}

// Modal and New Ticket Logic
const ticketModal = document.getElementById('ticketModal');
const closeModalBtn = document.getElementById('closeModalBtn');
const submitTicketBtn = document.getElementById('submitTicketBtn');
const newTicketBtn = document.querySelector('.topbar-actions .primary-btn');

if (newTicketBtn) {
    newTicketBtn.addEventListener('click', () => {
        ticketModal.classList.remove('hidden');
        document.getElementById('tCustomer').focus();
    });
}

function closeModal() {
    ticketModal.classList.add('hidden');
    document.getElementById('tCustomer').value = '';
    document.getElementById('tIssue').value = '';
}

if (closeModalBtn) closeModalBtn.addEventListener('click', closeModal);

// Close modal on click outside
ticketModal.addEventListener('click', (e) => {
    if (e.target === ticketModal) closeModal();
});

if (submitTicketBtn) {
    submitTicketBtn.addEventListener('click', async () => {
        const customer = document.getElementById('tCustomer').value.trim();
        const issue = document.getElementById('tIssue').value.trim();
        const priority = document.getElementById('tPriority').value;
        
        if (!customer || !issue) {
            showToast('Please fill out all fields.', 'ph-warning-circle');
            return;
        }
        
        submitTicketBtn.innerHTML = 'Creating...';
        submitTicketBtn.disabled = true;
        
        try {
            const res = await fetch(`${API_BASE}/tickets`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ customer, issue, priority })
            });
            const data = await res.json();
            
            showToast(`Ticket ${data.ticket.id} created successfully!`, 'ph-check-circle');
            closeModal();
            
            // If we are currently viewing tickets, refresh the list
            if (!document.getElementById('view-tickets').classList.contains('hidden')) {
                fetchTickets(true);
            }
        } catch (err) {
            showToast('Failed to create ticket.', 'ph-warning');
        } finally {
            submitTicketBtn.innerHTML = 'Create Ticket';
            submitTicketBtn.disabled = false;
        }
    });
}

const notifBtn = document.querySelector('.topbar-actions .action-btn');
if (notifBtn) {
    notifBtn.addEventListener('click', () => {
        showToast('You have 3 unread notifications.', 'ph-bell-ringing');
        const dot = notifBtn.querySelector('.notification-dot');
        if (dot) dot.style.display = 'none';
    });
}

// Global search dummy logic
const globalSearch = document.querySelector('.search-bar input');
if (globalSearch) {
    globalSearch.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const val = e.target.value.trim();
            if (val) {
                showToast(`Searching globally for "${val}"...`, 'ph-magnifying-glass');
                e.target.value = '';
            }
        }
    });
}
