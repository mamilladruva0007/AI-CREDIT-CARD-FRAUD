"use strict";

// ==========================================================
// SecureGuard AI - Sidebar Module
// ==========================================================


// ==========================================================
// Initialization State
// ==========================================================

let sidebarInitialized = false;


// ==========================================================
// Initialize Sidebar
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    initializeSidebar
);


// ==========================================================
// Initialize
// ==========================================================

function initializeSidebar() {

    if (sidebarInitialized) {

        return;

    }

    const sidebar =
        document.getElementById(
            "sidebar"
        );

    const overlay =
        document.getElementById(
            "sidebarOverlay"
        );

    const openBtn =
        document.getElementById(
            "menuToggle"
        );

    const closeBtn =
        document.getElementById(
            "closeSidebar"
        );


    // ======================================================
    // Validate Sidebar
    // ======================================================

    if (
        !sidebar &&
        !overlay &&
        !openBtn &&
        !closeBtn
    ) {

        console.warn(
            "Sidebar elements not found."
        );

        return;

    }


    // ======================================================
    // Helper Functions
    // ======================================================

    function openSidebar() {

        sidebar?.classList.add(
            "active"
        );

        overlay?.classList.add(
            "active"
        );

        document.body.classList.add(
            "sidebar-open"
        );

    }


    function closeSidebar() {

        sidebar?.classList.remove(
            "active"
        );

        overlay?.classList.remove(
            "active"
        );

        document.body.classList.remove(
            "sidebar-open"
        );

    }


    function toggleSidebar() {

        const isOpen =
            sidebar?.classList.contains(
                "active"
            );

        if (isOpen) {

            closeSidebar();

        } else {

            openSidebar();

        }

    }


    // ======================================================
    // Open Button
    // ======================================================

    if (
        openBtn
    ) {

        openBtn.addEventListener(
            "click",
            toggleSidebar
        );

    }


    // ======================================================
    // Close Button
    // ======================================================

    if (
        closeBtn
    ) {

        closeBtn.addEventListener(
            "click",
            closeSidebar
        );

    }


    // ======================================================
    // Overlay
    // ======================================================

    if (
        overlay
    ) {

        overlay.addEventListener(
            "click",
            closeSidebar
        );

    }


    // ======================================================
    // Escape Key
    // ======================================================

    document.addEventListener(
        "keydown",
        event => {

            if (
                event.key === "Escape"
            ) {

                closeSidebar();

            }

        }
    );


    // ======================================================
    // Close Sidebar When Menu Link Is Clicked
    // ======================================================

    document
        .querySelectorAll(
            "#sidebar a"
        )
        .forEach(
            link => {

                link.addEventListener(
                    "click",
                    () => {

                        closeSidebar();

                    }
                );

            }
        );


    // ======================================================
    // Mark Initialized
    // ======================================================

    sidebarInitialized = true;


    console.log(
        "SecureGuard Sidebar Initialized"
    );

}


// ==========================================================
// Public API
// ==========================================================

window.sidebar = {

    open: function () {

        const sidebar =
            document.getElementById(
                "sidebar"
            );

        const overlay =
            document.getElementById(
                "sidebarOverlay"
            );

        sidebar?.classList.add(
            "active"
        );

        overlay?.classList.add(
            "active"
        );

        document.body.classList.add(
            "sidebar-open"
        );

    },


    close: function () {

        const sidebar =
            document.getElementById(
                "sidebar"
            );

        const overlay =
            document.getElementById(
                "sidebarOverlay"
            );

        sidebar?.classList.remove(
            "active"
        );

        overlay?.classList.remove(
            "active"
        );

        document.body.classList.remove(
            "sidebar-open"
        );

    },


    toggle: function () {

        const sidebar =
            document.getElementById(
                "sidebar"
            );

        if (
            sidebar?.classList.contains(
                "active"
            )
        ) {

            window.sidebar.close();

        } else {

            window.sidebar.open();

        }

    }

};


// ==========================================================
// Sidebar Ready
// ==========================================================

console.log(
    "SecureGuard Sidebar Module Loaded"
);