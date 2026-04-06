// Dismiss flash messages
document.addEventListener('click', function(e) {
    if (e.target.closest('[data-dismiss]')) {
        e.target.closest('[data-dismiss]').parentElement.remove();
    }
});

// HTMX loading indicator
document.addEventListener('htmx:beforeRequest', function() {
    document.querySelectorAll('.htmx-indicator').forEach(function(el) {
        el.classList.remove('hidden');
    });
});

document.addEventListener('htmx:afterRequest', function() {
    document.querySelectorAll('.htmx-indicator').forEach(function(el) {
        el.classList.add('hidden');
    });
});
