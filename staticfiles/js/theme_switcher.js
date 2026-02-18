// Theme Switcher (Light/Dark Mode)
class ThemeSwitcher {
    constructor() {
        this.html = document.documentElement;
        this.themeKey = 'vrl_theme';
        this.themeToggle = document.getElementById('theme-toggle');
        
        if (this.themeToggle) {
            this.themeToggle.addEventListener('click', () => this.toggle());
        }
        
        this.init();
    }
    
    init() {
        const saved = localStorage.getItem(this.themeKey);
        const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
        
        if (saved) {
            this.setTheme(saved);
        } else if (prefersDark) {
            this.setTheme('dark');
        } else {
            this.setTheme('light');
        }
    }
    
    setTheme(theme) {
        if (theme === 'dark') {
            this.html.classList.add('dark');
        } else {
            this.html.classList.remove('dark');
        }
        
        localStorage.setItem(this.themeKey, theme);
        
        // Update toggle button icon
        if (this.themeToggle) {
            const icon = this.themeToggle.querySelector('i');
            if (icon) {
                icon.className = theme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
            }
        }
    }
    
    toggle() {
        const current = localStorage.getItem(this.themeKey) || 'light';
        const newTheme = current === 'dark' ? 'light' : 'dark';
        this.setTheme(newTheme);
    }
    
    isDark() {
        return this.html.classList.contains('dark');
    }
}

// Initialize theme switcher on page load
document.addEventListener('DOMContentLoaded', () => {
    new ThemeSwitcher();
});
