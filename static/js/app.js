function app() {
    return {
        // App state
        authState: 'loading', // 'loading', 'setup', 'login', 'authenticated'
        password: '',
        
        // Task management state
        tasks: [],
        newTaskTitle: '',
        newTaskDescription: '',
        newTaskPriority: 'medium',
        loading: false,
        error: '',
        currentView: 'pending', // pending, in_progress, completed, archived
        
        // Computed properties
        get filteredTasks() {
            return this.tasks.filter(task => task.status === this.currentView);
        },

        // Methods
        init() {
            this.checkAuthStatus();
            window.addEventListener('logout-required', () => this.logout());
        },

        async checkAuthStatus() {
            const token = localStorage.getItem('authToken');
            if (token) {
                this.authState = 'authenticated';
                await this.loadTasks();
                return;
            }

            try {
                const status = await window.apiClient.getAuthStatus();
                this.authState = status.user_exists ? 'login' : 'setup';
            } catch (e) {
                this.error = 'Server connection failed. Please refresh and try again.';
                this.authState = 'setup'; // Default to setup
            }
        },

        async setup() {
            this.error = '';
            try {
                await window.apiClient.setup(this.password);
                await this.login(); // Automatically log in after setup
            } catch (e) {
                this.error = e.message || 'An unexpected error occurred.';
            }
        },

        async login() {
            this.error = '';
            try {
                const data = await window.apiClient.login(this.password);
                localStorage.setItem('authToken', data.access_token);
                this.authState = 'authenticated';
                this.password = '';
                await this.loadTasks();
            } catch (e) {
                this.error = 'Incorrect password or setup required.';
                this.authState = 'login';
            }
        },

        logout() {
            localStorage.removeItem('authToken');
            this.tasks = [];
            this.authState = 'login';
        },

        async loadTasks() {
            this.loading = true;
            try {
                const tasks = await window.apiClient.getTasks();
                if (tasks) {
                    this.tasks = tasks;
                }
            } catch (error) {
                this.error = 'Failed to load tasks.';
            } finally {
                this.loading = false;
            }
        },

        async addTask() {
            if (!this.newTaskTitle.trim()) {
                this.error = 'Task title is required';
                return;
            }
            
            try {
                const newTask = {
                    title: this.newTaskTitle.trim(),
                    description: this.newTaskDescription.trim(),
                    priority: this.newTaskPriority,
                };
                const createdTask = await window.apiClient.createTask(newTask);
                if (createdTask) {
                    this.newTaskTitle = '';
                    this.newTaskDescription = '';
                    this.newTaskPriority = 'medium';
                    this.error = '';
                    await this.loadTasks(); // Reload all tasks
                }
            } catch (error) {
                this.error = 'Failed to create task.';
            }
        },

        setView(view) {
            this.currentView = view;
        },

        handleTaskUpdate(event) {
            const updatedTask = event.detail.task;
            const index = this.tasks.findIndex(t => t.id === updatedTask.id);
            if (index !== -1) {
                this.tasks.splice(index, 1, updatedTask);
            }
        },

        async handleTaskStatusChange(event) {
            const { taskId, newStatus } = event.detail;
            const task = this.tasks.find(t => t.id === taskId);

            if (task && task.status !== newStatus) {
                const oldStatus = task.status;
                task.status = newStatus; // Optimistic update for instant UI feedback

                try {
                    await window.apiClient.updateTaskStatus(taskId, newStatus);
                    // The view will update automatically due to Alpine's reactivity.
                } catch (error) {
                    console.error('Failed to update task status:', error);
                    task.status = oldStatus; // Revert on failure
                    this.error = 'Failed to update task status. Please try again.';
                }
            }
        },

        handleTaskDeleted(event) {
            this.tasks = this.tasks.filter(t => t.id !== event.detail.taskId);
        },

        handleDropOnStatus(event, newStatus) {
            const data = JSON.parse(event.dataTransfer.getData('text/plain'));
            const taskId = data.taskId;
            this.handleTaskStatusChange({ detail: { taskId, newStatus } });
        },

        handleTaskReorder(event) {
            const { taskId, newStatus, targetTaskId } = event.detail;

            const taskToMove = this.tasks.find(t => t.id === taskId);
            if (!taskToMove) return;

            // Immediately update status
            taskToMove.status = newStatus;

            // Optimistically update UI
            const otherTasks = this.tasks.filter(t => t.id !== taskId);
            const targetIndex = otherTasks.findIndex(t => t.id === targetTaskId);

            if (targetIndex !== -1) {
                otherTasks.splice(targetIndex, 0, taskToMove);
                this.tasks = otherTasks;
            } else {
                // If no target, just append to the list of the new status
                this.tasks = otherTasks.concat(taskToMove);
            }

            // Call API to persist the change
            window.apiClient.updateTaskStatus(taskId, newStatus).catch(err => {
                console.error('Failed to reorder task:', err);
                // Revert on failure
                this.loadTasks();
            });
        }
    };
}
document.addEventListener('alpine:init', () => {
    Alpine.data('app', app);
});
