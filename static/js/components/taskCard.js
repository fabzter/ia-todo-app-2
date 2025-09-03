function taskCard(initialTask) {
    return {
        task: initialTask,
        isEditing: false,
        editTitle: '',
        editDescription: '',
        taskToDelete: null,
        isDragging: false,

                init() {
            console.log('taskCard init:', this.task.title);
            this.editTitle = this.task.title;
            this.editDescription = this.task.description;

            window.addEventListener('confirm-delete', () => {
                if (this.taskToDelete === this.task.id) {
                    this.confirmDelete();
                }
            });
        },

                startEdit() {
            console.log('startEdit called for task:', this.task.title);
            this.isEditing = true;
            this.editTitle = this.task.title;
            this.editDescription = this.task.description;
            this.$nextTick(() => this.$refs.titleInput?.focus());
        },

        cancelEdit() {
            this.isEditing = false;
        },

        async saveTask() {
            if (!this.editTitle.trim()) return;
            const updatedTask = await window.apiClient.updateTask(this.task.id, {
                title: this.editTitle,
                description: this.editDescription,
            });
            this.task = updatedTask; // Update local task data
            this.isEditing = false;
        },

        async updateStatus(newStatus) {
            const updatedTask = await window.apiClient.updateTaskStatus(this.task.id, newStatus);
            this.task.status = updatedTask.status; // Update local task status
        },

        requestDelete() {
            this.taskToDelete = this.task.id;
            this.$dispatch('open-delete-modal', {
                title: 'Delete Task',
                body: `Are you sure you want to delete "${this.task.title}"?`,
            });
        },

        async confirmDelete() {
            await window.apiClient.deleteTask(this.task.id);
            this.$dispatch('task-deleted', { taskId: this.task.id });
            this.taskToDelete = null;
        },

        handleDragStart(event) {
            this.isDragging = true;
            event.dataTransfer.setData('text/plain', JSON.stringify({ taskId: this.task.id }));
        },

        handleDragEnd(event) {
            this.isDragging = false;
        },


        formatDate(dateString) {
            return new Date(dateString).toLocaleDateString();
        },

        getPriorityClass() {
            return `priority-${this.task.priority.toLowerCase()}`;
        },

        getStatusClass() {
            return `status-${this.task.status.replace('_', '-')}`;
        },
    };
}