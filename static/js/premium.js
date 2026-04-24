/*
 * SmartLib Library Management System
 * Enhanced interactivity, animations, and UX improvements
 */

document.addEventListener('DOMContentLoaded', function() {
    'use strict';

    // ===== Theme Management =====
    class ThemeManager {
        constructor() {
            this.theme = localStorage.getItem('theme') || 'dark';
            this.init();
        }

        init() {
            this.applyTheme();
            this.bindEvents();
        }

        applyTheme() {
            document.documentElement.setAttribute('data-theme', this.theme);
        }

        toggle() {
            this.theme = this.theme === 'dark' ? 'light' : 'dark';
            localStorage.setItem('theme', this.theme);
            this.applyTheme();
        }

        bindEvents() {
            const themeToggle = document.getElementById('theme-toggle');
            if (themeToggle) {
                themeToggle.addEventListener('click', () => this.toggle());
            }
        }
    }

    // ===== Form Validation =====
    class FormValidator {
        constructor(form) {
            this.form = form;
            this.fields = [];
            this.init();
        }

        init() {
            this.fields = Array.from(this.form.querySelectorAll('input, select, textarea'));
            this.bindEvents();
        }

        validateField(field) {
            const value = field.value.trim();
            let isValid = true;

            // Required field check
            if (field.hasAttribute('required') && !value) {
                isValid = false;
            }

            // Email validation
            if (field.type === 'email' && value) {
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                isValid = emailRegex.test(value);
            }

            // Minimum length check
            if (field.hasAttribute('minlength')) {
                const minLength = parseInt(field.getAttribute('minlength'));
                isValid = value.length >= minLength;
            }

            // Password match validation
            if (field.dataset.match) {
                const matchField = this.form.querySelector(`[name="${field.dataset.match}"]`);
                isValid = value === matchField.value;
            }

            this.updateFieldState(field, isValid);
            return isValid;
        }

        updateFieldState(field, isValid) {
            field.classList.remove('valid', 'invalid', 'input-success', 'input-error');
            
            if (field.value.trim()) {
                if (isValid) {
                    field.classList.add('valid', 'input-success');
                } else {
                    field.classList.add('invalid', 'input-error');
                }
            }
        }

        bindEvents() {
            this.fields.forEach(field => {
                field.addEventListener('blur', () => this.validateField(field));
                field.addEventListener('input', () => {
                    if (field.classList.contains('invalid')) {
                        this.validateField(field);
                    }
                });
            });

            this.form.addEventListener('submit', (e) => {
                const allValid = this.fields.every(field => this.validateField(field));
                if (!allValid) {
                    e.preventDefault();
                    this.showValidationErrors();
                }
            });
        }

        showValidationErrors() {
            const invalidFields = this.fields.filter(f => f.classList.contains('invalid'));
            if (invalidFields.length > 0) {
                this.showToast(`Please fix ${invalidFields.length} error(s) in the form`, 'error');
            }
        }

        showToast(message, type = 'info') {
            const toast = document.createElement('div');
            toast.className = `toast-notification fixed bottom-4 right-4 px-6 py-3 rounded-xl z-50 ${
                type === 'error' ? 'bg-error text-white' : 'bg-secondary text-background'
            }`;
            toast.textContent = message;
            document.body.appendChild(toast);

            setTimeout(() => toast.remove(), 5000);
        }
    }

    // ===== Search Enhancement =====
    class SearchEnhancer {
        constructor() {
            this.searchInput = document.querySelector('input[name="q"]');
            this.searchForm = this.searchInput?.closest('form');
            this.init();
        }

        init() {
            if (!this.searchInput) return;

            this.addClearButton();
            this.addSearchSuggestions();
            this.bindEvents();
        }

        addClearButton() {
            const clearBtn = document.createElement('button');
            clearBtn.type = 'button';
            clearBtn.className = 'absolute right-12 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-primary transition-colors hidden';
            clearBtn.innerHTML = '<span class="material-symbols-outlined text-sm">close</span>';
            
            if (this.searchInput.value) {
                clearBtn.classList.remove('hidden');
            }

            clearBtn.addEventListener('click', () => {
                this.searchInput.value = '';
                clearBtn.classList.add('hidden');
                this.searchInput.focus();
            });

            this.searchInput.addEventListener('input', () => {
                clearBtn.classList.toggle('hidden', !this.searchInput.value);
            });

            if (this.searchInput.parentElement.style.position !== 'relative') {
                this.searchInput.parentElement.style.position = 'relative';
            }
            this.searchInput.parentElement.appendChild(clearBtn);
        }

        addSearchSuggestions() {
            // Add placeholder rotation for search
            const placeholders = [
                'Search by title, author, or ISBN...',
                'Try "Django" or "Python"...',
                'Find your next great read...',
                'Explore the archive...'
            ];
            let currentIndex = 0;

            setInterval(() => {
                if (document.activeElement !== this.searchInput && !this.searchInput.value) {
                    currentIndex = (currentIndex + 1) % placeholders.length;
                    this.searchInput.placeholder = placeholders[currentIndex];
                }
            }, 4000);
        }

        bindEvents() {
            // Auto-focus search on '/' key
            document.addEventListener('keydown', (e) => {
                if (e.key === '/' && document.activeElement.tagName !== 'INPUT') {
                    e.preventDefault();
                    this.searchInput.focus();
                }

                // Escape to blur search
                if (e.key === 'Escape' && document.activeElement === this.searchInput) {
                    this.searchInput.blur();
                }
            });
        }
    }

    // ===== Scroll Effects =====
    class ScrollEffects {
        constructor() {
            this.init();
        }

        init() {
            this.handleNavbarScroll();
            this.initScrollToTop();
            this.initIntersectionObserver();
        }

        handleNavbarScroll() {
            const navbar = document.querySelector('header');
            if (!navbar) return;

            let lastScroll = 0;
            window.addEventListener('scroll', () => {
                const currentScroll = window.pageYOffset;
                
                if (currentScroll > 100) {
                    navbar.style.boxShadow = '0 4px 30px rgba(0, 0, 0, 0.5)';
                    navbar.style.backdropFilter = 'blur(30px)';
                } else {
                    navbar.style.boxShadow = '0 4px 20px rgba(10,10,18,0.45)';
                    navbar.style.backdropFilter = 'blur(20px)';
                }

                lastScroll = currentScroll;
            }, { passive: true });
        }

        initScrollToTop() {
            const scrollBtn = document.createElement('button');
            scrollBtn.id = 'scroll-to-top';
            scrollBtn.className = 'fixed bottom-8 right-8 w-12 h-12 rounded-full bg-primary/20 border border-primary/40 text-primary hover:bg-primary/30 transition-all opacity-0 pointer-events-none z-40 flex items-center justify-center';
            scrollBtn.innerHTML = '<span class="material-symbols-outlined">arrow_upward</span>';
            document.body.appendChild(scrollBtn);

            scrollBtn.addEventListener('click', () => {
                window.scrollTo({ top: 0, behavior: 'smooth' });
            });

            window.addEventListener('scroll', () => {
                if (window.pageYOffset > 300) {
                    scrollBtn.style.opacity = '1';
                    scrollBtn.style.pointerEvents = 'auto';
                } else {
                    scrollBtn.style.opacity = '0';
                    scrollBtn.style.pointerEvents = 'none';
                }
            }, { passive: true });
        }

        initIntersectionObserver() {
            const observerOptions = {
                threshold: 0.1,
                rootMargin: '0px 0px -50px 0px'
            };

            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting && !entry.target.classList.contains('animate-fade-in')) {
                        // Only animate if element was not already visible
                        if (entry.target.getBoundingClientRect().top < window.innerHeight) {
                            entry.target.classList.add('animate-fade-in');
                        }
                        observer.unobserve(entry.target);
                    }
                });
            }, observerOptions);

            // Observe cards only (not sections/articles to avoid large element animations)
            document.querySelectorAll('.premium-card, .book-card-premium').forEach(el => {
                observer.observe(el);
            });
        }
    }

    // ===== Card Interactions =====
    class CardInteractions {
        constructor() {
            this.init();
        }

        init() {
            // Disabled card tilt to prevent rendering issues - content visibility is priority
            // this.initCardTilt();
            this.initRippleEffect();
        }

        initCardTilt() {
            const cards = document.querySelectorAll('.premium-card, .book-card-premium');

            cards.forEach(card => {
                card.addEventListener('mousemove', (e) => {
                    const rect = card.getBoundingClientRect();
                    const x = e.clientX - rect.left;
                    const y = e.clientY - rect.top;

                    const centerX = rect.width / 2;
                    const centerY = rect.height / 2;

                    // Reduced tilt intensity to prevent rendering issues
                    const rotateX = ((y - centerY) / centerY) * -2;
                    const rotateY = ((x - centerX) / centerX) * 2;

                    // Use requestAnimationFrame for smooth rendering
                    requestAnimationFrame(() => {
                        card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(1.01)`;
                    });
                });

                card.addEventListener('mouseleave', () => {
                    // Reset to empty string to let CSS handle the default state
                    requestAnimationFrame(() => {
                        card.style.transform = '';
                    });
                });
            });
        }

        initRippleEffect() {
            const buttons = document.querySelectorAll('.btn-premium, button');
            
            buttons.forEach(button => {
                button.addEventListener('click', (e) => {
                    const rect = button.getBoundingClientRect();
                    const x = e.clientX - rect.left;
                    const y = e.clientY - rect.top;

                    const ripple = document.createElement('span');
                    ripple.className = 'ripple';
                    ripple.style.cssText = `
                        position: absolute;
                        left: ${x}px;
                        top: ${y}px;
                        width: 0;
                        height: 0;
                        border-radius: 50%;
                        background: rgba(255, 255, 255, 0.3);
                        transform: translate(-50%, -50%);
                        pointer-events: none;
                    `;

                    button.style.position = 'relative';
                    button.style.overflow = 'hidden';
                    button.appendChild(ripple);

                    ripple.animate([
                        { width: '0px', height: '0px', opacity: 1 },
                        { width: '300px', height: '300px', opacity: 0 }
                    ], {
                        duration: 600,
                        easing: 'ease-out'
                    }).onfinish = () => ripple.remove();
                });
            });
        }
    }

    // ===== Notification System =====
    class NotificationManager {
        constructor() {
            this.notifications = [];
            this.init();
        }

        init() {
            this.autoDismissMessages();
            this.initNotificationBadge();
        }

        autoDismissMessages() {
            // Only target Django message elements with specific class, not content wrappers
            const messages = document.querySelectorAll('.django-message.animate-fade-in');
            
            if (messages.length > 0) {
                // Only handle if not already processed by base.html
                const alreadyHandled = messages[0].dataset.handled;
                if (!alreadyHandled) {
                    messages.forEach((msg, index) => {
                        msg.dataset.handled = 'true'; // Mark as handled
                        setTimeout(() => {
                            if (msg.parentElement) { // Check if still in DOM
                                msg.style.transition = 'all 0.4s ease';
                                msg.style.opacity = '0';
                                msg.style.transform = 'translateY(-20px)';
                                setTimeout(() => {
                                    if (msg.parentElement) {
                                        msg.remove();
                                    }
                                }, 400);
                            }
                        }, 5000 + (index * 500));
                    });
                }
            }
        }

        initNotificationBadge() {
            const badge = document.querySelector('[class*="absolute"][class*="bg-primary"]');
            if (badge && badge.textContent) {
                const count = parseInt(badge.textContent);
                if (count > 0) {
                    badge.classList.add('animate-pulse');
                }
            }
        }

        show(message, type = 'info', duration = 5000) {
            const notification = document.createElement('div');
            notification.className = `toast-notification fixed top-20 right-4 max-w-sm px-6 py-4 rounded-2xl z-50 ${
                type === 'error' ? 'bg-error/90 text-white' :
                type === 'success' ? 'bg-green-500/90 text-white' :
                'bg-surface-container-high border border-outline-variant text-on-background'
            }`;
            
            const icon = type === 'error' ? 'error' :
                        type === 'success' ? 'check_circle' :
                        'info';

            notification.innerHTML = `
                <div class="flex items-start gap-3">
                    <span class="material-symbols-outlined">${icon}</span>
                    <p class="text-sm flex-1">${message}</p>
                    <button class="text-on-surface-variant hover:text-primary" onclick="this.parentElement.parentElement.remove()">
                        <span class="material-symbols-outlined text-sm">close</span>
                    </button>
                </div>
            `;

            document.body.appendChild(notification);

            if (duration > 0) {
                setTimeout(() => {
                    notification.style.transition = 'all 0.4s ease';
                    notification.style.opacity = '0';
                    notification.style.transform = 'translateX(100%)';
                    setTimeout(() => notification.remove(), 400);
                }, duration);
            }

            this.notifications.push(notification);
        }
    }

    // ===== Keyboard Shortcuts =====
    class KeyboardShortcuts {
        constructor() {
            this.init();
        }

        init() {
            document.addEventListener('keydown', (e) => {
                // Alt + K for keyboard shortcuts help
                if (e.altKey && e.key === 'k') {
                    e.preventDefault();
                    this.showShortcutsHelp();
                }

                // Alt + H for home
                if (e.altKey && e.key === 'h') {
                    e.preventDefault();
                    window.location.href = '/';
                }

                // Alt + D for dashboard
                if (e.altKey && e.key === 'd') {
                    e.preventDefault();
                    const dashboardLink = document.querySelector('a[href*="student/dashboard"]');
                    if (dashboardLink) dashboardLink.click();
                }
            });
        }

        showShortcutsHelp() {
            const help = document.createElement('div');
            help.className = 'fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm';
            help.innerHTML = `
                <div class="bg-surface-container-high border border-outline-variant rounded-3xl p-8 max-w-md mx-4 relative">
                    <button class="absolute top-4 right-4 text-on-surface-variant hover:text-error" onclick="this.closest('.fixed').remove()">
                        <span class="material-symbols-outlined">close</span>
                    </button>
                    <h3 class="text-2xl font-headline font-bold text-on-background mb-6">Keyboard Shortcuts</h3>
                    <div class="space-y-3 text-sm">
                        <div class="flex justify-between items-center">
                            <span class="text-on-surface-variant">Search</span>
                            <kbd class="px-2 py-1 bg-background/50 rounded text-xs font-mono">/</kbd>
                        </div>
                        <div class="flex justify-between items-center">
                            <span class="text-on-surface-variant">Shortcuts Help</span>
                            <kbd class="px-2 py-1 bg-background/50 rounded text-xs font-mono">Alt + K</kbd>
                        </div>
                        <div class="flex justify-between items-center">
                            <span class="text-on-surface-variant">Home</span>
                            <kbd class="px-2 py-1 bg-background/50 rounded text-xs font-mono">Alt + H</kbd>
                        </div>
                        <div class="flex justify-between items-center">
                            <span class="text-on-surface-variant">Dashboard</span>
                            <kbd class="px-2 py-1 bg-background/50 rounded text-xs font-mono">Alt + D</kbd>
                        </div>
                    </div>
                </div>
            `;
            document.body.appendChild(help);

            help.addEventListener('click', (e) => {
                if (e.target === help) help.remove();
            });
        }
    }

    // ===== Mobile Menu Enhancement =====
    class MobileMenu {
        constructor() {
            this.menu = document.getElementById('mobile-menu');
            this.menuBtn = document.getElementById('mobile-menu-btn');
            this.init();
        }

        init() {
            if (!this.menu || !this.menuBtn) return;

            this.bindEvents();
            this.handleSwipeGestures();
        }

        bindEvents() {
            this.menuBtn.addEventListener('click', () => this.toggle());

            // Close menu on link click
            this.menu.querySelectorAll('a').forEach(link => {
                link.addEventListener('click', () => this.close());
            });

            // Close on escape
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Escape' && !this.menu.classList.contains('hidden')) {
                    this.close();
                }
            });
        }

        toggle() {
            this.menu.classList.toggle('hidden');
            const icon = this.menuBtn.querySelector('.material-symbols-outlined');
            if (icon) {
                icon.textContent = this.menu.classList.contains('hidden') ? 'menu' : 'close';
            }
            document.body.style.overflow = this.menu.classList.contains('hidden') ? '' : 'hidden';
        }

        close() {
            this.menu.classList.add('hidden');
            const icon = this.menuBtn.querySelector('.material-symbols-outlined');
            if (icon) icon.textContent = 'menu';
            document.body.style.overflow = '';
        }

        handleSwipeGestures() {
            let touchStartX = 0;
            let touchEndX = 0;

            document.addEventListener('touchstart', (e) => {
                touchStartX = e.touches[0].clientX;
            }, { passive: true });

            document.addEventListener('touchend', (e) => {
                touchEndX = e.changedTouches[0].clientX;
                const diff = touchEndX - touchStartX;

                // Swipe right to open menu
                if (diff > 100 && touchStartX < 50) {
                    this.menu.classList.remove('hidden');
                    document.body.style.overflow = 'hidden';
                }

                // Swipe left to close menu
                if (diff < -100 && !this.menu.classList.contains('hidden')) {
                    this.close();
                }
            }, { passive: true });
        }
    }

    // ===== Image Lazy Loading Enhancement =====
    class ImageEnhancement {
        constructor() {
            this.init();
        }

        init() {
            this.initLazyLoading();
            this.addImageErrorHandling();
        }

        initLazyLoading() {
            const images = document.querySelectorAll('img[loading="lazy"]');
            
            if ('IntersectionObserver' in window) {
                const observer = new IntersectionObserver((entries) => {
                    entries.forEach(entry => {
                        if (entry.isIntersecting) {
                            const img = entry.target;
                            if (img.dataset.src) {
                                img.src = img.dataset.src;
                                img.removeAttribute('data-src');
                            }
                            img.classList.add('loaded');
                            observer.unobserve(img);
                        }
                    });
                });

                images.forEach(img => observer.observe(img));
            }
        }

        addImageErrorHandling() {
            document.querySelectorAll('img').forEach(img => {
                img.addEventListener('error', function() {
                    if (!this.dataset.fallback) {
                        this.dataset.fallback = 'true';
                        this.src = 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><text y=".9em" font-size="90">📚</text></svg>';
                        this.classList.add('fallback');
                    }
                });
            });
        }
    }

    // ===== Performance Monitoring =====
    class PerformanceMonitor {
        constructor() {
            if (window.location.search.includes('debug')) {
                this.init();
            }
        }

        init() {
            window.addEventListener('load', () => {
                const timing = performance.getEntriesByType('navigation')[0];
                console.log('Performance Metrics:', {
                    'Page Load': `${Math.round(timing.loadEventEnd - timing.navigationStart)}ms`,
                    'DOM Ready': `${Math.round(timing.domContentLoadedEventEnd - timing.navigationStart)}ms`,
                    'Network': `${Math.round(timing.responseEnd - timing.requestStart)}ms`
                });
            });
        }
    }

    // ===== Initialize All Modules =====
    const theme = new ThemeManager();
    const search = new SearchEnhancer();
    const scroll = new ScrollEffects();
    const cards = new CardInteractions();
    const notifications = new NotificationManager();
    const shortcuts = new KeyboardShortcuts();
    const mobileMenu = new MobileMenu();
    const images = new ImageEnhancement();
    const perf = new PerformanceMonitor();

    // Initialize form validators for all forms
    document.querySelectorAll('form').forEach(form => {
        if (form.querySelector('input, select, textarea')) {
            new FormValidator(form);
        }
    });

    // Log initialization
    if (window.location.search.includes('debug')) {
        console.log('✅ SmartLib UI Initialized');
    }
});
