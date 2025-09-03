const apiClient = {
    async _fetch(url, options = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers,
        };

        const token = localStorage.getItem('authToken');
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        try {
            const response = await fetch(url, { ...options, headers });

            if (response.status === 401) {
                // Token is invalid or expired, broadcast a logout event
                window.dispatchEvent(new CustomEvent('logout-required'));
                return null; // Stop further processing
            }

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({ detail: 'An unknown error occurred.' }));
                throw new Error(errorData.detail || `HTTP error ${response.status}`);
            }

            // For 204 No Content, return a success indicator
            if (response.status === 204) {
                return { success: true };
            }

            return await response.json();
        } catch (error) {
            console.error('API Client Error:', error);
            throw error; // Re-throw to be caught by the caller
        }
    },

    // --- Auth --- //
    getAuthStatus() {
        return this._fetch('/api/auth/status');
    },
    setup(password) {
        return this._fetch('/api/auth/setup', { method: 'POST', body: JSON.stringify({ password }) });
    },
    login(password) {
        return this._fetch('/api/auth/login', { method: 'POST', body: JSON.stringify({ password }) });
    },

    // --- Tasks --- //
    getTasks() {
        return this._fetch('/api/tasks');
    },
    createTask(taskData) {
        return this._fetch('/api/tasks', { method: 'POST', body: JSON.stringify(taskData) });
    },
    updateTask(taskId, updates) {
        return this._fetch(`/api/tasks/${taskId}`, { method: 'PATCH', body: JSON.stringify(updates) });
    },
    updateTaskStatus(taskId, status) {
        return this._fetch(`/api/tasks/${taskId}`, { method: 'PATCH', body: JSON.stringify({ status }) });
    },
    deleteTask(taskId) {
        return this._fetch(`/api/tasks/${taskId}`, { method: 'DELETE' });
    },
    reorderTasks(orderedIds) {
        return this._fetch('/api/tasks/reorder', { method: 'POST', body: JSON.stringify({ ordered_ids: orderedIds }) });
    }
};

// Expose the client globally
window.apiClient = apiClient;
