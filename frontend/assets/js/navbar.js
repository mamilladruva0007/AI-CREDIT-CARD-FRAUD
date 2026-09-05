"use strict";

// ==========================================================
// SecureGuard AI Navbar
// Multi-Page Application Version
// No SPA Router
// No #mainContent Required
// ==========================================================

console.log("Navbar Module Loaded");


// ==========================================================
// GLOBAL STATE
// ==========================================================

let navbarInitialized = false;

let clockTimer = null;


// ==========================================================
// DOM READY
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    initializeNavbar
);


// ==========================================================
// MAIN INITIALIZATION
// ==========================================================

function initializeNavbar() {

    if (navbarInitialized) {

        return;

    }

    navbarInitialized = true;

    initClock();

    initRefresh();

    initNotifications();

    initProfileDropdown();

    initTheme();

    initSearch();

    initNavigation();

    updateCurrentPage();

    updateUserInformation();

    calculateNotificationCount();

    console.log(
        "SecureGuard AI Navbar Initialized Successfully"
    );

}


// ==========================================================
// CLOCK SYSTEM
// ==========================================================

function initClock() {

    updateTime();

    if (clockTimer) {

        clearInterval(
            clockTimer
        );

    }

    clockTimer = setInterval(
        updateTime,
        1000
    );

}


// ==========================================================
// UPDATE CLOCK
// ==========================================================

function updateTime() {

    const currentDateEl =
        document.getElementById(
            "currentDate"
        );

    const currentTimeEl =
        document.getElementById(
            "currentTime"
        );

    const now =
        new Date();


    // ======================================================
    // DATE
    // ======================================================

    if (currentDateEl) {

        currentDateEl.textContent =
            now.toLocaleDateString(
                undefined,
                {
                    weekday: "short",
                    day: "2-digit",
                    month: "short",
                    year: "numeric"
                }
            );

    }


    // ======================================================
    // TIME
    // ======================================================

    if (currentTimeEl) {

        currentTimeEl.textContent =
            now.toLocaleTimeString(
                undefined,
                {
                    hour: "2-digit",
                    minute: "2-digit",
                    second: "2-digit"
                }
            );

    }

}


// ==========================================================
// REFRESH BUTTON
// ==========================================================

function initRefresh() {

    const refreshButton =
        document.getElementById(
            "refreshButton"
        );

    if (!refreshButton) {

        return;

    }


    if (
        refreshButton.dataset.initialized ===
        "true"
    ) {

        return;

    }


    refreshButton.dataset.initialized =
        "true";


    refreshButton.addEventListener(
        "click",
        handleRefresh
    );

}


// ==========================================================
// HANDLE REFRESH
// ==========================================================

function handleRefresh() {

    const refreshButton =
        document.getElementById(
            "refreshButton"
        );

    if (!refreshButton) {

        return;

    }


    if (
        refreshButton.classList.contains(
            "refreshing"
        )
    ) {

        return;

    }


    refreshButton.classList.add(
        "refreshing"
    );

    refreshButton.classList.add(
        "spin"
    );


    setTimeout(
        () => {

            window.location.reload();

        },
        500
    );

}


// ==========================================================
// NOTIFICATIONS
// ==========================================================

function initNotifications() {

    const notificationButton =
        document.getElementById(
            "notificationIcon"
        );

    const notificationWrapper =
        document.querySelector(
            ".notification-wrapper"
        );

    const markAllRead =
        document.getElementById(
            "markAllRead"
        );


    // ======================================================
    // NOTIFICATION BUTTON
    // ======================================================

    if (
        notificationButton &&
        notificationWrapper
    ) {

        if (
            notificationButton.dataset.initialized !==
            "true"
        ) {

            notificationButton.dataset.initialized =
                "true";


            notificationButton.addEventListener(
                "click",
                event => {

                    event.stopPropagation();


                    const isOpen =
                        notificationWrapper.classList.contains(
                            "open"
                        );


                    closeProfileMenu();


                    if (isOpen) {

                        notificationWrapper.classList.remove(
                            "open"
                        );

                    } else {

                        notificationWrapper.classList.add(
                            "open"
                        );

                    }

                }
            );

        }

    }


    // ======================================================
    // MARK ALL READ
    // ======================================================

    if (markAllRead) {

        if (
            markAllRead.dataset.initialized !==
            "true"
        ) {

            markAllRead.dataset.initialized =
                "true";


            markAllRead.addEventListener(
                "click",
                event => {

                    event.stopPropagation();


                    document
                        .querySelectorAll(
                            ".notification-item.unread"
                        )
                        .forEach(
                            item => {

                                item.classList.remove(
                                    "unread"
                                );

                            }
                        );


                    updateNotificationBadge(
                        0
                    );

                }
            );

        }

    }

}


