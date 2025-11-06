// Comment submission - jQuery .submit() with AJAX
$(document).ready(function() {
    $('#comment-form').submit(function(e) {
        e.preventDefault();
        
        const form = $(this);
        const commentBody = $('#comment-body').val().trim();
        const eventId = window.location.pathname.split('/')[2];
        const csrfToken = form.find('[name=csrfmiddlewaretoken]').val() || getCookie('csrftoken');
        
        if (!commentBody) {
            alert('Comment cannot be empty');
            return;
        }
        
        // Disable button to prevent double-submit
        const submitBtn = form.find('button[type="submit"]');
        const originalText = submitBtn.text();
        submitBtn.prop('disabled', true).text('Posting...');
        
        // AJAX POST request
        $.ajax({
            url: `/event/${eventId}/comment/`,
            type: 'POST',
            headers: {'X-CSRFToken': csrfToken},
            data: {body: commentBody},
            success: function(response) {
                if (response.success) {
                    $('#comment-body').val('');  // Clear textarea
                    
                    // Remove empty state if exists
                    $('#comments-container p.text-center').remove();
                    
                    // Add new comment with fade-in
                    const newComment = createCommentHTML(response.comment);
                    $('#comments-container').prepend(newComment);
                    $('#comments-container > div:first-child').hide().fadeIn(500);
                } else {
                    alert(response.error || 'Failed to post comment');
                }
            },
            error: function(xhr) {
                alert(xhr.responseJSON?.error || 'Failed to post comment');
            },
            complete: function() {
                submitBtn.prop('disabled', false).text(originalText);
            }
        });
    });
});

// Build comment HTML
function createCommentHTML(comment) {
    const firstLetter = comment.author.charAt(0).toUpperCase();
    return `
        <div class="border border-gray-200 rounded-lg p-4">
            <div class="flex items-start space-x-3">
                <div class="flex-shrink-0">
                    <div class="w-10 h-10 bg-primary text-white rounded-full flex items-center justify-center font-bold">
                        ${firstLetter}
                    </div>
                </div>
                <div class="flex-1">
                    <div class="flex items-center space-x-2 mb-1">
                        <span class="font-semibold text-gray-900">${escapeHtml(comment.author)}</span>
                        <span class="text-gray-400 text-sm">•</span>
                        <span class="text-gray-500 text-sm">${comment.created_at}</span>
                    </div>
                    <p class="text-gray-700">${escapeHtml(comment.body)}</p>
                </div>
            </div>
        </div>
    `;
}

// Prevent XSS attacks
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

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

