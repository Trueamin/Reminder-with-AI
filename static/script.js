document.addEventListener('DOMContentLoaded', function() {
    if ('Notification' in window) {
        if (Notification.permission === 'default') {
            Notification.requestPermission();
        }
    }
    
    checkNotifications();
    setInterval(checkNotifications, 30000);
});

function checkNotifications() {
    fetch('/notifications')
        .then(response => {
            if (!response.ok) {
                return [];
            }
            return response.json();
        })
        .then(notifications => {
            notifications.forEach(notification => {
                showNotification(notification);
            });
        })
        .catch(error => {
            console.log('Notification check skipped:', error);
        });
}

function showNotification(data) {
    showToast(data.title, data.description, data.topic);
    
    if ('Notification' in window && Notification.permission === 'granted') {
        const notification = new Notification('یادآور: ' + data.title, {
            body: data.description || data.topic,
            icon: '/static/icon.png',
            tag: 'reminder-' + data.id,
            dir: 'rtl',
            lang: 'fa'
        });
        
        notification.onclick = function() {
            window.focus();
            notification.close();
        };
        
        setTimeout(() => notification.close(), 10000);
    }
}

function showToast(title, description, topic) {
    const container = document.getElementById('notification-container');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = 'notification-toast';
    toast.innerHTML = `
        <h4>🔔 ${title}</h4>
        <p>${description || ''}</p>
        <small>${topic}</small>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease-out forwards';
        setTimeout(() => toast.remove(), 300);
    }, 8000);
}

document.querySelectorAll('.inline-form').forEach(form => {
    if (form.closest('.reminder-actions') || form.closest('.reminders-table')) {
        form.addEventListener('submit', function(e) {
            const button = this.querySelector('button[type="submit"]');
            if (button && button.classList.contains('btn-icon')) {
                e.preventDefault();
                
                fetch(this.action, {
                    method: 'POST',
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'success') {
                        const row = this.closest('tr') || this.closest('.reminder-item');
                        if (row) {
                            row.classList.toggle('completed');
                        }
                        button.textContent = data.is_completed ? '✅' : '⬜';
                    }
                })
                .catch(() => {
                    this.submit();
                });
            }
        });
    }
});

const flashMessages = document.querySelectorAll('.flash-message');
flashMessages.forEach(msg => {
    setTimeout(() => {
        msg.style.opacity = '0';
        msg.style.transform = 'translateY(-10px)';
        setTimeout(() => msg.remove(), 300);
    }, 5000);
});
