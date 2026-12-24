// Upload diagnostics include file names. Keep each line as literal text.
window.CytoCVUploadErrors = {
    createMessage(lines, key) {
        const message = document.createElement('div');
        message.className = 'message dv-error';
        message.dataset.key = key;

        function appendLine(className, text = '') {
            const row = document.createElement('div');
            row.className = className;
            row.textContent = text;
            message.appendChild(row);
        }

        if (lines.some(line => !line)) {
            appendLine('dv-error-section-title', 'Input checks to review:');
            appendLine('dv-error-separator');
        }
        for (const line of lines) {
            if (!line) {
                appendLine('dv-error-separator');
            } else if (String(line).startsWith('Could not process')) {
                appendLine('dv-error-line is-header', line);
            } else {
                const detail = String(line)
                    .replace(/\s*\(expected\s*\d+\s*layers?\)/i, '')
                    .replace(/\s*\(expected\s*\d+\s*\)/i, '');
                appendLine('dv-error-line', detail);
            }
        }

        const close = document.createElement('button');
        close.type = 'button';
        close.className = 'message-close';
        close.setAttribute('aria-label', 'Dismiss');
        close.textContent = '×';
        close.addEventListener('click', () => message.remove());
        message.appendChild(close);
        return message;
    },
};
