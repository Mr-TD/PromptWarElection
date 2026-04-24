/**
 * Election Assistant — Main JS
 * Mobile menu, accessibility controls (persistent via localStorage),
 * keyboard navigation, and screen reader announcements.
 */

document.addEventListener('DOMContentLoaded', () => {

    // ── Mobile menu toggle ──────────────────────────────
    const toggle = document.querySelector('.menu-toggle');
    const menu = document.getElementById('nav-menu');
    if (toggle && menu) {
        toggle.addEventListener('click', () => {
            const open = menu.classList.toggle('active');
            toggle.setAttribute('aria-expanded', String(open));
        });
        document.addEventListener('click', (e) => {
            if (!toggle.contains(e.target) && !menu.contains(e.target)) {
                menu.classList.remove('active');
                toggle.setAttribute('aria-expanded', 'false');
            }
        });

        // ── AI Chat Logic ──────────────────────────────────────────
        const chatLauncher = document.getElementById('gemini-chat-launcher');
        const chatWindow = document.getElementById('gemini-chat-window');
        const closeChat = document.getElementById('close-chat');
        const sendChat = document.getElementById('send-chat');
        const chatInput = document.getElementById('chat-input');
        const chatMessages = document.getElementById('chat-messages');

        if (chatLauncher && chatWindow) {
            chatLauncher.addEventListener('click', () => {
                chatWindow.classList.toggle('hidden');
                if (!chatWindow.classList.contains('hidden')) {
                    chatInput.focus();
                }
            });

            closeChat.addEventListener('click', () => {
                chatWindow.classList.add('hidden');
            });

            const appendMessage = (text, type) => {
                const div = document.createElement('div');
                div.className = `message ${type}`;
                div.textContent = text;
                chatMessages.appendChild(div);
                chatMessages.scrollTop = chatMessages.scrollHeight;
            };

            const handleSend = async () => {
                const question = chatInput.value.trim();
                if (!question) return;

                appendMessage(question, 'user');
                chatInput.value = '';

                try {
                    const response = await fetch('/api/google/ask', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ question })
                    });
                    const result = await response.json();
                    if (result.status === 'success') {
                        appendMessage(result.data.answer, 'system');
                    } else {
                        appendMessage('Error: ' + result.message, 'system');
                    }
                } catch (err) {
                    appendMessage('Failed to reach the AI assistant. Please try again later.', 'system');
                }
            };

            sendChat.addEventListener('click', handleSend);
            chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') handleSend();
            });
        }
    }

    // ── Active nav link highlight ───────────────────────
    const path = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === path) {
            link.style.color = 'var(--accent-light)';
        }
    });

    // ── Accessibility — High contrast toggle ────────────
    const contrastBtn = document.getElementById('btn-contrast');
    if (contrastBtn) {
        // Restore saved preference
        if (localStorage.getItem('a11y-contrast') === 'true') {
            document.body.classList.add('high-contrast');
            contrastBtn.setAttribute('aria-pressed', 'true');
        }
        contrastBtn.addEventListener('click', () => {
            const on = document.body.classList.toggle('high-contrast');
            contrastBtn.setAttribute('aria-pressed', String(on));
            localStorage.setItem('a11y-contrast', String(on));
            announceToScreenReader(on ? 'High contrast enabled' : 'High contrast disabled');
        });
    }

    // ── Accessibility — Font size controls ──────────────
    const fontUpBtn = document.getElementById('btn-font-up');
    const fontDownBtn = document.getElementById('btn-font-down');
    const fontLevels = ['', 'font-lg', 'font-xl', 'font-xxl'];
    let fontLevel = parseInt(localStorage.getItem('a11y-font') || '0', 10);

    function applyFontLevel() {
        fontLevels.forEach(cls => cls && document.body.classList.remove(cls));
        if (fontLevel > 0 && fontLevel < fontLevels.length) {
            document.body.classList.add(fontLevels[fontLevel]);
        }
        localStorage.setItem('a11y-font', String(fontLevel));
    }

    // Restore saved font level
    applyFontLevel();

    if (fontUpBtn) {
        fontUpBtn.addEventListener('click', () => {
            if (fontLevel < fontLevels.length - 1) {
                fontLevel++;
                applyFontLevel();
                announceToScreenReader('Font size increased');
            }
        });
    }
    if (fontDownBtn) {
        fontDownBtn.addEventListener('click', () => {
            if (fontLevel > 0) {
                fontLevel--;
                applyFontLevel();
                announceToScreenReader('Font size decreased');
            }
        });
    }

    // ── Keyboard shortcuts ──────────────────────────────
    document.addEventListener('keydown', (e) => {
        if (e.altKey) {
            switch (e.key) {
                case 'h': window.location.href = '/'; break;
                case 'p': window.location.href = '/process'; break;
                case 't': window.location.href = '/timeline'; break;
                case 'f': window.location.href = '/faq'; break;
                case 'r': window.location.href = '/resources'; break;
            }
        }
    });
});

/**
 * Screen reader announcement utility
 */
function announceToScreenReader(message) {
    const el = document.createElement('div');
    el.setAttribute('role', 'status');
    el.setAttribute('aria-live', 'polite');
    el.className = 'sr-only';
    el.textContent = message;
    document.body.appendChild(el);
    setTimeout(() => el.remove(), 2000);
}
