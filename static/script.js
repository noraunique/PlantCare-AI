// PlantCare AI - Frontend JavaScript
class PlantCareAI {
    constructor() {
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.suggestionsGrid = document.getElementById('suggestionsGrid');
        this.typingIndicator = document.getElementById('typingIndicator');
        this.voiceIndicator = document.getElementById('voiceIndicator');
        this.emojiPicker = document.getElementById('emojiPicker');
        this.micIcon = document.getElementById('mic-icon');
        
        this.isVoiceEnabled = false;
        this.isListening = false;
        this.recognition = null;
        this.hasPermissionIssue = false;
        
        this.init();
    }
    
    init() {
        // Event listeners
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Load suggestions
        this.loadSuggestions();
        
        // Initialize voice recognition if available
        this.initVoiceRecognition();
        
        // Close emoji picker when clicking outside
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.emoji-picker') && !e.target.closest('.btn-icon')) {
                this.emojiPicker.style.display = 'none';
            }
        });
        
        // Focus input on load
        this.messageInput.focus();
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        
        if (!message) return;
        
        // Add user message to chat
        this.addUserMessage(message);
        
        // Clear input
        this.messageInput.value = '';
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            // Send message to backend
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            const data = await response.json();
            
            // Hide typing indicator
            this.hideTypingIndicator();
            
            // Add bot response
            this.addBotMessage(data.reply, data.emoji, data.intent);
            
            // Update suggestions if provided
            if (data.suggestions && data.suggestions.length > 0) {
                this.updateSuggestions(data.suggestions);
            }
            
        } catch (error) {
            console.error('Error sending message:', error);
            this.hideTypingIndicator();
            this.addBotMessage('Sorry, I had trouble processing your message. Please try again! 🌱', '⚠️', 'error');
        }
    }
    
    addUserMessage(message) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message user';
        
        const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        messageDiv.innerHTML = `
            <div class="message-avatar">
                <i class="fas fa-user"></i>
            </div>
            <div class="message-content">
                <p>${this.escapeHtml(message)}</p>
                <div class="message-time">${time}</div>
            </div>
        `;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    addBotMessage(message, emoji = '🌱', intent = 'general') {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot';
        
        const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        // Convert markdown-like formatting to HTML
        const formattedMessage = this.formatMessage(message);
        
        messageDiv.innerHTML = `
            <div class="message-avatar">
                <i class="fas fa-leaf"></i>
            </div>
            <div class="message-content">
                <div class="message-emoji">${emoji}</div>
                ${formattedMessage}
                <div class="message-time">${time} • Intent: ${intent}</div>
            </div>
        `;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    formatMessage(message) {
        // Convert **bold** to <strong>
        message = message.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Convert newlines to <br>
        message = message.replace(/\n\n/g, '</p><p>');
        message = message.replace(/\n/g, '<br>');
        
        // Wrap in paragraphs if there are multiple paragraphs
        if (message.includes('</p><p>')) {
            message = `<p>${message}</p>`;
        }
        
        return message;
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    showTypingIndicator() {
        this.typingIndicator.style.display = 'flex';
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        this.typingIndicator.style.display = 'none';
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    async loadSuggestions() {
        try {
            const response = await fetch('/suggestions');
            const suggestions = await response.json();
            this.updateSuggestions(suggestions);
        } catch (error) {
            console.error('Error loading suggestions:', error);
        }
    }
    
    updateSuggestions(suggestions) {
        this.suggestionsGrid.innerHTML = '';
        
        suggestions.forEach(suggestion => {
            const button = document.createElement('button');
            button.className = 'suggestion-btn';
            button.textContent = suggestion;
            button.addEventListener('click', () => {
                this.messageInput.value = suggestion;
                this.sendMessage();
            });
            
            this.suggestionsGrid.appendChild(button);
        });
    }
    
    // Voice Recognition
    initVoiceRecognition() {
        try {
            console.log('Initializing voice recognition...');
            console.log('SpeechRecognition available:', 'SpeechRecognition' in window);
            console.log('webkitSpeechRecognition available:', 'webkitSpeechRecognition' in window);
            
            if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
                const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
                this.recognition = new SpeechRecognition();
                
                this.recognition.continuous = false;
                this.recognition.interimResults = true;  // Enable interim results for better detection
                this.recognition.lang = 'en-US';
                this.recognition.maxAlternatives = 3;  // More alternatives for better accuracy
                this.recognition.timeout = 10000;  // Longer timeout for speech detection
                
                this.recognition.onstart = () => {
                    console.log('Voice recognition started');
                    this.isListening = true;
                    this.showVoiceIndicator();
                    this.micIcon.classList.add('listening');
                };
                
                this.recognition.onresult = (event) => {
                    console.log('Voice recognition result:', event);
                    const result = event.results[event.resultIndex];
                    
                    if (result.isFinal) {
                        // Final result - use it
                        const transcript = result[0].transcript;
                        console.log('Final transcript:', transcript);
                        this.messageInput.value = transcript;
                        this.hideVoiceIndicator();
                        this.sendMessage();
                    } else {
                        // Interim result - show it but don't send yet
                        const transcript = result[0].transcript;
                        console.log('Interim transcript:', transcript);
                        this.messageInput.value = transcript;
                    }
                };
                
                this.recognition.onerror = (event) => {
                    console.error('Speech recognition error:', event.error);
                    console.error('Speech recognition error details:', event);
                    console.error('Speech recognition error message:', event.message);
                    this.hideVoiceIndicator();
                    
                    let errorMessage = 'Sorry, I had trouble with voice recognition. Please try again! 🌱';
                    if (event.error === 'not-allowed') {
                        errorMessage = 'Microphone permission denied. Please allow microphone access and try again! 🎤';
                    } else if (event.error === 'no-speech') {
                        errorMessage = '🎤 **No speech detected**\n\n**Tips for better recognition:**\n• Speak clearly and at a normal pace\n• Move closer to your microphone\n• Reduce background noise\n• Try shorter sentences like "water aloe vera"\n• Ensure your microphone is working\n\nTry again! 🎤';
                    } else if (event.error === 'network') {
                        errorMessage = 'Network error. Please check your connection and try again! 🌐';
                    } else if (event.error === 'service-not-allowed') {
                        errorMessage = 'Voice recognition service not allowed. Please check browser settings! 🎤';
                    } else if (event.error === 'service-not-supported') {
                        errorMessage = 'Voice recognition not supported in this browser. Try Chrome or Edge! 🎤';
                    } else if (event.error === 'audio-capture' || event.error === 'not-allowed') {
                        errorMessage = '🎤 Microphone permission denied!\n\nTo fix this:\n1. Click the 🔒 icon in your browser address bar\n2. Allow microphone access\n3. Refresh the page and try again\n\nOr use Chrome/Edge browser for best results! 🎤';
                    } else if (event.error === 'aborted') {
                        errorMessage = 'Voice recognition was aborted. Please try again! 🎤';
                    } else {
                        errorMessage = `Voice recognition error: ${event.error}. Please try again! 🎤`;
                    }
                    
                    this.addBotMessage(errorMessage, '🎤', 'error');
                };
                
                this.recognition.onend = () => {
                    console.log('Voice recognition ended');
                    this.isListening = false;
                    this.hideVoiceIndicator();
                    this.micIcon.classList.remove('listening');
                };
                
                console.log('Voice recognition initialized successfully');
            } else {
                console.log('Speech recognition not supported');
                this.recognition = null;
            }
        } catch (error) {
            console.error('Voice recognition initialization error:', error);
            this.recognition = null;
        }
    }
    
    toggleVoice() {
        if (!this.recognition) {
            this.addBotMessage('Voice recognition is not supported in your browser. Please try Chrome or Edge! 🌱', '🎤', 'error');
            return;
        }
        
        if (this.isListening) {
            this.recognition.stop();
        } else {
            // Check if we've had permission issues before
            if (this.hasPermissionIssue) {
                this.showPermissionHelp();
                return;
            }
            
            try {
                this.recognition.start();
            } catch (error) {
                console.error('Speech recognition start error:', error);
                this.hasPermissionIssue = true;
                this.showPermissionHelp();
            }
        }
    }
    
    showPermissionHelp() {
        const helpMessage = `🎤 **Microphone Permission Required**

**Quick Fix:**
1. Click the 🔒 (lock) icon in your browser address bar
2. Set "Microphone" to "Allow"
3. Refresh this page
4. Try voice recognition again

**Alternative:**
• Use Chrome or Edge browser
• Check system microphone settings
• Ensure no other app is using the microphone

**Why this happens:** Voice recognition needs microphone access to work! 🎤`;

        this.addBotMessage(helpMessage, '🎤', 'error');
    }
    
    startVoiceRecognition() {
        if (!this.recognition) {
            this.addBotMessage('Voice recognition is not supported in your browser. Please try Chrome or Edge! 🌱', '🎤', 'error');
            return;
        }
        
        if (this.isListening) {
            return; // Already listening
        }
        
        try {
            this.recognition.start();
        } catch (error) {
            console.error('Speech recognition start error:', error);
            this.hasPermissionIssue = true;
            this.showPermissionHelp();
        }
    }
    
    stopVoiceRecognition() {
        if (!this.recognition || !this.isListening) {
            return;
        }
        
        try {
            this.recognition.stop();
        } catch (error) {
            console.error('Speech recognition stop error:', error);
        }
    }
    
    showVoiceIndicator() {
        this.voiceIndicator.style.display = 'block';
    }
    
    hideVoiceIndicator() {
        this.voiceIndicator.style.display = 'none';
    }
    
    // Emoji Picker
    toggleEmojis() {
        this.emojiPicker.style.display = 
            this.emojiPicker.style.display === 'none' ? 'block' : 'none';
    }
    
    addEmoji(emoji) {
        this.messageInput.value += emoji;
        this.messageInput.focus();
        this.emojiPicker.style.display = 'none';
    }
    
    // Clear Chat
    clearChat() {
        if (confirm('Are you sure you want to clear the chat history?')) {
            // Keep only the welcome message
            const welcomeMessage = this.chatMessages.querySelector('.welcome-message');
            this.chatMessages.innerHTML = '';
            if (welcomeMessage) {
                this.chatMessages.appendChild(welcomeMessage);
            }
            
            this.addBotMessage('Chat cleared! How can I help you today? 🌱', '🌱', 'greeting');
        }
    }
    
    // Text to Speech (Optional)
    speakText(text) {
        if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 0.9;
            utterance.pitch = 1;
            utterance.volume = 0.8;
            
            // Cancel any ongoing speech
            window.speechSynthesis.cancel();
            
            // Speak the text
            window.speechSynthesis.speak(utterance);
        }
    }
}

