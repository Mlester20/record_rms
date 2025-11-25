document.addEventListener('DOMContentLoaded', function() {
    const form = document.querySelector('form');
    const userInput = document.querySelector('input[name="email"]');
    const passwordInput = document.querySelector('input[name="password"]');
    const submitButton = document.querySelector('button[type="submit"]');

    // Frontend validation
    function validateForm() {
        let isValid = true;
        const username = userInput ? userInput.value.trim() : '';
        const password = passwordInput ? passwordInput.value.trim() : '';

        // Clear previous errors
        document.querySelectorAll('.error').forEach(el => el.remove());

        if (userInput && !username) {
            showError(userInput, 'Username is required');
            isValid = false;
        }

        if (passwordInput && !password) {
            showError(passwordInput, 'Password is required');
            isValid = false;
        } else if (passwordInput && password.length < 6) {
            showError(passwordInput, 'Password must be at least 6 characters');
            isValid = false;
        }

        return isValid;
    }

    function showError(input, message) {
        const error = document.createElement('div');
        error.className = 'error';
        error.textContent = message;
        input.parentNode.insertBefore(error, input.nextSibling);
    }

    // Submit form with validation
    if (form) {
        form.addEventListener('submit', function(e) {
            if (!validateForm()) {
                e.preventDefault();
            }
        });
    }

    // Optional: Real-time validation
    if (userInput) {
        userInput.addEventListener('blur', validateForm);
    }
    if (passwordInput) {
        passwordInput.addEventListener('blur', validateForm);
    }
});