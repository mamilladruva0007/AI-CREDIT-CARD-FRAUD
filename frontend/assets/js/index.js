"use strict";

// ==========================================================
// SecureGuard AI Landing Page
// Complete Landing Page Module
// ==========================================================

(function () {

    // ==========================================================
    // Configuration
    // ==========================================================

    const CONFIG = {
        scrollOffset: 120,
        backToTopOffset: 500,
        revealThreshold: 0.15,
        counterThreshold: 0.5,
        counterDuration: 1600,
        rippleDuration: 600,
        ctaPulseInterval: 5000,
        ctaPulseDuration: 1000,
        scrollDebounce: 10
    };


    // ==========================================================
    // State
    // ==========================================================

    let initialized = false;

    let counterObserver = null;

    let revealObserver = null;

    let backToTopButton = null;

    let ctaPulseTimer = null;


    // ==========================================================
    // Initialize
    // ==========================================================

    document.addEventListener(
        "DOMContentLoaded",
        initializeLandingPage
    );


    // ==========================================================
    // Initialize Landing Page
    // ==========================================================

    function initializeLandingPage() {

        if (initialized) {

            return;

        }

        initialized = true;

        registerNavigation();

        updateNavbar();

        highlightActiveSection();

        initializeCounters();

        initializeRevealAnimations();

        initializeFeatureHover();

        initializeStatisticsHover();

        initializeBackToTop();

        initializeHeroAnimation();

        initializeRippleEffect();

        initializeCTAAnimation();

        initializeResizeHandler();

        initializeScrollHandler();

        console.log(
            "SecureGuard AI Landing Page Initialized"
        );

    }


    // ==========================================================
    // Register Navigation
    // ==========================================================

    function registerNavigation() {

        const links =
            document.querySelectorAll(
                'a[href^="#"]'
            );

        links.forEach(
            link => {

                if (
                    link.dataset.navigationInitialized ===
                    "true"
                ) {

                    return;

                }

                link.dataset.navigationInitialized =
                    "true";

                link.addEventListener(
                    "click",
                    smoothScroll
                );

            }
        );

    }


    // ==========================================================
    // Smooth Scroll
    // ==========================================================

    function smoothScroll(event) {

        const href =
            this.getAttribute("href");

        if (
            !href ||
            href === "#" ||
            !href.startsWith("#")
        ) {

            return;

        }

        const target =
            document.querySelector(
                href
            );

        if (!target) {

            return;

        }

        event.preventDefault();

        target.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

        history.replaceState(
            null,
            "",
            href
        );

    }


    // ==========================================================
    // Navbar Background
    // ==========================================================

    function updateNavbar() {

        const navbar =
            document.querySelector(
                ".navbar"
            );

        if (!navbar) {

            return;

        }

        if (
            window.scrollY > 60
        ) {

            navbar.classList.add(
                "scrolled"
            );

        }
        else {

            navbar.classList.remove(
                "scrolled"
            );

        }

    }


    // ==========================================================
    // Active Navigation
    // ==========================================================

    function highlightActiveSection() {

        const sections =
            document.querySelectorAll(
                "section[id]"
            );

        const links =
            document.querySelectorAll(
                ".nav-links a"
            );

        if (
            !sections.length ||
            !links.length
        ) {

            return;

        }

        let current = "";

        const scrollPosition =
            window.scrollY +
            CONFIG.scrollOffset;

        sections.forEach(
            section => {

                const top =
                    section.offsetTop;

                const bottom =
                    top +
                    section.offsetHeight;

                if (
                    scrollPosition >= top &&
                    scrollPosition < bottom
                ) {

                    current =
                        section.id;

                }

            }
        );

        links.forEach(
            link => {

                const href =
                    link.getAttribute(
                        "href"
                    );

                link.classList.remove(
                    "active"
                );

                if (
                    href === `#${current}`
                ) {

                    link.classList.add(
                        "active"
                    );

                }

            }
        );

    }


    // ==========================================================
    // Animated Statistics
    // ==========================================================

    function initializeCounters() {

        const counters =
            document.querySelectorAll(
                ".stat-card h2"
            );

        if (!counters.length) {

            return;

        }

        if (
            !("IntersectionObserver" in window)
        ) {

            counters.forEach(
                animateCounter
            );

            return;

        }

        counterObserver =
            new IntersectionObserver(
                entries => {

                    entries.forEach(
                        entry => {

                            if (
                                !entry.isIntersecting
                            ) {

                                return;

                            }

                            animateCounter(
                                entry.target
                            );

                            counterObserver.unobserve(
                                entry.target
                            );

                        }
                    );

                },
                {
                    threshold:
                        CONFIG.counterThreshold
                }
            );


        counters.forEach(
            counter => {

                counterObserver.observe(
                    counter
                );

            }
        );

    }


    // ==========================================================
    // Counter Animation
    // ==========================================================

    function animateCounter(element) {

        if (!element) {

            return;

        }

        const originalText =
            element.textContent.trim();

        const numericMatch =
            originalText.match(
                /[\d,]+(?:\.\d+)?/
            );

        if (!numericMatch) {

            return;

        }

        const numericValue =
            parseFloat(
                numericMatch[0]
                    .replace(/,/g, "")
            );

        if (
            !Number.isFinite(
                numericValue
            )
        ) {

            return;

        }

        const prefix =
            originalText.substring(
                0,
                numericMatch.index
            );

        const suffix =
            originalText.substring(
                numericMatch.index +
                numericMatch[0].length
            );

        const isDecimal =
            numericMatch[0].includes(
                "."
            );

        const decimals =
            isDecimal
                ? (
                    numericMatch[0]
                        .split(".")[1]
                        ?.length || 0
                )
                : 0;


        const startTime =
            performance.now();


        function updateCounter(
            currentTime
        ) {

            const elapsed =
                currentTime -
                startTime;

            const progress =
                Math.min(
                    elapsed /
                    CONFIG.counterDuration,
                    1
                );


            const eased =
                1 -
                Math.pow(
                    1 - progress,
                    3
                );


            const currentValue =
                numericValue *
                eased;


            let formattedValue;


            if (isDecimal) {

                formattedValue =
                    currentValue.toFixed(
                        decimals
                    );

            }
            else {

                formattedValue =
                    Math.floor(
                        currentValue
                    ).toLocaleString(
                        "en-IN"
                    );

            }


            element.textContent =
                `${prefix}${formattedValue}${suffix}`;


            if (
                progress < 1
            ) {

                requestAnimationFrame(
                    updateCounter
                );

            }
            else {

                element.textContent =
                    originalText;

            }

        }


        requestAnimationFrame(
            updateCounter
        );

    }


    // ==========================================================
    // Reveal Animations
    // ==========================================================

    function initializeRevealAnimations() {

        const elements =
            document.querySelectorAll(
                ".feature-card, .stat-card, .cta-card, .enterprise"
            );

        if (!elements.length) {

            return;

        }


        elements.forEach(
            element => {

                element.classList.add(
                    "hidden"
                );

            }
        );


        if (
            !("IntersectionObserver" in window)
        ) {

            elements.forEach(
                element => {

                    element.classList.add(
                        "show"
                    );

                }
            );

            return;

        }


        revealObserver =
            new IntersectionObserver(
                entries => {

                    entries.forEach(
                        entry => {

                            if (
                                !entry.isIntersecting
                            ) {

                                return;

                            }

                            entry.target.classList.add(
                                "show"
                            );

                            revealObserver.unobserve(
                                entry.target
                            );

                        }
                    );

                },
                {
                    threshold:
                        CONFIG.revealThreshold
                }
            );


        elements.forEach(
            element => {

                revealObserver.observe(
                    element
                );

            }
        );

    }


    // ==========================================================
    // Feature Card Hover
    // ==========================================================

    function initializeFeatureHover() {

        const cards =
            document.querySelectorAll(
                ".feature-card"
            );

        cards.forEach(
            card => {

                card.addEventListener(
                    "mouseenter",
                    () => {

                        card.style.transform =
                            "translateY(-10px) scale(1.02)";

                    }
                );


                card.addEventListener(
                    "mouseleave",
                    () => {

                        card.style.transform =
                            "";

                    }
                );

            }
        );

    }


    // ==========================================================
    // Statistics Hover
    // ==========================================================

    function initializeStatisticsHover() {

        const cards =
            document.querySelectorAll(
                ".stat-card"
            );

        cards.forEach(
            card => {

                card.addEventListener(
                    "mouseenter",
                    () => {

                        card.style.boxShadow =
                            "0 20px 45px rgba(24,199,245,.18)";

                    }
                );


                card.addEventListener(
                    "mouseleave",
                    () => {

                        card.style.boxShadow =
                            "";

                    }
                );

            }
        );

    }


    // ==========================================================
    // Back To Top
    // ==========================================================

    function initializeBackToTop() {

        if (
            document.getElementById(
                "backToTop"
            )
        ) {

            backToTopButton =
                document.getElementById(
                    "backToTop"
                );

        }
        else {

            backToTopButton =
                document.createElement(
                    "button"
                );

            backToTopButton.id =
                "backToTop";

            backToTopButton.type =
                "button";

            backToTopButton.setAttribute(
                "aria-label",
                "Back to top"
            );

            backToTopButton.innerHTML =
                '<i class="fa-solid fa-arrow-up"></i>';

            document.body.appendChild(
                backToTopButton
            );

        }


        updateBackToTop();


        backToTopButton.addEventListener(
            "click",
            scrollToTop
        );

    }


    // ==========================================================
    // Update Back To Top
    // ==========================================================

    function updateBackToTop() {

        if (!backToTopButton) {

            return;

        }

        if (
            window.scrollY >
            CONFIG.backToTopOffset
        ) {

            backToTopButton.classList.add(
                "show"
            );

        }
        else {

            backToTopButton.classList.remove(
                "show"
            );

        }

    }


    // ==========================================================
    // Scroll To Top
    // ==========================================================

    function scrollToTop() {

        window.scrollTo({

            top: 0,

            behavior: "smooth"

        });

    }


    // ==========================================================
    // Hero Animation
    // ==========================================================

    function initializeHeroAnimation() {

        const activateHero =
            () => {

                const hero =
                    document.querySelector(
                        ".hero"
                    );

                if (!hero) {

                    return;

                }

                hero.classList.add(
                    "loaded"
                );

            };


        if (
            document.readyState ===
            "complete"
        ) {

            activateHero();

        }
        else {

            window.addEventListener(
                "load",
                activateHero,
                {
                    once: true
                }
            );

        }

    }


    // ==========================================================
    // Button Ripple Effect
    // ==========================================================

    function initializeRippleEffect() {

        const buttons =
            document.querySelectorAll(
                ".btn"
            );

        buttons.forEach(
            button => {

                if (
                    button.dataset.rippleInitialized ===
                    "true"
                ) {

                    return;

                }

                button.dataset.rippleInitialized =
                    "true";


                button.addEventListener(
                    "click",
                    createRipple
                );

            }
        );

    }


    // ==========================================================
    // Create Ripple
    // ==========================================================

    function createRipple(event) {

        const button =
            this;

        const rect =
            button.getBoundingClientRect();

        const ripple =
            document.createElement(
                "span"
            );

        ripple.className =
            "ripple";


        ripple.style.left =
            `${event.clientX - rect.left}px`;


        ripple.style.top =
            `${event.clientY - rect.top}px`;


        button.appendChild(
            ripple
        );


        setTimeout(
            () => {

                ripple.remove();

            },
            CONFIG.rippleDuration
        );

    }


    // ==========================================================
    // CTA Animation
    // ==========================================================

    function initializeCTAAnimation() {

        const ctaButton =
            document.querySelector(
                ".cta .btn-primary"
            );

        if (!ctaButton) {

            return;

        }


        if (ctaPulseTimer) {

            clearInterval(
                ctaPulseTimer
            );

        }


        ctaPulseTimer =
            setInterval(
                () => {

                    ctaButton.classList.add(
                        "pulse"
                    );


                    setTimeout(
                        () => {

                            ctaButton.classList.remove(
                                "pulse"
                            );

                        },
                        CONFIG.ctaPulseDuration
                    );

                },
                CONFIG.ctaPulseInterval
            );

    }


    // ==========================================================
    // Resize Handler
    // ==========================================================

    function initializeResizeHandler() {

        window.addEventListener(
            "resize",
            debounce(
                () => {

                    updateNavbar();

                    highlightActiveSection();

                },
                100
            )
        );

    }


    // ==========================================================
    // Scroll Handler
    // ==========================================================

    function initializeScrollHandler() {

        window.addEventListener(
            "scroll",
            debounce(
                () => {

                    updateNavbar();

                    highlightActiveSection();

                    updateBackToTop();

                },
                CONFIG.scrollDebounce
            ),
            {
                passive: true
            }
        );

    }


    // ==========================================================
    // Debounce Utility
    // ==========================================================

    function debounce(
        callback,
        delay
    ) {

        let timer = null;


        return function (...args) {

            clearTimeout(
                timer
            );


            timer =
                setTimeout(
                    () => {

                        callback.apply(
                            this,
                            args
                        );

                    },
                    delay
                );

        };

    }


    // ==========================================================
    // Public API
    // ==========================================================

    window.landing = {

        initialize:
            initializeLandingPage,

        updateNavbar:
            updateNavbar,

        highlightActiveSection:
            highlightActiveSection,

        scrollToTop:
            scrollToTop,

        animateCounter:
            animateCounter

    };


    // ==========================================================
    // Landing Ready
    // ==========================================================

    console.log(
        "SecureGuard AI Landing Page Module Loaded"
    );

})();