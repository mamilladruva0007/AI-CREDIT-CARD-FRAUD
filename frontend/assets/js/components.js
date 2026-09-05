"use strict";


// ==========================================================
// COMPONENT MANAGER
// ==========================================================

class ComponentManager {

    // ------------------------------------------------------
    // Cache
    // ------------------------------------------------------

    static cache = new Map();


    // ------------------------------------------------------
    // Initialization State
    // ------------------------------------------------------

    static initialized = false;

    static sidebarInitialized = false;

    static keyboardInitialized = false;


    // ======================================================
    // COMPONENT DEFINITIONS
    // ======================================================

    static COMPONENTS = [

        {
            id: "sidebarContainer",
            path: "../components/sidebar.html"
        },

        {
            id: "toastComponent",
            path: "../components/toast.html"
        },

        {
            id: "loadingComponent",
            path: "../components/loading.html"
        }

    ];


    // ======================================================
    // LOAD SINGLE COMPONENT
    // ======================================================

    static async loadComponent(id, path) {

        const container =
            document.getElementById(id);


        if (!container) {

            console.warn(
                `Component container not found: ${id}`
            );

            return false;

        }


        try {

            // ------------------------------------------------
            // Check Cache
            // ------------------------------------------------

            let html =
                this.cache.get(path);


            // ------------------------------------------------
            // Fetch Component
            // ------------------------------------------------

            if (!html) {

                const response =
                    await fetch(
                        path,
                        {
                            cache: "no-cache"
                        }
                    );


                if (!response.ok) {

                    throw new Error(
                        `Unable to load component: ${path} ` +
                        `(${response.status})`
                    );

                }


                html =
                    await response.text();


                this.cache.set(
                    path,
                    html
                );

            }


            // ------------------------------------------------
            // Insert Component
            // ------------------------------------------------

            container.innerHTML =
                html;


            return true;

        }

        catch (error) {

            console.error(
                `Component loading failed: ${id}`,
                error
            );


            container.innerHTML = "";


            return false;

        }

    }


    // ======================================================
    // LOAD ALL COMPONENTS
    // ======================================================

    static async loadComponents() {

        const results =
            await Promise.all(

                this.COMPONENTS.map(
                    component =>
                        this.loadComponent(
                            component.id,
                            component.path
                        )
                )

            );


        const successful =
            results.filter(
                result => result === true
            ).length;


        console.log(
            `Components loaded: ${successful}/${this.COMPONENTS.length}`
        );


        return results;

    }


    // ======================================================
    // INITIALIZE SIDEBAR
    // ======================================================

    static initializeSidebar() {

        if (this.sidebarInitialized) {

            return;

        }


        const sidebar =
            document.getElementById(
                "sidebar"
            );

        const toggle =
            document.getElementById(
                "menuToggle"
            );

        const overlay =
            document.getElementById(
                "sidebarOverlay"
            );

        const close =
            document.getElementById(
                "closeSidebar"
            );


        if (!sidebar) {

            console.warn(
                "Sidebar element not found."
            );

            return;

        }


        if (!toggle) {

            console.warn(
                "Sidebar toggle element not found."
            );

            return;

        }


        // --------------------------------------------------
        // Mark Initialized
        // --------------------------------------------------

        this.sidebarInitialized =
            true;


        toggle.dataset.initialized =
            "true";


        // ==================================================
        // OPEN SIDEBAR
        // ==================================================

        const openSidebar = () => {

            sidebar.classList.add(
                "active"
            );


            overlay?.classList.add(
                "active"
            );


            document.body.classList.add(
                "sidebar-open"
            );

        };


        // ==================================================
        // CLOSE SIDEBAR
        // ==================================================

        const closeSidebar = () => {

            sidebar.classList.remove(
                "active"
            );


            overlay?.classList.remove(
                "active"
            );


            document.body.classList.remove(
                "sidebar-open"
            );

        };


        // ==================================================
        // TOGGLE SIDEBAR
        // ==================================================

        const toggleSidebar = () => {

            const isOpen =
                sidebar.classList.contains(
                    "active"
                );


            if (isOpen) {

                closeSidebar();

            }

            else {

                openSidebar();

            }

        };


        // --------------------------------------------------
        // Toggle Button
        // --------------------------------------------------

        toggle.addEventListener(
            "click",
            toggleSidebar
        );


        // --------------------------------------------------
        // Overlay
        // --------------------------------------------------

        if (overlay) {

            overlay.addEventListener(
                "click",
                closeSidebar
            );

        }


        // --------------------------------------------------
        // Close Button
        // --------------------------------------------------

        if (close) {

            close.addEventListener(
                "click",
                closeSidebar
            );

        }


        // --------------------------------------------------
        // Store Functions
        // --------------------------------------------------

        this.openSidebar =
            openSidebar;

        this.closeSidebar =
            closeSidebar;

        this.toggleSidebar =
            toggleSidebar;


        // ==================================================
        // KEYBOARD SUPPORT
        // ==================================================

        this.initializeKeyboard();

    }


