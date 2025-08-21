// TaskFlow JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Initialize features
    initializeAnimations();
    initializeModals();
    initializeFormValidation();
    
    console.log('Smart Task Manager initialized successfully');
});

// Enhanced Animation utilities
function initializeAnimations() {
    // Add fade-in animation to existing task cards
    document.querySelectorAll('.task-card').forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(() => {
            card.style.transition = 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100); // Stagger animation
    });
    
    // Add smooth transitions to dynamically created elements
    const observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            mutation.addedNodes.forEach(function(node) {
                if (node.nodeType === 1 && node.classList.contains('task-card')) {
                    node.classList.add('task-add-animation');
                }
            });
        });
    });
    
    observer.observe(document.body, { childList: true, subtree: true });
    
    // Enhanced task completion animation
    document.querySelectorAll('form[action*="toggle_task"]').forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const taskCard = this.closest('.task-card');
            const submitBtn = this.querySelector('button[type="submit"]');
            
            if (taskCard && submitBtn) {
                // Disable button temporarily
                submitBtn.disabled = true;
                
                // Add completion animation
                taskCard.classList.add('task-complete-animation');
                
                // Add success pulse to button
                submitBtn.style.animation = 'successPulse 0.6s ease-out';
                
                // Submit the form after animation
                setTimeout(() => {
                    this.submit();
                }, 400);
            }
        });
    });
    
    // Add hover effects to buttons
    document.querySelectorAll('.btn').forEach(button => {
        button.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-1px) scale(1.02)';
        });
        
        button.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });
}

// Modal management
function initializeModals() {
    // Initialize Bootstrap modals
    window.editTaskModal = new bootstrap.Modal(document.getElementById('editTaskModal'));
    window.deleteTaskModal = new bootstrap.Modal(document.getElementById('deleteTaskModal'));
}

// Edit task functionality
function editTask(taskId) {
    if (!window.taskData || !window.taskData[taskId]) {
        console.error('Task data not found for ID:', taskId);
        return;
    }
    
    const task = window.taskData[taskId];
    const form = document.getElementById('editTaskForm');
    
    // Populate form fields
    document.getElementById('editTitle').value = task.title;
    document.getElementById('editNotes').value = task.notes;
    document.getElementById('editDueDate').value = task.due_date;
    document.getElementById('editPriority').value = task.priority;
    
    // Set form action
    form.action = `/edit_task/${taskId}`;
    
    // Show modal
    window.editTaskModal.show();
}

// Delete task functionality
function deleteTask(taskId) {
    const form = document.getElementById('deleteTaskForm');
    form.action = `/delete_task/${taskId}`;
    window.deleteTaskModal.show();
}

// Form validation
function initializeFormValidation() {
    // Add task form validation
    const addTaskForm = document.querySelector('form[action*="add_task"]');
    if (addTaskForm) {
        addTaskForm.addEventListener('submit', function(e) {
            const titleInput = this.querySelector('input[name="title"]');
            if (titleInput && titleInput.value.trim() === '') {
                e.preventDefault();
                showValidationError(titleInput, 'Task title is required');
                return false;
            }
            
            // Add loading state to submit button
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i data-feather="loader" class="spin"></i> Adding Task...';
                
                // Re-enable after a delay (in case of validation errors)
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = '<i data-feather="plus"></i> Add Task';
                    feather.replace();
                }, 3000);
            }
        });
    }
    
    // Edit task form validation
    const editTaskForm = document.getElementById('editTaskForm');
    if (editTaskForm) {
        editTaskForm.addEventListener('submit', function(e) {
            const titleInput = this.querySelector('input[name="title"]');
            if (titleInput && titleInput.value.trim() === '') {
                e.preventDefault();
                showValidationError(titleInput, 'Task title is required');
                return false;
            }
        });
    }
    
    // Real-time validation for auth forms
    const authForms = document.querySelectorAll('.auth-form');
    authForms.forEach(form => {
        const inputs = form.querySelectorAll('input[required]');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateInput(this);
            });
            
            input.addEventListener('input', function() {
                clearValidationError(this);
            });
        });
    });
}

