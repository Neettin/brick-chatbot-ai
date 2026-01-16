// Configuration
const API_URL = "http://127.0.0.1:8000/chat"; // Change to your actual backend URL
let sessionId = generateSessionId();
let welcomeShown = localStorage.getItem('brickshop_welcome_shown');

// DOM Elements
const chatArea = document.getElementById('chatArea');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const typingIndicator = document.getElementById('typingIndicator');
const chatBotButton = document.getElementById('chatBotButton');
const chatWindow = document.getElementById('chatWindow');
const welcomePopup = document.getElementById('welcomePopup');
const notificationBadge = document.getElementById('notificationBadge');

// Generate unique session ID
function generateSessionId() {
    return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

// Show welcome popup
function showWelcomePopup() {
    if (!welcomeShown) {
        setTimeout(() => {
            welcomePopup.style.display = 'block';
            notificationBadge.style.display = 'flex';
        }, 2000);
    }
}

// Close welcome popup
function closeWelcomePopup() {
    welcomePopup.style.display = 'none';
    localStorage.setItem('brickshop_welcome_shown', 'true');
    welcomeShown = true;
}

// Start chat from welcome popup
function startChat() {
    closeWelcomePopup();
    toggleChatWindow();
    addWelcomeMessage();
}

// Toggle chat window
function toggleChatWindow() {
    if (chatWindow.classList.contains('active')) {
        chatWindow.classList.remove('active');
        chatWindow.style.display = 'none';
    } else {
        chatWindow.classList.add('active');
        chatWindow.style.display = 'flex';
        messageInput.focus();
        
        // Hide notification badge when chat is opened
        notificationBadge.style.display = 'none';
        
        // Add welcome message if chat area is empty
        if (chatArea.children.length === 0) {
            addWelcomeMessage();
        }
    }
}

// Add welcome message
function addWelcomeMessage() {
    // Clear chat area first
    chatArea.innerHTML = '';
    
    // Add the single welcome message in Nepali
    const welcomeMessage = "Namaste! BrickShop Nepal ma swagat cha. Ma tapaiko brick ko barema kasari sahayog garna sakchu?";
    addMessage(formatResponse(welcomeMessage), false);
}

// Add message to chat
function addMessage(text, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
    
    const sender = isUser ? 'You' : '<span class="company-name">BrickShop</span>';
    messageDiv.innerHTML = `<strong>${sender}</strong><div class="message-content">${text}</div>`;
    
    chatArea.appendChild(messageDiv);
    scrollToBottom();
}

// Show typing indicator
function showTyping() {
    typingIndicator.style.display = 'block';
    scrollToBottom();
}

// Hide typing indicator
function hideTyping() {
    typingIndicator.style.display = 'none';
}

// Scroll to bottom of chat
function scrollToBottom() {
    setTimeout(() => {
        chatArea.scrollTop = chatArea.scrollHeight;
    }, 100);
}

// Format response - Specifically handle Nepali text format
function formatResponse(text) {
    let formattedText = text;
    
    // Remove all ** markers from the text completely
    formattedText = formattedText.replace(/\*\*/g, '');
    
    // Process line by line
    const lines = formattedText.split('\n');
    const processedLines = [];
    
    for (let i = 0; i < lines.length; i++) {
        let line = lines[i].trim();
        
        // Skip empty lines at the beginning
        if (i === 0 && line === '') continue;
        
        // Check if this is a SECTION HEADER (ends with colon)
        const isSectionHeader = line.endsWith(':') && 
                               !line.startsWith('-') &&
                               !line.startsWith('•') &&
                               !line.startsWith(' ') &&
                               line.length < 100;
        
        // Handle SECTION HEADERS
        if (isSectionHeader) {
            line = `<div class="main-header">${line}</div>`;
        }
        // Handle bullet points
        else if (line.startsWith('-') || line.startsWith('•')) {
            const content = line.replace(/^[•\-]\s*/, '');
            line = `<div class="list-item">${content}</div>`;
        }
        // Handle indented content (sub-content)
        else if (/^\s{2,}\S/.test(lines[i])) {
            line = `<div class="nested-content">${line}</div>`;
        }
        // Regular text lines
        else if (line !== '') {
            // For regular text that might have been headers but aren't anymore
            line = `<div class="regular-text">${line}</div>`;
        }
        // Empty line
        else {
            line = '<div class="spacer"></div>';
        }
        
        processedLines.push(line);
    }
    
    // Join lines
    formattedText = processedLines.join('');
    
    return formattedText;
}
// Send message to backend
async function sendMessageToBackend(message) {
    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId,
                user_info: {}
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        return data.reply || "I couldn't process your request. Please try again.";
        
    } catch (error) {
        console.error('Error sending message:', error);
        return "Sorry, I'm having trouble connecting to the server. Please try again in a moment.";
    }
}

// Main function to send message
async function sendMessage() {
    const message = messageInput.value.trim();
    
    if (!message) return;
    
    // Add user message
    addMessage(message, true);
    
    // Clear input
    messageInput.value = '';
    messageInput.focus();
    
    // Show typing indicator
    showTyping();
    
    try {
        // Send to backend
        const botReply = await sendMessageToBackend(message);
        
        // Hide typing indicator
        hideTyping();
        
        // Add bot reply (formatted)
        addMessage(formatResponse(botReply), false);
        
    } catch (error) {
        hideTyping();
        addMessage("Sorry, something went wrong. Please try again.", false);
        console.error('Error:', error);
    }
}

// Quick action button handler
function sendQuickMessage(text) {
    // Open chat window if not open
    if (!chatWindow.classList.contains('active')) {
        toggleChatWindow();
    }
    
    messageInput.value = text;
    sendMessage();
}

// Handle Enter key press
function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
        event.preventDefault();
    }
}

// Initialize floating widget
function initFloatingWidget() {
    // Show welcome popup
    showWelcomePopup();
    
    // Chat button click event
    chatBotButton.addEventListener('click', function() {
        if (welcomePopup.style.display === 'block') {
            closeWelcomePopup();
        }
        toggleChatWindow();
    });

    // Add event listeners
    sendButton.addEventListener('click', sendMessage);
    messageInput.addEventListener('keypress', handleKeyPress);
    
    // Quick response buttons for mobile
    document.querySelectorAll('.quick-btn').forEach(button => {
        button.addEventListener('touchstart', function() {
            this.style.transform = 'scale(0.95)';
        });
        
        button.addEventListener('touchend', function() {
            this.style.transform = 'scale(1)';
        });
    });
    
    // Close chat when clicking outside (only on mobile)
    if (window.innerWidth <= 768) {
        document.addEventListener('click', function(event) {
            if (!chatWindow.contains(event.target) && 
                !chatBotButton.contains(event.target) && 
                !welcomePopup.contains(event.target) &&
                chatWindow.classList.contains('active')) {
                chatWindow.classList.remove('active');
                chatWindow.style.display = 'none';
            }
        });
    }
}

// Initialize when page loads
window.addEventListener('DOMContentLoaded', initFloatingWidget);

// Make functions globally available for onclick events
window.sendQuickMessage = sendQuickMessage;
window.sendMessage = sendMessage;
window.handleKeyPress = handleKeyPress;
window.toggleChatWindow = toggleChatWindow;
window.startChat = startChat;
window.closeWelcomePopup = closeWelcomePopup;