    // ======================================================
    // KEYBOARD EVENTS
    // ======================================================

    static initializeKeyboard() {

        if (this.keyboardInitialized) {

            return;

        }


        this.keyboardInitialized =
            true;


        document.addEventListener(
            "keydown",
            event => {

                if (event.key === "Escape") {

                    if (
                        typeof this.closeSidebar ===
                        "function"
                    ) {

                        this.closeSidebar();

                    }

                }

            }
        );

    }


    // ======================================================
    // ACTIVE MENU
    // ======================================================

    static setActiveMenu() {

        let page =
            window.location.pathname
                .split("/")
                .pop();


        // --------------------------------------------------
        // Remove Extension
        // --------------------------------------------------

        page =
            page.replace(
                ".html",
                ""
            );


        // --------------------------------------------------
        // Empty Page Handling
        // --------------------------------------------------

        if (!page) {

            page =
                "dashboard";

        }


        const menuLinks =
            document.querySelectorAll(
                ".menu-link"
            );


        menuLinks.forEach(
            link => {

                link.classList.remove(
                    "active"
                );


                const linkPage =
                    link.dataset.page;


                if (
                    linkPage === page
                ) {

                    link.classList.add(
                        "active"
                    );

                }

            }
        );

    }


    // ======================================================
    // REFRESH ACTIVE MENU
    // ======================================================

    static refreshActiveMenu() {

        this.setActiveMenu();

    }


    // ======================================================
    // INITIALIZE
    // ======================================================

    static async initialize() {

        if (this.initialized) {

            return;

        }


        // --------------------------------------------------
        // Load Components
        // --------------------------------------------------

        await this.loadComponents();


        // --------------------------------------------------
        // Wait for DOM Update
        // --------------------------------------------------

        await new Promise(
            resolve => {

                requestAnimationFrame(
                    resolve
                );

            }
        );


        // --------------------------------------------------
        // Initialize Sidebar
        // --------------------------------------------------

        this.initializeSidebar();


        // --------------------------------------------------
        // Set Active Menu
        // --------------------------------------------------

        this.setActiveMenu();


        // --------------------------------------------------
        // Mark Manager Initialized
        // --------------------------------------------------

        this.initialized =
            true;


        console.log(
            "Components initialized"
        );

    }


    // ======================================================
    // RESET
    // ======================================================

    static reset() {

        this.initialized =
            false;

        this.sidebarInitialized =
            false;

        this.keyboardInitialized =
            false;

    }


    // ======================================================
    // CLEAR CACHE
    // ======================================================

    static clearCache() {

        this.cache.clear();

        console.log(
            "Component cache cleared"
        );

    }

}


// ==========================================================
// GLOBAL EXPORT
// ==========================================================

window.ComponentManager =
    ComponentManager;


// ==========================================================
// DOM READY
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    async () => {

        try {

            await ComponentManager.initialize();

        }

        catch (error) {

            console.error(
                "Component initialization failed:",
                error
            );

        }

    }
);