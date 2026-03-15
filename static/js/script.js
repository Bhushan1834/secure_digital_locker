document.addEventListener('DOMContentLoaded', () => {
    // File upload logic
    const fileInput = document.getElementById('document');
    const dropArea = document.getElementById('drop-area');
    const fileNameDisplay = document.getElementById('file-name');
    
    if (fileInput && dropArea) {
        // Handle file selection
        fileInput.addEventListener('change', function(e) {
            handleFiles(this.files);
        });

        // Drag and drop setup
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropArea.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) { e.preventDefault(); e.stopPropagation(); }

        ['dragenter', 'dragover'].forEach(eventName => {
            dropArea.addEventListener(eventName, () => dropArea.classList.add('dragover'), false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropArea.addEventListener(eventName, () => dropArea.classList.remove('dragover'), false);
        });

        dropArea.addEventListener('drop', (e) => {
            let dt = e.dataTransfer;
            let files = dt.files;
            
            fileInput.files = files; // Assign files to input
            handleFiles(files);
        }, false);

        function handleFiles(files) {
            if (files.length > 0) {
                fileNameDisplay.textContent = files[0].name;
                fileNameDisplay.style.display = 'inline-block';
                // Add animated entrance
                fileNameDisplay.classList.add('animate__animated', 'animate__bounceIn');
                
                // Change icon color to indicate success
                document.querySelector('.upload-icon-pulse i').style.color = 'var(--accent)';
            }
        }
    }

    // Password strength meter
    const passwordInput = document.getElementById('password');
    const meter = document.getElementById('pwd-meter');
    if (passwordInput && meter) {
        passwordInput.addEventListener('input', () => {
            const val = passwordInput.value;
            let strength = 0;
            if (val.length >= 4) strength += 25;
            if (val.length >= 8) strength += 25;
            if (/[A-Z]/.test(val)) strength += 25;
            if (/[0-9]/.test(val) || /[^A-Za-z0-9]/.test(val)) strength += 25;

            meter.style.width = strength + '%';
            
            if (strength <= 25) meter.style.background = 'var(--danger)';
            else if (strength <= 50) meter.style.background = '#fbbf24'; // warning
            else if (strength <= 75) meter.style.background = '#34d399'; // info
            else meter.style.background = 'var(--accent)'; // strong
        });
    }

    // Auto dismiss alerts smoothly after 4 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach((alert, index) => {
        setTimeout(() => {
            alert.classList.remove('animate__bounceInRight');
            alert.classList.add('animate__fadeOutRight');
            setTimeout(() => { alert.style.display = 'none'; }, 1000);
        }, 4000 + (index * 500));
    });

    // Form submission animation to prevent double clicks and look professional
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const btn = this.querySelector('button[type="submit"]');
            if(btn && !btn.classList.contains('btn-icon')) { // Do not apply to table icon buttons
                const originalText = btn.innerHTML;
                btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                btn.style.opacity = '0.7';
                
                // Re-enable if the submission didn't navigate away quickly
                setTimeout(() => {
                    btn.innerHTML = originalText;
                    btn.style.opacity = '1';
                }, 4000);
            }
        });
    });
});
