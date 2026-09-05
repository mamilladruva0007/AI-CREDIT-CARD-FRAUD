"use strict";

// ==========================================================
// SecureGuard AI - Utility Manager
// ==========================================================

class Utils {

    // ======================================================
    // Component Cache
    // ======================================================

    static componentCache = new Map();

    static loadingComponents = new Map();

    static initialized = false;


    // ======================================================
    // Load Single Component
    // ======================================================

    static async loadComponent(
        id,
        file
    ) {

        const container =
            document.getElementById(id);

        if (!container) {

            console.warn(
                `Component container not found: #${id}`
            );

            return false;

        }


        try {

            let html =
                this.componentCache.get(file);


            if (!html) {

                if (
                    this.loadingComponents.has(file)
                ) {

                    html =
                        await this.loadingComponents.get(file);

                }

                else {

                    const request =
                        fetch(
                            file,
                            {
                                cache: "no-cache"
                            }
                        )
                        .then(
                            async response => {

                                if (
                                    !response.ok
                                ) {

                                    throw new Error(
                                        `Unable to load ${file} (${response.status})`
                                    );

                                }

                                return await response.text();

                            }
                        );


                    this.loadingComponents.set(
                        file,
                        request
                    );


                    try {

                        html =
                            await request;

                    }

                    finally {

                        this.loadingComponents.delete(
                            file
                        );

                    }

                }


                this.componentCache.set(
                    file,
                    html
                );

            }


            container.innerHTML =
                html;


            // ==================================================
            // Initialize Loaded Component
            // ==================================================

            if (
                id === "sidebar" ||
                id === "sidebarContainer"
            ) {

                this.initializeSidebar();

            }


            if (
                id === "navbar"
            ) {

                this.initializeNavbar();

            }


            return true;

        }

        catch (error) {

            console.error(
                "Component Error:",
                error
            );


            container.innerHTML = `

                <div class="component-error">

                    Unable to load component.

                </div>

            `;


            return false;

        }

    }


    // ======================================================
    // Load All Components
    // ======================================================

    static async loadComponents() {

        const components = [

            {
                id: "navbar",
                file: "../components/navbar.html"
            },

            {
                id: "sidebar",
                file: "../components/sidebar.html"
            },

            {
                id: "sidebarContainer",
                file: "../components/sidebar.html"
            },

            {
                id: "footer",
                file: "../components/footer.html"
            },

            {
                id: "toastComponent",
                file: "../components/toast.html"
            },

            {
                id: "loadingComponent",
                file: "../components/loading.html"
            }

        ];


        const loaded =
            new Set();


        for (
            const component
            of components
        ) {

            const container =
                document.getElementById(
                    component.id
                );


            if (
                !container
            ) {

                continue;

            }


            // Prevent loading the same component
            // multiple times when both IDs exist.

            const key =
                `${component.id}:${component.file}`;


            if (
                loaded.has(key)
            ) {

                continue;

            }


            await this.loadComponent(
                component.id,
                component.file
            );


            loaded.add(key);

        }


        return true;

    }


    // ======================================================
    // Initialize Sidebar
    // ======================================================

    static initializeSidebar() {

        const sidebar =
            document.getElementById(
                "sidebar"
            );


        const overlay =
            document.getElementById(
                "sidebarOverlay"
            );


        const openButton =
            document.getElementById(
                "menuToggle"
            );


        const closeButton =
            document.getElementById(
                "closeSidebar"
            );


        if (
            !sidebar ||
            !openButton
        ) {

            return;

        }


        if (
            openButton.dataset.sidebarInitialized ===
            "true"
        ) {

            return;

        }


        openButton.dataset.sidebarInitialized =
            "true";


        const openSidebar = () => {

            sidebar.classList.add(
                "active"
            );

            overlay?.classList.add(
                "active"
            );

        };


        const closeSidebar = () => {

            sidebar.classList.remove(
                "active"
            );

            overlay?.classList.remove(
                "active"
            );

        };


        const toggleSidebar = () => {

            const isOpen =
                sidebar.classList.contains(
                    "active"
                );


            if (
                isOpen
            ) {

                closeSidebar();

            }

            else {

                openSidebar();

            }

        };


        openButton.addEventListener(
            "click",
            toggleSidebar
        );


        closeButton?.addEventListener(
            "click",
            closeSidebar
        );


        overlay?.addEventListener(
            "click",
            closeSidebar
        );


        document.addEventListener(
            "keydown",
            event => {

                if (
                    event.key ===
                    "Escape"
                ) {

                    closeSidebar();

                }

            }
        );

    }


    // ======================================================
    // Initialize Navbar
    // ======================================================

    static initializeNavbar() {

        const navbar =
            document.querySelector(
                ".navbar"
            );


        if (
            !navbar
        ) {

            return;

        }


        navbar.classList.add(
            "component-ready"
        );

    }


