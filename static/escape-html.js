function escapeHTML(value) {
    const text = document.createElement('span');
    text.textContent = value;
    return text.innerHTML;
}