// ==========================================================
// UPDATE NOTIFICATION BADGE
// ==========================================================

function updateNotificationBadge(
    count
) {

    const badge =
        document.getElementById(
            "notificationBadge"
        );

    if (!badge) {

        return;

    }


    const numericCount =
        Number(count) || 0;


    badge.textContent =
        numericCount;


    if (
        numericCount > 0
    ) {

        badge.style.display =
            "flex";

    } else {

        badge.style.display =
            "none";

    }

}


// ==========================================================
// CALCULATE NOTIFICATION COUNT
// ==========================================================

function calculateNotificationCount() {

    const unread =
        document.querySelectorAll(
            ".notification-item.unread"
        );


    updateNotificationBadge(
        unread.length
    );

}


// ==========================================================
// PROFILE DROPDOWN
// ==========================================================

function initProfileDropdown() {

    const profileMenu =
        document.getElementById(
            "profileMenu"
        );

    if (!profileMenu) {

        return;

    }


    if (
        profileMenu.dataset.initialized ===
        "true"
    ) {

        return;

    }


    profileMenu.dataset.initialized =
        "true";


    profileMenu.addEventListener(
        "click",
        event => {

            event.stopPropagation();


            const isActive =
                profileMenu.classList.contains(
                    "active"
                );


            closeNotificationMenu();


            if (isActive) {

                profileMenu.classList.remove(
                    "active"
                );

            } else {

                profileMenu.classList.add(
                    "active"
                );

            }

        }
    );


    document.addEventListener(
        "click",
        closeNavbarMenus
    );

}


// ==========================================================
// CLOSE NOTIFICATION MENU
// ==========================================================

function closeNotificationMenu() {

    const wrapper =
        document.querySelector(
            ".notification-wrapper"
        );


    wrapper?.classList.remove(
        "open"
    );

}


// ==========================================================
// CLOSE PROFILE MENU
// ==========================================================

function closeProfileMenu() {

    const profileMenu =
        document.getElementById(
            "profileMenu"
        );


    profileMenu?.classList.remove(
        "active"
    );

}


// ==========================================================
// CLOSE ALL NAVBAR MENUS
// ==========================================================

function closeNavbarMenus() {

    closeNotificationMenu();

    closeProfileMenu();

}


// ==========================================================
// THEME SYSTEM
// ==========================================================

function initTheme() {

    const themeToggle =
        document.getElementById(
            "themeToggle"
        );


    const savedTheme =
        localStorage.getItem(
            "theme"
        ) || "dark";


    applyTheme(
        savedTheme
    );


    if (!themeToggle) {

        return;

    }


    if (
        themeToggle.dataset.initialized ===
        "true"
    ) {

        return;

    }


    themeToggle.dataset.initialized =
        "true";


    themeToggle.addEventListener(
        "click",
        toggleTheme
    );

}


// ==========================================================
// APPLY THEME
// ==========================================================

function applyTheme(
    theme
) {

    const validTheme =
        theme === "light"
            ? "light"
            : "dark";


    document.body.setAttribute(
        "data-theme",
        validTheme
    );


    localStorage.setItem(
        "theme",
        validTheme
    );


    updateThemeIcon(
        validTheme
    );

}


// ==========================================================
// TOGGLE THEME
// ==========================================================

function toggleTheme() {

    const currentTheme =
        document.body.getAttribute(
            "data-theme"
        ) || "dark";


    const nextTheme =
        currentTheme === "dark"
            ? "light"
            : "dark";


    applyTheme(
        nextTheme
    );

}


// ==========================================================
// UPDATE THEME ICON
// ==========================================================

function updateThemeIcon(
    theme
) {

    const themeToggle =
        document.getElementById(
            "themeToggle"
        );

    if (!themeToggle) {

        return;

    }


    const icon =
        themeToggle.querySelector(
            "i"
        );

    if (!icon) {

        return;

    }


    if (
        theme === "dark"
    ) {

        icon.className =
            "fa-solid fa-sun";

    } else {

        icon.className =
            "fa-solid fa-moon";

    }

}


// ==========================================================
// NAVIGATION
// ==========================================================

function initNavigation() {

    document.addEventListener(
        "click",
        handleNavigationClick
    );

}


// ==========================================================
// NAVIGATION CLICK
// ==========================================================

