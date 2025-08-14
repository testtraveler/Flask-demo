/**
 * 基础AJAX请求封装
 * @param {string} method - HTTP方法(GET/POST/PUT/DELETE)
 * @param {string} url - 请求URL
 * @param {object} data - 请求数据
 * @returns {Promise} 
 */
function apiRequest(method, url, data = null) {
    return new Promise((resolve, reject) => {
        const xhr = new XMLHttpRequest();
        xhr.open(method, url, true);
        xhr.setRequestHeader('Content-Type', 'application/json');
        xhr.setRequestHeader('X-Requested-With', 'XMLHttpRequest');

        xhr.onload = function() {
            if (this.status >= 200 && this.status < 300) {
                try {
                    const response = JSON.parse(this.responseText);
                    resolve(response);
                } catch (e) {
                    reject(new Error('Invalid JSON response'));
                }
            } else {
                reject(new Error(this.statusText));
            }
        };

        xhr.onerror = function() {
            reject(new Error('Network error'));
        };

        xhr.send(data ? JSON.stringify(data) : null);
    });
}

/**
 * 显示错误消息
 * @param {string} message - 错误消息
 */
function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'alert alert-danger';
    errorDiv.textContent = message;
    
    const container = document.querySelector('.flash-messages') || document.querySelector('.container');
    container.prepend(errorDiv);
    
    setTimeout(() => {
        errorDiv.remove();
    }, 5000);
}

// 初始化页面交互
document.addEventListener('DOMContentLoaded', function() {
    // 表单提交处理
    document.querySelectorAll('form[data-ajax]').forEach(form => {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const submitBtn = this.querySelector('[type="submit"]');
            submitBtn.disabled = true;
            
            try {
                const formData = new FormData(this);
                const response = await apiRequest(
                    this.method,
                    this.action,
                    Object.fromEntries(formData)
                );
                
                if (response.redirect) {
                    window.location.href = response.redirect;
                } else if (response.message) {
                    showMessage(response.message, 'success');
                }
            } catch (error) {
                showError(error.message || '操作失败');
            } finally {
                submitBtn.disabled = false;
            }
        });
    });
    
    // 删除按钮确认
    document.querySelectorAll('[data-confirm]').forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm(this.dataset.confirm)) {
                e.preventDefault();
            }
        });
    });
});