// Validation utilities
function validateInput(input) {
    const value = input.value.trim();
    let isValid = true;
    let message = '';
    
    if (!value && input.required) {
        isValid = false;
        message = `${getFieldLabel(input)} is required`;
    } else if (input.name === 'username' && value.length < 3) {
        isValid = false;
        message = 'Username must be at least 3 characters long';
    } else if (input.name === 'password' && value.length < 6) {
        isValid = false;
        message = 'Password must be at least 6 characters long';
    }
    
    if (!isValid) {
        showValidationError(input, message);
    } else {
        clearValidationError(input);
    }
    
    return isValid;
}

function showValidationError(input, message) {
    clearValidationError(input);
    
    input.classList.add('is-invalid');
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback d-block';
    errorDiv.textContent = message;
    errorDiv.setAttribute('data-error-for', input.name);
    
    input.parentNode.appendChild(errorDiv);
    
    // Focus the input
    input.focus();
}

function clearValidationError(input) {
    input.classList.remove('is-invalid');
    
    const existingError = input.parentNode.querySelector(`[data-error-for="${input.name}"]`);
    if (existingError) {
        existingError.remove();
    }
}

function getFieldLabel(input) {
    const label = document.querySelector(`label[for="${input.id}"]`);
    return label ? label.textContent.replace('*', '').trim() : input.name;
}

// Utility functions
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type === 'error' ? 'danger' : 'success'} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        <i data-feather="${type === 'error' ? 'alert-circle' : 'check-circle'}"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    document.body.appendChild(notification);
    feather.replace();
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Handle form submission loading states
document.addEventListener('submit', function(e) {
    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    
    if (submitBtn && !submitBtn.disabled) {
        const originalContent = submitBtn.innerHTML;
        submitBtn.disabled = true;
        
        // Add loading spinner
        const loadingIcon = '<i data-feather="loader" class="spin"></i>';
        if (submitBtn.textContent.includes('Sign In')) {
            submitBtn.innerHTML = `${loadingIcon} Signing In...`;
        } else if (submitBtn.textContent.includes('Create Account')) {
            submitBtn.innerHTML = `${loadingIcon} Creating Account...`;
        } else if (submitBtn.textContent.includes('Add Task')) {
            submitBtn.innerHTML = `${loadingIcon} Adding Task...`;
        } else if (submitBtn.textContent.includes('Save Changes')) {
            submitBtn.innerHTML = `${loadingIcon} Saving...`;
        } else if (submitBtn.textContent.includes('Delete Task')) {
            submitBtn.innerHTML = `${loadingIcon} Deleting...`;
        } else {
            submitBtn.innerHTML = `${loadingIcon} Processing...`;
        }
        
        feather.replace();
        
        // Re-enable after 10 seconds as fallback
        setTimeout(() => {
            submitBtn.disabled = false;
            submitBtn.innerHTML = originalContent;
            feather.replace();
        }, 10000);
    }
});

// Add CSS for loading spinner
const style = document.createElement('style');
style.textContent = `
    .spin {
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    .is-invalid {
        border-color: #ef4444 !important;
        box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1) !important;
    }
    
    .invalid-feedback {
        color: #ef4444;
        font-size: 0.875rem;
        margin-top: 0.25rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .invalid-feedback::before {
        content: "⚠";
        font-size: 0.75rem;
    }
`;
document.head.appendChild(style);

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + Enter to submit forms
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        const activeForm = document.activeElement.closest('form');
        if (activeForm) {
            const submitBtn = activeForm.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) {
                submitBtn.click();
            }
        }
    }
    
    // Escape to close modals
    if (e.key === 'Escape') {
        const openModals = document.querySelectorAll('.modal.show');
        openModals.forEach(modal => {
            const bsModal = bootstrap.Modal.getInstance(modal);
            if (bsModal) {
                bsModal.hide();
            }
        });
    }
});

// Auto-hide flash messages after 5 seconds
setTimeout(() => {
    document.querySelectorAll('.alert').forEach(alert => {
        const closeBtn = alert.querySelector('.btn-close');
        if (closeBtn && !alert.classList.contains('position-fixed')) {
            closeBtn.click();
        }
    });
}, 5000);

console.log('Smart Task Manager JavaScript loaded successfully');
