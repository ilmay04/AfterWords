/* ============================================
   AfterWords Landing Page - JavaScript
   ============================================ */

document.addEventListener('DOMContentLoaded', function() {
    initializeLandingPage();
});

function initializeLandingPage() {
    // Smooth scroll setup
    setupSmoothScroll();
    
    // Add interactive effects
    addHoverEffects();
    
    // Add scroll animations
    observeElementsForAnimation();
    
    // Add mouse follow effect
    addMouseFollowEffect();
}

/**
 * Setup smooth scrolling for navigation links and buttons
 */
function setupSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if (targetId && targetId !== '#') {
                const target = document.querySelector(targetId);
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });
}

/**
 * Scroll to authentication pages (login/signup)
 */
function scrollToAuth(type) {
    if (type === 'login') {
        window.location.href = '/auth/login';
    } else if (type === 'signup') {
        window.location.href = '/auth/register';
    }
}

/**
 * Add hover effects to interactive elements
 */
function addHoverEffects() {
    const buttons = document.querySelectorAll('.cta-btn, .nav-btn, .nav-link');
    
    buttons.forEach(button => {
        button.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-3px)';
        });
        
        button.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });

    // Feature cards hover effect
    const featureCards = document.querySelectorAll('.feature-card');
    featureCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-10px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
}

/**
 * Observe elements and animate them when they come into view
 */
function observeElementsForAnimation() {
    const options = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
                observer.unobserve(entry.target);
            }
        });
    }, options);

    // Observe all elements that should animate
    document.querySelectorAll(
        '.feature-card, .reason-item, .float-card, .float-1, .float-2, .float-3'
    ).forEach(el => {
        observer.observe(el);
    });
}

/**
 * Add mouse follow effect to floating elements
 */
function addMouseFollowEffect() {
    const floatingElements = document.querySelectorAll('.element');
    
    if (floatingElements.length === 0) return;

    document.addEventListener('mousemove', function(e) {
        const mouseX = e.clientX / window.innerWidth;
        const mouseY = e.clientY / window.innerHeight;

        floatingElements.forEach((element, index) => {
            const moveX = mouseX * 20 - 10;
            const moveY = mouseY * 20 - 10;
            
            // Stagger the effect for each element
            element.style.transform = `
                translateX(calc(${moveX}px + ${index * 5}px)) 
                translateY(calc(${moveY}px + ${index * -5}px))
            `;
        });
    });
}

/**
 * Add class for animation when element is in view
 */
const style = document.createElement('style');
style.textContent = `
    .animate-in {
        animation: slideIn 0.6s ease-out forwards !important;
    }
`;
document.head.appendChild(style);

/**
 * Parallax scrolling effect for background
 */
window.addEventListener('scroll', function() {
    const scrolled = window.pageYOffset;
    const orbs = document.querySelectorAll('.gradient-orb');
    
    orbs.forEach((orb, index) => {
        const speed = 0.5 + (index * 0.1);
        orb.style.transform = `translateY(${scrolled * speed}px)`;
    });

    // Update navbar background opacity based on scroll
    const navbar = document.querySelector('.navbar');
    if (scrolled > 50) {
        navbar.style.background = 'rgba(255, 252, 250, 0.9)';
        navbar.style.boxShadow = '0 2px 15px rgba(0, 0, 0, 0.05)';
    } else {
        navbar.style.background = 'rgba(255, 252, 250, 0.7)';
        navbar.style.boxShadow = 'none';
    }
});

/**
 * Add staggered animation to title words
 */
window.addEventListener('load', function() {
    const titleWords = document.querySelectorAll('.title-word');
    titleWords.forEach((word, index) => {
        word.style.setProperty('--animation-delay', `${index * 0.15}s`);
    });

    // Trigger initial animations
    document.querySelectorAll('.fade-in, .fade-in-up, .fade-in-right').forEach(el => {
        el.style.animation = el.classList[0] + ' 0.8s ease-out forwards';
    });
});

/**
 * Enhanced button ripple effect
 */
function addRippleEffect() {
    const buttons = document.querySelectorAll('.cta-btn, .nav-btn');
    
    buttons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            const rect = this.getBoundingClientRect();
            const size = Math.max(rect.width, rect.height);
            const x = e.clientX - rect.left - size / 2;
            const y = e.clientY - rect.top - size / 2;

            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = x + 'px';
            ripple.style.top = y + 'px';
            ripple.classList.add('ripple');

            // Add ripple styles
            const rippleStyle = document.createElement('style');
            rippleStyle.textContent = `
                .ripple {
                    position: absolute;
                    border-radius: 50%;
                    background: rgba(255, 255, 255, 0.6);
                    transform: scale(0);
                    animation: ripple-animation 0.6s ease-out;
                    pointer-events: none;
                }
                
                @keyframes ripple-animation {
                    to {
                        transform: scale(4);
                        opacity: 0;
                    }
                }
            `;
            
            if (!document.querySelector('style[data-ripple]')) {
                rippleStyle.setAttribute('data-ripple', 'true');
                document.head.appendChild(rippleStyle);
            }

            this.appendChild(ripple);

            setTimeout(() => ripple.remove(), 600);
        });
    });
}

// Initialize ripple effect
addRippleEffect();

/**
 * Function to handle page transitions
 */
function transitionToPage(url) {
    const container = document.querySelector('.landing-container');
    
    // Create fade out effect
    container.style.opacity = '0';
    container.style.transform = 'translateY(-20px)';
    container.style.transition = 'all 0.5s ease-out';
    
    setTimeout(() => {
        window.location.href = url;
    }, 500);
}

/**
 * Add scroll reveal animations to sections
 */
const revealElements = document.querySelectorAll('.fade-in, .slide-in');
const revealOnScroll = () => {
    revealElements.forEach(element => {
        const elementTop = element.getBoundingClientRect().top;
        const elementBottom = element.getBoundingClientRect().bottom;
        
        if (elementTop < window.innerHeight && elementBottom > 0) {
            element.style.visibility = 'visible';
        }
    });
};

window.addEventListener('scroll', revealOnScroll);
revealOnScroll(); // Call once on load

/**
 * Counter animation for reason numbers
 */
function animateCounters() {
    const counters = document.querySelectorAll('.reason-number');
    
    const options = {
        threshold: 0.5
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counter = entry.target;
                counter.style.animation = 'countUp 0.5s ease-out';
                observer.unobserve(counter);
            }
        });
    }, options);
    
    counters.forEach(counter => observer.observe(counter));
}

animateCounters();

/**
 * Keyboard navigation support
 */
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        // Could close any modals if added later
    }
    
    if (e.key === 'Tab') {
        // Enhance tab navigation visibility
        document.body.classList.add('using-keyboard');
    }
});

document.addEventListener('mousedown', function() {
    document.body.classList.remove('using-keyboard');
});

/**
 * Add accessibility improvements
 */
const addAccessibilityImprovements = () => {
    const buttons = document.querySelectorAll('button, a');
    
    buttons.forEach(btn => {
        if (!btn.hasAttribute('aria-label')) {
            const text = btn.textContent.trim();
            if (text) {
                btn.setAttribute('aria-label', text);
            }
        }
    });
};

addAccessibilityImprovements();

/**
 * Performance optimization - Debounce scroll events
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

const debouncedParallax = debounce(() => {
    // Parallax effect already implemented above
}, 10);

window.addEventListener('scroll', debouncedParallax);

console.log('AfterWords Landing Page - Loaded Successfully ✨');
