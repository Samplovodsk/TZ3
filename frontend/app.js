let currentUser = null;
let currentRole = null;

// Login
document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentUser = data.username;
            currentRole = data.role;
            showMainScreen();
        } else {
            alert('Неверный логин или пароль');
        }
    } catch (error) {
        alert('Ошибка подключения к серверу');
    }
});

// Logout
document.getElementById('logout-btn').addEventListener('click', () => {
    currentUser = null;
    currentRole = null;
    document.getElementById('login-screen').classList.add('active');
    document.getElementById('main-screen').classList.remove('active');
});

// Backup
document.getElementById('backup-btn').addEventListener('click', async () => {
    try {
        const response = await fetch('/api/backup');
        const data = await response.json();
        
        if (response.status === 403) {
            alert('Доступ запрещен: только администратор может создавать резервные копии');
            return;
        }
        
        if (data.success) {
            alert(`Резервная копия создана: ${data.filename}`);
        } else {
            alert('Ошибка создания резервной копии');
        }
    } catch (error) {
        alert('Ошибка подключения к серверу');
    }
});

// Show main screen
function showMainScreen() {
    console.log('Switching to main screen...');
    const loginScreen = document.getElementById('login-screen');
    const mainScreen = document.getElementById('main-screen');
    
    if (loginScreen && mainScreen) {
        loginScreen.classList.remove('active');
        mainScreen.classList.add('active');
        document.getElementById('current-user').textContent = `${currentUser} (${currentRole})`;
        
        // Скрыть вкладки в зависимости от роли
        hideTabsByRole();
        
        loadDashboard();
        console.log('Main screen activated');
    } else {
        console.error('Screen elements not found');
    }
}

// Hide tabs based on role
function hideTabsByRole() {
    const tabs = {
        'dashboard': ['admin', 'manager', 'viewer'],
        'cafes': ['admin', 'manager', 'viewer'],
        'products': ['admin', 'manager', 'viewer'],
        'deliveries': ['admin', 'manager'],
        'inventory': ['admin', 'manager'],
        'audit': ['admin']
    };
    
    document.querySelectorAll('.tab').forEach(tab => {
        const tabName = tab.dataset.tab;
        if (tabs[tabName] && !tabs[tabName].includes(currentRole)) {
            tab.style.display = 'none';
        } else {
            tab.style.display = 'block';
        }
    });
    
    // Скрыть кнопку backup для не-админов
    const backupBtn = document.getElementById('backup-btn');
    if (currentRole !== 'admin') {
        backupBtn.style.display = 'none';
    } else {
        backupBtn.style.display = 'block';
    }
}

// Tab switching
document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
        const tabName = tab.dataset.tab;
        
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        
        tab.classList.add('active');
        document.getElementById(tabName).classList.add('active');
        
        loadTabData(tabName);
    });
});

// Load tab data
async function loadTabData(tabName) {
    switch(tabName) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'cafes':
            loadCafes();
            break;
        case 'products':
            loadProducts();
            break;
        case 'deliveries':
            loadDeliveries();
            break;
        case 'inventory':
            loadInventory();
            break;
        case 'audit':
            loadAudit();
            break;
    }
}

// Load dashboard
async function loadDashboard() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        document.getElementById('stat-cafes').textContent = stats.cafes;
        document.getElementById('stat-products').textContent = stats.products;
        document.getElementById('stat-deliveries').textContent = stats.deliveries;
        document.getElementById('stat-revenue').textContent = stats.total_revenue.toFixed(2) + ' ₽';
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Load cafes
async function loadCafes() {
    const response = await fetch('/api/cafes');
    const cafes = await response.json();
    
    const tbody = document.querySelector('#cafes-table tbody');
    tbody.innerHTML = cafes.map(c => `
        <tr>
            <td>${c.id}</td>
            <td>${c.name}</td>
            <td>${c.address}</td>
            <td>${c.capacity}</td>
            <td>${c.manager_name || '-'}</td>
        </tr>
    `).join('');
}

// Load products
async function loadProducts() {
    try {
        const response = await fetch('/api/products');
        const products = await response.json();
        
        const tbody = document.querySelector('#products-table tbody');
        tbody.innerHTML = products.map(p => `
            <tr>
                <td>${p.id}</td>
                <td>${p.name}</td>
                <td><span class="category">${p.category}</span></td>
                <td>${(p.price || 0).toFixed(2)} ₽</td>
                <td>${p.supplier_name || '-'}</td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading products:', error);
    }
}

// Load deliveries
async function loadDeliveries() {
    try {
        const response = await fetch('/api/deliveries');
        const deliveries = await response.json();
        
        const tbody = document.querySelector('#deliveries-table tbody');
        tbody.innerHTML = deliveries.map(d => `
            <tr>
                <td>${d.id}</td>
                <td>${d.cafe_name}</td>
                <td>${d.delivery_date}</td>
                <td><span class="status status-${d.status}">${d.status}</span></td>
                <td>${d.items_count || 0}</td>
                <td>${(d.total_amount || 0).toFixed(2)} ₽</td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading deliveries:', error);
    }
}

// Load inventory
async function loadInventory() {
    const response = await fetch('/api/inventory');
    const inventory = await response.json();
    
    const tbody = document.querySelector('#inventory-table tbody');
    tbody.innerHTML = inventory.map(i => `
        <tr>
            <td>${i.cafe_name}</td>
            <td>${i.product_name}</td>
            <td><span class="category">${i.category}</span></td>
            <td>${i.quantity}</td>
            <td>${new Date(i.last_updated).toLocaleString('ru-RU')}</td>
        </tr>
    `).join('');
}

// Load audit
async function loadAudit() {
    const response = await fetch('/api/audit');
    const audit = await response.json();
    
    const tbody = document.querySelector('#audit-table tbody');
    tbody.innerHTML = audit.map(a => `
        <tr>
            <td>${new Date(a.changed_at).toLocaleString('ru-RU')}</td>
            <td>${a.user_name || '-'}</td>
            <td>${a.operation}</td>
            <td>${a.table_name}</td>
            <td>${a.record_id || '-'}</td>
        </tr>
    `).join('');
}