    // ======================================================
    // Counter Animation
    // ======================================================

    static counterAnimation() {

        const counters =
            document.querySelectorAll(
                ".counter"
            );


        counters.forEach(
            counter => {

                if (
                    counter.dataset.animated ===
                    "true"
                ) {

                    return;

                }


                const target =
                    Number(
                        counter.dataset.target
                    );


                if (
                    Number.isNaN(target)
                ) {

                    return;

                }


                counter.dataset.animated =
                    "true";


                const duration =
                    1600;


                const startTime =
                    performance.now();


                const animate =
                    currentTime => {

                        const elapsed =
                            currentTime -
                            startTime;


                        const progress =
                            Math.min(
                                elapsed /
                                duration,
                                1
                            );


                        const eased =
                            1 -
                            Math.pow(
                                1 - progress,
                                3
                            );


                        const current =
                            target *
                            eased;


                        counter.textContent =
                            Math.round(
                                current
                            );


                        if (
                            progress < 1
                        ) {

                            requestAnimationFrame(
                                animate
                            );

                        }

                        else {

                            counter.textContent =
                                Math.round(
                                    target
                                );

                        }

                    };


                requestAnimationFrame(
                    animate
                );

            }
        );

    }


    // ======================================================
    // Toast Notification
    // ======================================================

    static showToast(
        title,
        message,
        type = "success"
    ) {

        const toast =
            document.getElementById(
                "toast"
            );


        if (
            !toast
        ) {

            console.warn(
                "Toast element not found."
            );

            return;

        }


        const icon =
            document.getElementById(
                "toastIcon"
            );


        const toastTitle =
            document.getElementById(
                "toastTitle"
            );


        const toastMessage =
            document.getElementById(
                "toastMessage"
            );


        if (
            toastTitle
        ) {

            toastTitle.textContent =
                title || "";

        }


        if (
            toastMessage
        ) {

            toastMessage.textContent =
                message || "";

        }


        const icons = {

            success:
                "✓",

            error:
                "✕",

            warning:
                "!",

            info:
                "ℹ"

        };


        const colors = {

            success:
                "#18C7F5",

            error:
                "#FF4D5A",

            warning:
                "#F5B400",

            info:
                "#3B82F6"

        };


        const selectedType =
            Object.prototype.hasOwnProperty.call(
                icons,
                type
            )
                ? type
                : "success";


        if (
            icon
        ) {

            icon.textContent =
                icons[selectedType];


            icon.style.background =
                colors[selectedType];

        }


        toast.classList.remove(
            "show"
        );


        void toast.offsetWidth;


        toast.classList.add(
            "show"
        );


        if (
            toast._timeout
        ) {

            clearTimeout(
                toast._timeout
            );

        }


        toast._timeout =
            setTimeout(
                () => {

                    toast.classList.remove(
                        "show"
                    );

                },
                3000
            );

    }


    // ======================================================
    // Show Loader
    // ======================================================

    static showLoader() {

        const loader =
            document.getElementById(
                "loader"
            );


        if (
            loader
        ) {

            loader.style.display =
                "flex";

            loader.classList.add(
                "active"
            );

        }

    }


    // ======================================================
    // Hide Loader
    // ======================================================

    static hideLoader() {

        const loader =
            document.getElementById(
                "loader"
            );


        if (
            loader
        ) {

            loader.classList.remove(
                "active"
            );

            loader.style.display =
                "none";

        }

    }


    // ======================================================
    // Currency Formatter
    // ======================================================

    static formatCurrency(
        amount
    ) {

        const numericAmount =
            Number(
                amount
            );


        if (
            Number.isNaN(
                numericAmount
            )
        ) {

            return "₹0.00";

        }


        return new Intl.NumberFormat(
            "en-IN",
            {

                style:
                    "currency",

                currency:
                    "INR",

                minimumFractionDigits:
                    2,

                maximumFractionDigits:
                    2

            }
        ).format(
            numericAmount
        );

    }


    // ======================================================
    // Date Formatter
    // ======================================================

    static formatDate(
        date
    ) {

        if (
            !date
        ) {

            return "-";

        }


        const parsedDate =
            new Date(
                date
            );


        if (
            Number.isNaN(
                parsedDate.getTime()
            )
        ) {

            return "-";

        }


        return parsedDate.toLocaleString(
            "en-IN",
            {

                dateStyle:
                    "medium",

                timeStyle:
                    "short"

            }
        );

    }


    // ======================================================
    // Authentication Guard
    // ======================================================

