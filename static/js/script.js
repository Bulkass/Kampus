// Общие функции
function logout() {
    window.location.href = '/login';
}

function showNotification(message, type = 'success') {
    alert(message); // можно заменить на красивый toast позже
}