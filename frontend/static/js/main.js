// AfterWords - Main JavaScript

// Real-time emotion analysis for textarea
document.addEventListener('DOMContentLoaded', function() {
    const contentTextarea = document.querySelector('textarea[name="content"]');
    
    if (contentTextarea) {
        contentTextarea.addEventListener('input', debounce(function() {
            analyzeTextRealtime(this.value);
        }, 500));
    }
});

/**
 * Analyze text in real-time
 */
function analyzeTextRealtime(text) {
    if (text.length < 10) return;
    
    const formData = new FormData();
    formData.append('text', text);
    
    // Add CSRF token if available
    const csrfTokenInput = document.querySelector('[name=csrf_token]');
    if (csrfTokenInput) {
        formData.append('csrf_token', csrfTokenInput.value);
    }
    
    fetch('/api/analyze', {
        method: 'POST',
        body: formData
    })
    .then(r => r.json())
    .then(data => {
        console.log('Analysis:', data);
        // Could update UI with real-time feedback
    })
    .catch(e => console.error('Analysis error:', e));
}

/**
 * Debounce function
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func.apply(this, args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Format date
 */
function formatDate(date) {
    return new Intl.DateTimeFormat('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(new Date(date));
}

/**
 * Show notification
 */
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 p-4 rounded-lg text-white ${
        type === 'success' ? 'bg-green-500' : 'bg-red-500'
    }`;
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

/**
 * Chart color helper
 */
function getRiskColor(riskLevel) {
    const colors = {
        'Critical Risk': '#DC2626',
        'High Risk': '#F97316',
        'Medium Risk': '#FBBF24',
        'Low Risk': '#10B981'
    };
    return colors[riskLevel] || '#6B7280';
}

/**
 * Format sentiment score to percentage
 */
function sentimentToPercentage(score) {
    return Math.round(((score + 1) / 2) * 100);
}

/**
 * Typing animation for AI responses
 */
function typeResponse(text, element, speed = 30) {
    element.innerHTML = '';
    let index = 0;
    
    function type() {
        if (index < text.length) {
            element.innerHTML += text.charAt(index);
            index++;
            setTimeout(type, speed);
        }
    }
    
    type();
}

/**
 * Get mood emoji based on emotion
 */
function getMoodEmoji(emotion) {
    const emojis = {
        'happy': '😊',
        'sad': '💙',
        'angry': '🔥',
        'anxious': '🌊',
        'neutral': '✨'
    };
    return emojis[emotion] || '💭';
}

/**
 * Get mood background class
 */
function getMoodBackgroundClass(emotion) {
    return `mood-${emotion}`;
}

console.log('AfterWords loaded');
