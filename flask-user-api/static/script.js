const API_BASE_URL = '/api';
const TOKEN_KEY = 'auth_token';
const USER_KEY = 'current_user';

// DOM Elements
const authModal = document.getElementById('authModal');
const mainContent = document.getElementById('mainContent');
const userInfoHeader = document.getElementById('userInfo');

const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');
const addUserForm = document.getElementById('addUserForm');
const editUserForm = document.getElementById('editUserForm');

const loginMessage = document.getElementById('loginMessage');
const registerMessage = document.getElementById('registerMessage');
const messageDiv = document.getElementById('message');
const editMessageDiv = document.getElementById('editMessage');

const usersContainer = document.getElementById('usersContainer');
const editModal = document.getElementById('editModal');

// Store current editing user ID
let currentEditingUserId = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Ensure elements exist
    if (!authModal || !mainContent || !loginForm) {
        console.error('Critical elements not found. Reloading page...');
        location.reload();
        return;
    }
    
    // Check if user is already logged in
    const token = getStoredToken();
    const user = getStoredUser();
    
    if (token && user) {
        // Verify token is still valid
        verifyTokenValidity(token);
    } else {
        // Show auth modal
        showAuthModal();
    }
    
    // Setup event listeners
    loginForm.addEventListener('submit', handleLogin);
    registerForm.addEventListener('submit', handleRegister);
    addUserForm.addEventListener('submit', handleAddUser);
    editUserForm.addEventListener('submit', handleEditUser);
    
    // Close modal when clicking outside
    window.addEventListener('click', (event) => {
        if (event.target === editModal) {
            closeEditModal();
        }
    });
});

/**
 * Authentication Management
 */

function getStoredToken() {
    return localStorage.getItem(TOKEN_KEY);
}

function getStoredUser() {
    const user = localStorage.getItem(USER_KEY);
    return user ? JSON.parse(user) : null;
}

function saveToken(token) {
    localStorage.setItem(TOKEN_KEY, token);
}

function saveUser(user) {
    localStorage.setItem(USER_KEY, JSON.stringify(user));
}

function clearAuth() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
}

function showAuthModal() {
    authModal.classList.add('show');
    mainContent.style.display = 'none';
    userInfoHeader.style.display = 'none';
}

function hideAuthModal() {
    authModal.classList.remove('show');
    mainContent.style.display = 'block';
    userInfoHeader.style.display = 'flex';
}

function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    const tabElement = document.getElementById(tabName + 'Tab');
    if (tabElement) {
        tabElement.classList.add('active');
    }
    
    // Set active button
    const buttons = document.querySelectorAll('.tab-btn');
    if (tabName === 'login') {
        buttons[0].classList.add('active');
    } else if (tabName === 'register') {
        buttons[1].classList.add('active');
    }
}

/**
 * Authentication Handlers
 */

async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('loginEmail').value.trim();
    const password = document.getElementById('loginPassword').value;
    
    if (!email || !password) {
        showLoginMessage('Email and password are required', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Login failed');
        }
        
        // Save token and user
        saveToken(data.token);
        saveUser(data.user);
        
        // Update UI
        updateUserInfo(data.user);
        showLoginMessage('Login successful!', 'success');
        
        // Reset form and show main content
        setTimeout(() => {
            loginForm.reset();
            hideAuthModal();
            loadUsers();
        }, 1500);
        
    } catch (error) {
        console.error('Login error:', error);
        showLoginMessage(error.message || 'Login failed. Please try again.', 'error');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const name = document.getElementById('registerName').value.trim();
    const email = document.getElementById('registerEmail').value.trim();
    const age = document.getElementById('registerAge').value;
    const password = document.getElementById('registerPassword').value;
    
    if (!name || !email || !age || !password) {
        showRegisterMessage('All fields are required', 'error');
        return;
    }
    
    if (password.length < 6) {
        showRegisterMessage('Password must be at least 6 characters', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name, email, age: parseInt(age), password })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            const errorMsg = data.error || data.errors?.join(', ') || 'Registration failed';
            throw new Error(errorMsg);
        }
        
        // Save token and user
        saveToken(data.token);
        saveUser(data.user);
        
        // Update UI
        updateUserInfo(data.user);
        showRegisterMessage('Registration successful!', 'success');
        
        // Reset form and show main content
        setTimeout(() => {
            registerForm.reset();
            hideAuthModal();
            loadUsers();
        }, 1500);
        
    } catch (error) {
        console.error('Registration error:', error);
        showRegisterMessage(error.message || 'Registration failed. Please try again.', 'error');
    }
}

