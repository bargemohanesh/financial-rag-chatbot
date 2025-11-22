/**
 * Financial Document AI Assistant - Frontend JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    const chatWidget = document.getElementById('chat-widget');
    const chatToggle = document.getElementById('chat-toggle');
    const chatContainer = document.getElementById('chat-container');
    const minimizeBtn = document.getElementById('minimize-btn');
    const chatMessages = document.getElementById('chat-messages');
    const chatInput = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');

    const API_URL = window.location.origin;
    let isOpen = false;
    let isProcessing = false;

    function toggleChat() {
        isOpen = !isOpen;
        chatWidget.classList.toggle('open', isOpen);
        if (isOpen) chatInput.focus();
    }

    chatToggle.addEventListener('click', toggleChat);
    minimizeBtn.addEventListener('click', toggleChat);

    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    sendBtn.addEventListener('click', sendMessage);

    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('inline-faq-btn')) {
            const query = e.target.getAttribute('data-query');
            if (query) {
                chatInput.value = query;
                sendMessage();
            }
        }
    });

    async function sendMessage() {
        const message = chatInput.value.trim();
        if (!message || isProcessing) return;

        addMessage(message, 'user');
        chatInput.value = '';
        
        const typingIndicator = addTypingIndicator();
        isProcessing = true;

        try {
            const response = await fetch(`${API_URL}/api/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: message })
            });

            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

            const data = await response.json();
            typingIndicator.remove();
            addMessage(data.response, 'bot', data.sources, data.processing_time);

        } catch (error) {
            console.error('Error:', error);
            typingIndicator.remove();
            addMessage('Sorry, I encountered an error. Please try again.', 'bot');
        } finally {
            isProcessing = false;
        }
    }

    function addMessage(text, sender, sources = [], processingTime = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;

        let content = `<div class="message-content">`;
        content += `<p>${formatMessage(text)}</p>`;

        if (sources && sources.length > 0) {
            content += `<div class="sources"><span class="sources-label">📚 Sources:</span>`;
            sources.forEach(source => {
                const sourceName = source.split('/').pop();
                content += `<span class="source-tag">${sourceName}</span>`;
            });
            content += `</div>`;
        }

        if (processingTime) {
            content += `<div class="processing-time">⏱️ ${processingTime}s</div>`;
        }

        content += `</div>`;
        messageDiv.innerHTML = content;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function formatMessage(text) {
        text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        text = text.replace(/\n/g, '<br>');
        return text;
    }

    function addTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot-message typing-indicator';
        typingDiv.innerHTML = `
            <div class="message-content">
                <div class="typing-dots"><span></span><span></span><span></span></div>
                <span class="typing-text">Analyzing documents...</span>
            </div>
        `;
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return typingDiv;
    }

    async function checkHealth() {
        try {
            const response = await fetch(`${API_URL}/health`);
            const data = await response.json();
            return data.status === 'healthy';
        } catch (error) {
            return false;
        }
    }

    checkHealth().then(isHealthy => {
        if (!isHealthy) {
            addMessage('⚠️ The AI assistant is initializing. Please wait a moment.', 'bot');
        }
    });
});