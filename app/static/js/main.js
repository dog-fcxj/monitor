// Global JavaScript functions for the Service Monitor application

// Function to show a notification
function showNotification(message, type = 'info') {
    // Create the notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show`;
    notification.role = 'alert';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    // Add to the notifications container or create one if it doesn't exist
    let container = document.getElementById('notifications-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'notifications-container';
        container.style.position = 'fixed';
        container.style.top = '10px';
        container.style.right = '10px';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
    }
    
    container.appendChild(notification);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}

// Function to format dates
function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

// Function to format response time
function formatResponseTime(ms) {
    if (ms === null || ms === undefined) return 'N/A';
    if (ms < 1000) return `${ms} ms`;
    return `${(ms / 1000).toFixed(2)} s`;
}

// Function to get status badge class
function getStatusBadgeClass(status) {
    switch (status) {
        case 'up':
            return 'bg-success';
        case 'down':
            return 'bg-danger';
        case 'warning':
            return 'bg-warning';
        default:
            return 'bg-secondary';
    }
}

// Function to get status badge text
function getStatusBadgeText(status) {
    switch (status) {
        case 'up':
            return 'Up';
        case 'down':
            return 'Down';
        case 'warning':
            return 'Warning';
        default:
            return 'Unknown';
    }
}

// Generic function to make API requests
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API request failed:', error);
        showNotification('An error occurred while communicating with the server.', 'danger');
        throw error;
    }
}

// Document ready function
document.addEventListener('DOMContentLoaded', function() {
    // Add any global initialization code here
    console.log('Service Monitor application initialized');
});