async function verifyTokenValidity(token) {
    try {
        const response = await fetch(`${API_BASE_URL}/auth/verify`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ token })
        });
        
        if (response.ok) {
            const data = await response.json();
            updateUserInfo(data.user);
            hideAuthModal();
            loadUsers();
        } else {
            // Token is invalid, show auth modal
            clearAuth();
            showAuthModal();
        }
    } catch (error) {
        console.error('Token verification error:', error);
        clearAuth();
        showAuthModal();
    }
}

function updateUserInfo(user) {
    document.getElementById('userEmail').textContent = user.email;
    document.getElementById('userRole').textContent = user.role.toUpperCase();
}

function logout() {
    if (confirm('Are you sure you want to logout?')) {
        clearAuth();
        authModal.classList.remove('show');
        mainContent.style.display = 'none';
        userInfoHeader.style.display = 'none';
        showAuthModal();
        // Reset forms
        loginForm.reset();
        registerForm.reset();
    }
}

/**
 * Load all users from the API
 */
async function loadUsers() {
    try {
        const token = getStoredToken();
        const response = await fetch(`${API_BASE_URL}/users`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (!response.ok) {
            if (response.status === 401) {
                clearAuth();
                showAuthModal();
                return;
            }
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        displayUsers(data.users || []);
    } catch (error) {
        console.error('Error loading users:', error);
        usersContainer.innerHTML = '<div class="empty-state"><p>Error loading users. Please try again later.</p></div>';
    }
}

/**
 * Display users in the container
 */
function displayUsers(users) {
    const currentUser = getStoredUser();
    
    if (users.length === 0) {
        usersContainer.innerHTML = '<div class="empty-state"><p>No users found. Add one to get started!</p></div>';
        return;
    }

    usersContainer.innerHTML = users.map(user => {
        const isOwnProfile = user.id === currentUser.id;
        const isAdmin = currentUser.role === 'admin';
        const canEdit = isOwnProfile || isAdmin;
        const canDelete = isOwnProfile || isAdmin;
        
        let actionsHTML = '';
        if (canEdit) {
            actionsHTML += `<button class="btn btn-edit" onclick="openEditModal('${user.id}', '${escapeHtml(user.name)}', '${escapeHtml(user.email)}', ${user.age})">Edit</button>`;
        }
        if (canDelete) {
            actionsHTML += `<button class="btn btn-danger" onclick="deleteUser('${user.id}')">Delete</button>`;
        }
        if (isAdmin && !isOwnProfile) {
            actionsHTML += `<button class="btn btn-warning" onclick="changeUserRole('${user.id}', '${escapeHtml(user.name)}')">Change Role</button>`;
        }
        
        return `
        <div class="user-card">
            <div class="user-info">
                <div class="info-item">
                    <span class="info-label">Name</span>
                    <span class="info-value">${escapeHtml(user.name)}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Email</span>
                    <span class="info-value">${escapeHtml(user.email)}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Age</span>
                    <span class="info-value">${user.age}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Role</span>
                    <span class="info-value">${user.role}</span>
                </div>
            </div>
            <div class="user-actions">
                ${actionsHTML}
            </div>
        </div>
        `;
    }).join('');
}

/**
 * Handle adding a new user
 */
async function handleAddUser(e) {
    e.preventDefault();

    const userData = {
        name: document.getElementById('name').value.trim(),
        email: document.getElementById('email').value.trim(),
        age: parseInt(document.getElementById('age').value)
    };

    // Validation
    if (!userData.name || !userData.email || !userData.age) {
        showMessage('Please fill in all fields', 'error');
        return;
    }

    if (userData.age < 1 || userData.age > 150) {
        showMessage('Age must be between 1 and 150', 'error');
        return;
    }

    try {
        const token = getStoredToken();
        const response = await fetch(`${API_BASE_URL}/users`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(userData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || data.errors?.join(', ') || `Error: ${response.status}`);
        }

        showMessage('User added successfully!', 'success');
        addUserForm.reset();
        loadUsers();
    } catch (error) {
        console.error('Error adding user:', error);
        showMessage(error.message || 'Error adding user. Please try again.', 'error');
    }
}

/**
 * Delete a user
 */
async function deleteUser(userId) {
    if (!confirm('Are you sure you want to delete this user?')) {
        return;
    }

    try {
        const token = getStoredToken();
        const response = await fetch(`${API_BASE_URL}/users/${userId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.message || `Error: ${response.status}`);
        }

        showMessage('User deleted successfully!', 'success');
        loadUsers();
    } catch (error) {
        console.error('Error deleting user:', error);
        showMessage(error.message || 'Error deleting user. Please try again.', 'error');
    }
}

/**
 * Open edit modal and populate with user data
 */
function openEditModal(userId, name, email, age) {
    currentEditingUserId = userId;
    document.getElementById('editName').value = name;
    document.getElementById('editEmail').value = email;
    document.getElementById('editAge').value = age;
    editMessageDiv.className = 'message';
    editModal.classList.add('show');
}

/**
 * Close edit modal
 */
function closeEditModal() {
    editModal.classList.remove('show');
    currentEditingUserId = null;
    editUserForm.reset();
    editMessageDiv.className = 'message';
}

/**
 * Handle editing a user
 */
async function handleEditUser(e) {
    e.preventDefault();

    if (!currentEditingUserId) {
        showEditMessage('Error: No user selected', 'error');
        return;
    }

    const userData = {
        name: document.getElementById('editName').value.trim(),
        email: document.getElementById('editEmail').value.trim(),
        age: parseInt(document.getElementById('editAge').value)
    };

    // Validation
    if (!userData.name || !userData.email || !userData.age) {
        showEditMessage('Please fill in all fields', 'error');
        return;
    }

    if (userData.age < 1 || userData.age > 150) {
        showEditMessage('Age must be between 1 and 150', 'error');
        return;
    }

    try {
        const token = getStoredToken();
        const response = await fetch(`${API_BASE_URL}/users/${currentEditingUserId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(userData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || data.errors?.join(', ') || `Error: ${response.status}`);
        }

        showEditMessage('User updated successfully!', 'success');
        closeEditModal();
        loadUsers();
    } catch (error) {
        console.error('Error updating user:', error);
        showEditMessage(error.message || 'Error updating user. Please try again.', 'error');
    }
}

/**
 * Change user role (admin only)
 */
async function changeUserRole(userId, userName) {
    const newRole = prompt(`Change ${userName}'s role to (admin/user):`, 'user');
    if (!newRole || (newRole !== 'admin' && newRole !== 'user')) {
        return;
    }

    try {
        const token = getStoredToken();
        const response = await fetch(`${API_BASE_URL}/admin/users/${userId}/role`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ role: newRole })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to change role');
        }

        showMessage(`User role changed to ${newRole}`, 'success');
        loadUsers();
    } catch (error) {
        console.error('Error changing user role:', error);
        showMessage(error.message || 'Failed to change user role', 'error');
    }
}

/**
 * Show a message to the user
 */
function showMessage(text, type) {
    messageDiv.textContent = text;
    messageDiv.className = `message ${type}`;
    
    // Auto-hide success messages after 3 seconds
    if (type === 'success') {
        setTimeout(() => {
            messageDiv.className = 'message';
        }, 3000);
    }
}

/**
 * Show a message in the login form
 */
function showLoginMessage(text, type) {
    loginMessage.textContent = text;
    loginMessage.className = `message ${type}`;
    
    if (type === 'success') {
        setTimeout(() => {
            loginMessage.className = 'message';
        }, 3000);
    }
}

/**
 * Show a message in the register form
 */
function showRegisterMessage(text, type) {
    registerMessage.textContent = text;
    registerMessage.className = `message ${type}`;
    
    if (type === 'success') {
        setTimeout(() => {
            registerMessage.className = 'message';
        }, 3000);
    }
}

/**
 * Show a message in the edit modal
 */
function showEditMessage(text, type) {
    editMessageDiv.textContent = text;
    editMessageDiv.className = `message ${type}`;
    
    // Auto-hide success messages after 3 seconds
    if (type === 'success') {
        setTimeout(() => {
            editMessageDiv.className = 'message';
        }, 3000);
    }
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}
