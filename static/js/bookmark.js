// Bookmark toggle - jQuery .click() with AJAX
$(document).ready(function() {
    $('.bookmark-btn').click(function(e) {
        e.preventDefault();
        
        const button = $(this);
        const eventId = button.data('event-id');
        const csrfToken = $('[name=csrfmiddlewaretoken]').val() || getCookie('csrftoken');
        
        // AJAX POST request
        $.ajax({
            url: `/event/${eventId}/bookmark/`,
            type: 'POST',
            headers: {'X-CSRFToken': csrfToken},
            success: function(response) {
                if (response.success) {
                    // Toggle star icon
                    if (response.is_bookmarked) {
                        button.html('<span class="text-yellow-500">★</span>');
                        button.data('bookmarked', true);
                    } else {
                        button.html('<span class="text-gray-300">☆</span>');
                        button.data('bookmarked', false);
                    }
                    
                    // Update navbar badge
                    updateNavbarBookmarkCount(response.bookmarks_count);
                } else {
                    alert(response.error || 'Failed to toggle bookmark');
                }
            },
            error: function(xhr) {
                alert(xhr.responseJSON?.error || 'Failed to toggle bookmark');
            }
        });
    });
});

// Get CSRF token from cookies
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Update navbar bookmark badge
function updateNavbarBookmarkCount(count) {
    const bookmarkLink = $('a[href*="my-bookmarks"]');
    if (bookmarkLink.length > 0) {
        const badge = bookmarkLink.find('span.absolute');
        if (count > 0) {
            if (badge.length > 0) {
                badge.text(count);
            } else {
                bookmarkLink.append(`
                    <span class="absolute -top-1 -right-1 bg-accent text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                        ${count}
                    </span>
                `);
            }
        } else {
            badge.remove();
        }
    }
}

