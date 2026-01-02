// DOM Elements
const $ = id => document.getElementById(id);
const messageInput = $('messageInput');
const sendButton = $('sendButton');
const chatMessages = $('chatMessages');
const typingIndicator = $('typingIndicator');
const faqList = $('faqList');
const confidenceModal = $('confidenceModal');
const closeModal = $('closeModal');

// Init
document.addEventListener('DOMContentLoaded', () => {
    loadFAQs();
    initEvents();
    initializeVoiceRecognition();
});

// Load FAQs
async function loadFAQs() {
    try {
        const res = await fetch('/faqs');
        const { faqs } = await res.json();
        faqList.innerHTML = faqs.map(f => `
            <div class="faq-item" data-question="${f.question}">
                <div class="faq-question">${f.question}</div>
                <span class="faq-category">${f.category}</span>
            </div>
        `).join('');
    } catch (e) {
        console.error('FAQ load error', e);
    }
}

// Events
function initEvents() {
    sendButton.onclick = sendMessage;

    messageInput.onkeypress = e => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    };

    document.body.addEventListener('click', e => {
        if (e.target.closest('.faq-item, .quick-question, .suggestion-btn')) {
            askQuestion(e.target.closest('[data-question]')?.dataset.question || e.target.textContent);
        }

        if (e.target.classList.contains('category-btn'))
            filterByCategory(e.target.dataset.category);

        if (e.target.classList.contains('clear-chat'))
            clearChat();
    });

    messageInput.oninput = autoResize;
    closeModal.onclick = () => confidenceModal.style.display = 'none';
}

// Send Message
async function sendMessage() {
    const msg = messageInput.value.trim();
    if (!msg) return;

    addMessage(msg, 'user');
    messageInput.value = '';
    autoResize();
    showTypingIndicator();

    try {
        const res = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: msg })
        });

        const data = await res.json();
        hideTypingIndicator();
        addMessage(data.bot_response, 'bot', data.confidence, data.matched_question);
    } catch (e) {
        hideTypingIndicator();
        console.error('Chat error', e);
    }
}
