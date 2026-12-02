document.addEventListener('DOMContentLoaded', function () {
    if (window.AOS) {
        AOS.init({
            duration: 700,
            once: true,
            easing: 'ease-out-cubic',
            disable: window.matchMedia('(prefers-reduced-motion: reduce)').matches
        });
    }

    const counters = document.querySelectorAll('.av-counter, .av-currency');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reducedMotion && 'IntersectionObserver' in window) {
        const counterObserver = new IntersectionObserver(function (entries, observer) {
            entries.forEach(function (entry) {
                if (!entry.isIntersecting) return;
                const element = entry.target;
                const target = Number(element.dataset.count || 0);
                const isCurrency = element.classList.contains('av-currency');
                const start = performance.now();

                function update(now) {
                    const progress = Math.min((now - start) / 1100, 1);
                    const eased = 1 - Math.pow(1 - progress, 3);
                    const value = Math.round(target * eased);
                    element.textContent = isCurrency
                        ? '₹' + value.toLocaleString('en-IN')
                        : value.toLocaleString('en-IN');
                    if (progress < 1) requestAnimationFrame(update);
                }
                requestAnimationFrame(update);
                observer.unobserve(element);
            });
        }, { threshold: 0.45 });
        counters.forEach(function (counter) { counterObserver.observe(counter); });
    }

    const body = document.body;
    const themeToggle = document.getElementById('themeToggle');
    const savedTheme = localStorage.getItem('autovalue-theme');
    if (savedTheme === 'light') {
        body.classList.add('theme-light');
    }

    function updateThemeToggle() {
        if (!themeToggle) return;
        const isLight = body.classList.contains('theme-light');
        const nextTheme = isLight ? 'dark' : 'light';
        const icon = isLight ? 'moon' : 'sun';
        const label = 'Switch to ' + nextTheme + ' theme';
        themeToggle.innerHTML = '<i class="fa-regular fa-' + icon + '" aria-hidden="true"></i>';
        themeToggle.setAttribute('aria-label', label);
        themeToggle.setAttribute('title', label);
    }

    updateThemeToggle();
    themeToggle?.addEventListener('click', function () {
        body.classList.toggle('theme-light');
        const isLight = body.classList.contains('theme-light');
        localStorage.setItem('autovalue-theme', isLight ? 'light' : 'dark');
        updateThemeToggle();
        showToast(isLight ? 'Light mode enabled' : 'Dark mode enabled', 'success');
    });

    const navbar = document.querySelector('.navbar');
    function updateNavbarElevation() {
        if (navbar) navbar.classList.toggle('is-scrolled', window.scrollY > 8);
    }
    updateNavbarElevation();
    window.addEventListener('scroll', updateNavbarElevation, { passive: true });

    const form = document.getElementById('predictionForm');
    const buttonLoader = document.getElementById('buttonLoader');
    const buttonText = document.getElementById('buttonText');
    const nextBtn = document.getElementById('nextBtn');
    const prevBtn = document.getElementById('prevBtn');
    const submitBtn = document.getElementById('submitBtn');
    const progressFill = document.getElementById('progressFill');
    const steps = Array.from(document.querySelectorAll('.wizard-step'));
    let currentStep = 0;

    const updateWizard = function () {
        steps.forEach(function (step, index) {
            step.classList.toggle('active', index === currentStep);
        });
        if (prevBtn) prevBtn.classList.toggle('d-none', currentStep === 0);
        if (nextBtn) nextBtn.classList.toggle('d-none', currentStep === steps.length - 1);
        if (submitBtn) submitBtn.classList.toggle('d-none', currentStep !== steps.length - 1);
        if (progressFill) {
            const progress = ((currentStep + 1) / steps.length) * 100;
            progressFill.style.width = progress + '%';
        }
    };

    nextBtn?.addEventListener('click', function () {
        if (currentStep < steps.length - 1) {
            currentStep += 1;
            updateWizard();
        }
    });

    prevBtn?.addEventListener('click', function () {
        if (currentStep > 0) {
            currentStep -= 1;
            updateWizard();
        }
    });

    form?.addEventListener('submit', function () {
        if (buttonLoader) buttonLoader.classList.remove('d-none');
        if (buttonText) buttonText.textContent = 'Predicting...';
        showToast('Generating your valuation report...', 'info');
    });

    const brandButtons = document.querySelectorAll('.brand-card');
    const brandInput = document.getElementById('brandInput');
    const modelSelect = document.getElementById('modelSelect');
    const variantSelect = document.getElementById('variantSelect');
    const models = {
        Hyundai: ['Creta', 'i20', 'Venue'],
        Honda: ['City', 'Amaze', 'WR-V'],
        Maruti: ['Swift', 'Baleno', 'Dzire'],
        Toyota: ['Innova', 'Fortuner', 'Glanza'],
        BMW: ['320d', 'X1', '5 Series'],
        Audi: ['A4', 'Q3', 'Q5'],
        Mahindra: ['XUV700', 'Scorpio', 'Thar'],
        Kia: ['Seltos', 'Sonet', 'Carens'],
        Tata: ['Nexon', 'Harrier', 'Tiago'],
        MG: ['Astor', 'ZS EV', 'Hector'],
        Skoda: ['Rapid', 'Kushaq', 'Slavia'],
        Volkswagen: ['Polo', 'Vento', 'Taigun']
    };
    const variants = {
        Creta: ['E', 'S', 'SX'],
        i20: ['Magna', 'Sportz', 'Asta'],
        Venue: ['E', 'S', 'SX'],
        City: ['SV', 'V', 'ZX'],
        Amaze: ['S', 'V', 'ZX'],
        'WR-V': ['S', 'VX', 'ZX'],
        Swift: ['LXi', 'VXi', 'ZXi'],
        Baleno: ['Sigma', 'Delta', 'Zeta'],
        Dzire: ['LXI', 'VXI', 'ZXI'],
        Innova: ['G', 'GX', 'ZX'],
        Fortuner: ['4x2', '4x4', 'Legender'],
        Glanza: ['E', 'G', 'V'],
        '320d': ['Sport Line', 'Luxury Line', 'M Sport'],
        X1: ['sDrive20d', 'xLine', 'M Sport'],
        '5 Series': ['520d', '530d', '540i'],
        A4: ['Premium', 'Technology', 'S Line'],
        Q3: ['Premium', 'Technology', 'S Line'],
        Q5: ['Premium', 'Technology', 'S Line'],
        XUV700: ['MX', 'AX3', 'AX7'],
        Scorpio: ['S3', 'S5', 'Z4'],
        Thar: ['AX', 'LX', '4X4'],
        Seltos: ['HTE', 'HTX', 'GTX'],
        Sonet: ['HTE', 'HTX', 'GTX'],
        Carens: ['Premium', 'Luxury', 'X-Line'],
        Nexon: ['XM', 'XZ', 'XZA'],
        Harrier: ['XE', 'XM', 'XZ'],
        Tiago: ['XE', 'XT', 'XZ'],
        Astor: ['SH', 'S', 'A'],
        'ZS EV': ['Excite', 'Exclusive', 'Plush'],
        Hector: ['Style', 'Smart', 'Sharp'],
        Rapid: ['Active', 'Ambition', 'Style'],
        Kushaq: ['Style', 'Lifestyle', 'Monte Carlo'],
        Slavia: ['Active', 'Ambition', 'Style'],
        Polo: ['Trendline', 'Comfortline', 'Highline'],
        Vento: ['Trendline', 'Comfortline', 'Highline'],
        Taigun: ['Trendline', 'Comfortline', 'Highline']
    };

    function populateModels(brand) {
        if (!modelSelect || !variantSelect) return;
        modelSelect.innerHTML = '<option value="">Select model</option>';
        variantSelect.innerHTML = '<option value="">Select variant</option>';
        if (brand && models[brand]) {
            models[brand].forEach(function (model) {
                var option = document.createElement('option');
                option.value = model;
                option.textContent = model;
                modelSelect.appendChild(option);
            });
        }
    }

    function populateVariants(model) {
        if (!variantSelect) return;
        variantSelect.innerHTML = '<option value="">Select variant</option>';
        if (model && variants[model]) {
            variants[model].forEach(function (variant) {
                var option = document.createElement('option');
                option.value = variant;
                option.textContent = variant;
                variantSelect.appendChild(option);
            });
        }
    }

    brandButtons.forEach(function (button) {
        button.addEventListener('click', function () {
            brandButtons.forEach(function (item) { item.classList.remove('active'); });
            button.classList.add('active');
            var brand = button.getAttribute('data-brand');
            if (brandInput) brandInput.value = brand;
            populateModels(brand);
            showToast(brand + ' selected', 'success');
        });
    });

    modelSelect?.addEventListener('change', function (event) {
        populateVariants(event.target.value);
    });

    updateWizard();
});

function showToast(message, type) {
    var toastContainer = document.getElementById('toastContainer');
    if (!toastContainer) return;
    var toast = document.createElement('div');
    toast.className = 'toast align-items-center text-bg-' + (type === 'info' ? 'primary' : type) + ' border-0 show';
    toast.setAttribute('role', 'alert');
    toast.innerHTML = '<div class="d-flex"><div class="toast-body">' + message + '</div><button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>';
    toastContainer.appendChild(toast);
    setTimeout(function () { toast.remove(); }, 2400);
}