    static requireLogin() {

        const token =
            localStorage.getItem(
                "access_token"
            );


        const currentPage =
            window.location.pathname
                .split("/")
                .pop()
                .toLowerCase();


        const publicPages = [

            "",

            "index.html",

            "login.html",

            "register.html",

            "forgot-password.html",

            "reset-password.html"

        ];


        if (
            !token &&
            !publicPages.includes(
                currentPage
            )
        ) {

            window.location.replace(
                "login.html"
            );


            return false;

        }


        return true;

    }


    // ======================================================
    // Apply Role Permissions
    // ======================================================

    static applyRolePermissions() {

        const role =
            localStorage.getItem(
                "role"
            );


        document
            .querySelectorAll(
                "[data-role]"
            )
            .forEach(
                element => {

                    const requiredRole =
                        element.dataset.role;


                    if (
                        requiredRole &&
                        role !== requiredRole
                    ) {

                        element.remove();

                    }

                }
            );

    }


    // ======================================================
    // Logout
    // ======================================================

    static logout() {

        const keys = [

            "access_token",

            "refresh_token",

            "user_id",

            "username",

            "full_name",

            "email",

            "is_active",

            "is_verified",

            "role",

            "user"

        ];


        keys.forEach(
            key => {

                localStorage.removeItem(
                    key
                );

            }
        );


        sessionStorage.clear();


        window.location.replace(
            "login.html"
        );

    }


    // ======================================================
    // Active Menu
    // ======================================================

    static setActiveMenu() {

        const currentPage =
            window.location.pathname
                .split("/")
                .pop()
                .replace(
                    ".html",
                    ""
                )
                .toLowerCase();


        document
            .querySelectorAll(
                ".menu-link[data-page]"
            )
            .forEach(
                link => {

                    link.classList.remove(
                        "active"
                    );


                    const linkPage =
                        String(
                            link.dataset.page ||
                            ""
                        )
                        .replace(
                            ".html",
                            ""
                        )
                        .toLowerCase();


                    if (
                        linkPage ===
                        currentPage
                    ) {

                        link.classList.add(
                            "active"
                        );

                    }

                }
            );

    }

}


// ==========================================================
// Global Wrapper Functions
// ==========================================================

async function loadComponent(
    id,
    file
) {

    return await Utils.loadComponent(
        id,
        file
    );

}


async function loadComponents() {

    return await Utils.loadComponents();

}


function showToast(
    title,
    message,
    type = "success"
) {

    Utils.showToast(
        title,
        message,
        type
    );

}


function showLoader() {

    Utils.showLoader();

}


function hideLoader() {

    Utils.hideLoader();

}


function formatCurrency(
    amount
) {

    return Utils.formatCurrency(
        amount
    );

}


function formatDate(
    date
) {

    return Utils.formatDate(
        date
    );

}


function requireLogin() {

    return Utils.requireLogin();

}


function applyRolePermissions() {

    Utils.applyRolePermissions();

}


function counterAnimation() {

    Utils.counterAnimation();

}


function logout() {

    Utils.logout();

}


// ==========================================================
// Global Logout Listener
// ==========================================================

document.addEventListener(
    "click",
    event => {

        const logoutButton =
            event.target.closest(
                "#logoutButton"
            );


        if (
            logoutButton
        ) {

            event.preventDefault();

            Utils.logout();

        }

    }
);


// ==========================================================
// DOM Ready
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    async () => {

        if (
            Utils.initialized
        ) {

            return;

        }


        Utils.initialized =
            true;


        // ==================================================
        // Authentication
        // ==================================================

        if (
            !Utils.requireLogin()
        ) {

            return;

        }


        // ==================================================
        // Load Components
        // ==================================================

        await Utils.loadComponents();


        // ==================================================
        // Active Menu
        // ==================================================

        Utils.setActiveMenu();


        // ==================================================
        // Role Permissions
        // ==================================================

        Utils.applyRolePermissions();


        console.log(
            "SecureGuard AI components loaded successfully."
        );

    }
);


// ==========================================================
// Window Loaded
// ==========================================================

window.addEventListener(
    "load",
    () => {

        if (
            !Utils.requireLogin()
        ) {

            return;

        }


        Utils.counterAnimation();


        Utils.setActiveMenu();


        console.log(
            "SecureGuard AI application ready."
        );

    }
);


// ==========================================================
// Export Global Objects
// ==========================================================

window.Utils =
    Utils;


window.loadComponent =
    loadComponent;


window.loadComponents =
    loadComponents;


window.showToast =
    showToast;


window.showLoader =
    showLoader;


window.hideLoader =
    hideLoader;


window.formatCurrency =
    formatCurrency;


window.formatDate =
    formatDate;


window.requireLogin =
    requireLogin;


window.applyRolePermissions =
    applyRolePermissions;


window.counterAnimation =
    counterAnimation;


window.logout =
    logout;


console.log(
    "SecureGuard AI Utils Module Loaded Successfully"
);