// Global functions for HTML event handlers
function startVoice() {
    if (window.plantCareAI) {
        window.plantCareAI.startVoiceRecognition();
    }
}

function stopVoice() {
    if (window.plantCareAI) {
        window.plantCareAI.stopVoiceRecognition();
    }
}

function toggleVoice() {
    if (window.plantCareAI) {
        window.plantCareAI.toggleVoice();
    }
}

function toggleEmojis() {
    if (window.plantCareAI) {
        window.plantCareAI.toggleEmojis();
    }
}

function clearChat() {
    if (window.plantCareAI) {
        window.plantCareAI.clearChat();
    }
}

function sendMessage() {
    if (window.plantCareAI) {
        window.plantCareAI.sendMessage();
    }
}

// Initialize the chatbot when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.plantCareAI = new PlantCareAI();
    
    // Add some keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        // Ctrl/Cmd + K to focus input
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            document.getElementById('messageInput').focus();
        }
        
        // Ctrl/Cmd + / to toggle voice
        if ((e.ctrlKey || e.metaKey) && e.key === '/') {
            e.preventDefault();
            window.plantCareAI.toggleVoice();
        }
        
        // Escape to close emoji picker
        if (e.key === 'Escape') {
            document.getElementById('emojiPicker').style.display = 'none';
        }
    });
    
    // Add loading animation to buttons
    document.querySelectorAll('.btn-icon, .suggestion-btn').forEach(button => {
        button.addEventListener('click', function() {
            this.classList.add('loading');
            setTimeout(() => {
                this.classList.remove('loading');
            }, 300);
        });
    });
    
    // Auto-resize textarea if needed (for future expansion)
    const messageInput = document.getElementById('messageInput');
    messageInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });
    
    // Add smooth scroll behavior
    document.documentElement.style.scrollBehavior = 'smooth';
    
    // Welcome message animation
    setTimeout(() => {
        const welcomeMessage = document.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.style.opacity = '1';
            welcomeMessage.style.transform = 'translateY(0)';
        }
    }, 100);
});