function handleNavigationClick(
    event
) {

    const link =
        event.target.closest(
            ".menu-link"
        );


    if (!link) {

        return;

    }


    const href =
        link.getAttribute(
            "href"
        );


    if (
        !href ||
        href === "#" ||
        href.startsWith(
            "javascript:"
        )
    ) {

        return;

    }


    closeNavbarMenus();

}


// ==========================================================
// ACTIVE PAGE
// ==========================================================

function updateCurrentPage() {

    const currentPath =
        window.location.pathname;


    let currentPage =
        currentPath
            .split("/")
            .pop()
            .toLowerCase();


    if (!currentPage) {

        currentPage =
            "dashboard.html";

    }


    document
        .querySelectorAll(
            ".menu-link[data-page]"
        )
        .forEach(
            link => {

                link.classList.remove(
                    "active"
                );


                const page =
                    String(
                        link.dataset.page ||
                        ""
                    )
                        .toLowerCase()
                        .replace(
                            ".html",
                            ""
                        );


                const current =
                    currentPage
                        .replace(
                            ".html",
                            ""
                        );


                if (
                    page === current
                ) {

                    link.classList.add(
                        "active"
                    );

                }

            }
        );

}


// ==========================================================
// UPDATE USER INFORMATION
// ==========================================================

function updateUserInformation() {

    const usernameElement =
        document.getElementById(
            "sidebarUsername"
        );

    const roleElement =
        document.getElementById(
            "sidebarRole"
        );


    const storedUsername =
        localStorage.getItem(
            "full_name"
        ) ||
        localStorage.getItem(
            "username"
        );


    const storedRole =
        localStorage.getItem(
            "role"
        );


    if (
        usernameElement &&
        storedUsername
    ) {

        usernameElement.textContent =
            storedUsername;

    }


    if (
        roleElement &&
        storedRole
    ) {

        roleElement.textContent =
            storedRole;

    }

}


// ==========================================================
// SEARCH
// ==========================================================

function initSearch() {

    const searchInput =
        document.getElementById(
            "navbarSearch"
        );


    // ======================================================
    // CTRL + K
    // ======================================================

    document.addEventListener(
        "keydown",
        handleKeyboardShortcuts
    );


    if (!searchInput) {

        return;

    }


    if (
        searchInput.dataset.initialized ===
        "true"
    ) {

        return;

    }


    searchInput.dataset.initialized =
        "true";


    searchInput.addEventListener(
        "keydown",
        handleSearchKeydown
    );

}


// ==========================================================
// KEYBOARD SHORTCUTS
// ==========================================================

function handleKeyboardShortcuts(
    event
) {

    if (
        event.ctrlKey &&
        event.key.toLowerCase() ===
        "k"
    ) {

        event.preventDefault();


        const searchInput =
            document.getElementById(
                "navbarSearch"
            );


        if (searchInput) {

            searchInput.focus();

            searchInput.select();

        }

    }


    // ======================================================
    // ESCAPE
    // ======================================================

    if (
        event.key ===
        "Escape"
    ) {

        closeNavbarMenus();

    }

}


// ==========================================================
// SEARCH ENTER
// ==========================================================

function handleSearchKeydown(
    event
) {

    if (
        event.key !==
        "Enter"
    ) {

        return;

    }


    const query =
        event.target.value
            .trim();


    if (!query) {

        return;

    }


    console.log(
        "Searching:",
        query
    );


    window.dispatchEvent(
        new CustomEvent(
            "navbarSearch",
            {
                detail: {
                    query: query
                }
            }
        )
    );

}


// ==========================================================
// PUBLIC API
// ==========================================================

window.navbar = {

    initialize:
        initializeNavbar,

    updateTime:
        updateTime,

    updateNotificationBadge:
        updateNotificationBadge,

    calculateNotificationCount:
        calculateNotificationCount,

    toggleTheme:
        toggleTheme,

    applyTheme:
        applyTheme,

    updateCurrentPage:
        updateCurrentPage,

    updateUserInformation:
        updateUserInformation,

    closeMenus:
        closeNavbarMenus

};


// ==========================================================
// GLOBAL COMPATIBILITY FUNCTIONS
// ==========================================================

window.updateNavbarTime =
    updateTime;

window.updateNotificationBadge =
    updateNotificationBadge;

window.calculateNotificationCount =
    calculateNotificationCount;

window.toggleTheme =
    toggleTheme;

window.applyTheme =
    applyTheme;


// ==========================================================
// READY
// ==========================================================

console.log(
    "SecureGuard AI Navbar Ready"
);