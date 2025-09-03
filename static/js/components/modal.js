function modal(options) {
    return {
        isOpen: false,
        title: options.title || 'Confirmation',
        body: options.body || 'Are you sure?',
        confirmText: options.confirmText || 'Confirm',
        cancelText: options.cancelText || 'Cancel',
        onConfirm: options.onConfirm || (() => {}),
        onCancel: options.onCancel || (() => {}),

        open() {
            this.isOpen = true;
        },

        close() {
            this.isOpen = false;
        },

        confirm() {
            this.onConfirm();
            this.close();
        },

        cancel() {
            this.onCancel();
            this.close();
        },
    };
}
