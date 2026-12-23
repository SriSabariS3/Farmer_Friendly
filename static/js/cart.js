// Cart.js - client-side enhancements
document.addEventListener('DOMContentLoaded', function() {
    console.log('Cart.js loaded on:', window.location.pathname);
    // Auto-dismiss alerts after 4 seconds
    document.querySelectorAll('.alert').forEach(alert => {
        setTimeout(() => {
            alert.classList.remove('show');
            setTimeout(() => alert.remove(), 300);
        }, 4000);
    });
});