// Utility functions
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `${type}-message`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 3000;
        padding: 15px 20px;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        animation: slideIn 0.3s ease;
    `;
    
    if (type === 'success') {
        notification.style.background = 'linear-gradient(135deg, #10b981, #34d399)';
    } else if (type === 'error') {
        notification.style.background = 'linear-gradient(135deg, #ef4444, #f87171)';
    } else {
        notification.style.background = 'linear-gradient(135deg, #3b82f6, #60a5fa)';
    }
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .listening {
        animation: pulse 1.5s infinite;
        background: rgba(239, 68, 68, 0.2) !important;
    }
`;
document.head.appendChild(style);

// Error handling
window.addEventListener('error', (e) => {
    console.error('JavaScript error:', e.error);
    console.error('Error filename:', e.filename);
    console.error('Error line:', e.lineno);
    console.error('Error column:', e.colno);
    
    let errorMessage = 'Something went wrong. Please refresh the page!';
    if (e.error && e.error.message) {
        if (e.error.message.includes('getUserMedia') || e.error.message.includes('microphone')) {
            errorMessage = 'Microphone access error. Please check browser permissions!';
        } else if (e.error.message.includes('SpeechRecognition')) {
            errorMessage = 'Voice recognition error. Please try a different browser!';
        }
    }
    
    showNotification(errorMessage, 'error');
});

// Service Worker registration for PWA (optional)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then((registration) => {
                console.log('SW registered: ', registration);
            })
            .catch((registrationError) => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}
