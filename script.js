// Avatar selection functionality
const avatarButtons = document.querySelectorAll('.avatar-btn');
const progressFill = document.getElementById('progress-fill');

avatarButtons.forEach(button => {
    button.addEventListener('click', () => {
        // Remove selected class from all buttons
        avatarButtons.forEach(btn => btn.classList.remove('selected'));
        
        // Add selected class to clicked button
        button.classList.add('selected');
        
        // Update progress bar based on avatar selection
        const avatarType = button.dataset.avatar;
        let progress = 0;
        
        switch(avatarType) {
            case 'earth':
                progress = 20;
                break;
            case 'water':
                progress = 40;
                break;
            case 'fire':
                progress = 60;
                break;
            case 'air':
                progress = 80;
                break;
            case 'ether':
                progress = 100;
                break;
        }
        
        progressFill.style.width = `${progress}%`;
        
        // Show a simple alert (in a real app, this would update user profile)
        alert(`You selected the ${avatarType} avatar! Your progress is now ${progress}%.`);
    });
});

// Smooth scrolling for navigation links
const navLinks = document.querySelectorAll('.nav-links a');

navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        const targetId = link.getAttribute('href');
        const targetSection = document.querySelector(targetId);
        
        if (targetSection) {
            targetSection.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add some interactive effects to cards
const cards = document.querySelectorAll('.card');

cards.forEach(card => {
    card.addEventListener('mouseenter', () => {
        card.style.transform = 'translateY(-10px) scale(1.02)';
    });
    
    card.addEventListener('mouseleave', () => {
        card.style.transform = 'translateY(0) scale(1)';
    });
});

// Simulate progress increase on button click
const startLearningBtn = document.querySelector('.btn-primary');

startLearningBtn.addEventListener('click', () => {
    let currentProgress = parseInt(progressFill.style.width) || 0;
    if (currentProgress < 100) {
        currentProgress += 10;
        progressFill.style.width = `${currentProgress}%`;
        alert(`Great! Your learning progress increased to ${currentProgress}%. Keep going!`);
    } else {
        alert('Congratulations! You\'ve completed all learning modules!');
    }
});

// Add a simple animation to the leaderboard items
const leaderboardItems = document.querySelectorAll('.leader-item');

leaderboardItems.forEach((item, index) => {
    item.style.animationDelay = `${index * 0.2}s`;
    item.style.animation = 'fadeInUp 0.6s ease-out forwards';
});

// CSS animation for leaderboard items (added via JavaScript for dynamic effect)
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;
document.head.appendChild(style);

// Initialize progress bar with a default value
progressFill.style.width = '10%';

// Add a welcome message on page load
window.addEventListener('load', () => {
    setTimeout(() => {
        alert('Welcome to Prakruthi! Start your environmental learning journey today.');
    }, 1000);
});