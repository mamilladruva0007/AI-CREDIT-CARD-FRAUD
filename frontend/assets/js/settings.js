"use strict";

// ==========================================================
// SecureGuard AI - Settings Module
// ==========================================================


// ==========================================================
// Load Sidebar
// ==========================================================

function initializeSettingsSidebar() {

    if (
        typeof loadComponent === "function"
    ) {

        loadComponent(
            "sidebarContainer",
            "../components/sidebar.html"
        );

    }

}


// ==========================================================
// Storage Key
// ==========================================================

const SETTINGS_KEY = "settings";


// ==========================================================
// Default Settings
// ==========================================================

const DEFAULT_SETTINGS = {

    darkMode: true,

    email: true,

    fraud: true,

    language: "English",

    aiRecommendations: true

};


// ==========================================================
// Initialization State
// ==========================================================

let settingsInitialized = false;


// ==========================================================
// Initialize
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    initializeSettings
);


// ==========================================================
// Initialize Settings
// ==========================================================

function initializeSettings() {

    if (
        settingsInitialized
    ) {

        return;

    }

    settingsInitialized = true;


    initializeSettingsSidebar();

    loadSettings();

    registerEvents();


    console.log(
        "SecureGuard AI Settings Initialized"
    );

}


// ==========================================================
// Register Events
// ==========================================================

function registerEvents() {

    const saveButton =
        document.getElementById(
            "saveSettings"
        );


    const darkMode =
        document.getElementById(
            "darkMode"
        );


    const logoutButton =
        document.getElementById(
            "logoutBtn"
        );


    const changePasswordButton =
        document.getElementById(
            "changePassword"
        );


    // ======================================================
    // Save Settings
    // ======================================================

    if (
        saveButton &&
        saveButton.dataset.initialized !== "true"
    ) {

        saveButton.dataset.initialized =
            "true";


        saveButton.addEventListener(
            "click",
            saveSettings
        );

    }


    // ======================================================
    // Dark Mode
    // ======================================================

    if (
        darkMode &&
        darkMode.dataset.initialized !== "true"
    ) {

        darkMode.dataset.initialized =
            "true";


        darkMode.addEventListener(
            "change",
            toggleTheme
        );

    }


    // ======================================================
    // Logout
    // ======================================================

    if (
        logoutButton &&
        logoutButton.dataset.initialized !== "true"
    ) {

        logoutButton.dataset.initialized =
            "true";


        logoutButton.addEventListener(
            "click",
            logout
        );

    }


    // ======================================================
    // Change Password
    // ======================================================

    if (
        changePasswordButton &&
        changePasswordButton.dataset.initialized !== "true"
    ) {

        changePasswordButton.dataset.initialized =
            "true";


        changePasswordButton.addEventListener(
            "click",
            changePassword
        );

    }

}


// ==========================================================
// Save Settings
// ==========================================================

function saveSettings() {

    const darkMode =
        document.getElementById(
            "darkMode"
        );


    const emailNotification =
        document.getElementById(
            "emailNotification"
        );


    const fraudNotification =
        document.getElementById(
            "fraudNotification"
        );


    const language =
        document.getElementById(
            "language"
        );


    const aiRecommendations =
        document.getElementById(
            "aiRecommendations"
        );


    const settings = {

        darkMode:
            darkMode
                ? darkMode.checked
                : DEFAULT_SETTINGS.darkMode,


        email:
            emailNotification
                ? emailNotification.checked
                : DEFAULT_SETTINGS.email,


        fraud:
            fraudNotification
                ? fraudNotification.checked
                : DEFAULT_SETTINGS.fraud,


        language:
            language?.value ||
            DEFAULT_SETTINGS.language,


        aiRecommendations:
            aiRecommendations
                ? aiRecommendations.checked
                : DEFAULT_SETTINGS.aiRecommendations

    };


    try {

        localStorage.setItem(

            SETTINGS_KEY,

            JSON.stringify(
                settings
            )

        );


        applyTheme(
            settings.darkMode
        );


        showToast(

            "Success",

            "Settings saved successfully.",

            "success"

        );

    }

    catch (error) {

        console.error(
            "Settings Save Error:",
            error
        );


        showToast(

            "Error",

            "Unable to save settings.",

            "error"

        );

    }

}


// ==========================================================
// Load Settings
// ==========================================================

function loadSettings() {

    let savedSettings = null;


    try {

        const storedSettings =
            localStorage.getItem(
                SETTINGS_KEY
            );


        if (
            storedSettings
        ) {

            savedSettings =
                JSON.parse(
                    storedSettings
                );

        }

    }

    catch (error) {

        console.warn(
            "Invalid settings data. Using defaults.",
            error
        );


        localStorage.removeItem(
            SETTINGS_KEY
        );

    }


    const settings = {

        ...DEFAULT_SETTINGS,

        ...(savedSettings || {})

    };


    // ======================================================
    // Dark Mode
    // ======================================================

    const darkMode =
        document.getElementById(
            "darkMode"
        );


    if (
        darkMode
    ) {

        darkMode.checked =
            Boolean(
                settings.darkMode
            );

    }


    // ======================================================
    // Email Notifications
    // ======================================================

    const emailNotification =
        document.getElementById(
            "emailNotification"
        );


    if (
        emailNotification
    ) {

        emailNotification.checked =
            Boolean(
                settings.email
            );

    }


    // ======================================================
    // Fraud Notifications
    // ======================================================

    const fraudNotification =
        document.getElementById(
            "fraudNotification"
        );


    if (
        fraudNotification
    ) {

        fraudNotification.checked =
            Boolean(
                settings.fraud
            );

    }


    // ======================================================
    // Language
    // ======================================================

    const language =
        document.getElementById(
            "language"
        );


    if (
        language
    ) {

        language.value =
            settings.language ||
            DEFAULT_SETTINGS.language;

    }


    // ======================================================
    // AI Recommendations
    // ======================================================

    const aiRecommendations =
        document.getElementById(
            "aiRecommendations"
        );


    if (
        aiRecommendations
    ) {

        aiRecommendations.checked =
            Boolean(
                settings.aiRecommendations
            );

    }


    // ======================================================
    // Apply Theme
    // ======================================================

    applyTheme(
        Boolean(
            settings.darkMode
        )
    );

}


// ==========================================================
// Theme
// ==========================================================

function toggleTheme() {

    const darkMode =
        document.getElementById(
            "darkMode"
        );


    if (
        !darkMode
    ) {

        return;

    }


    const enabled =
        darkMode.checked;


    applyTheme(
        enabled
    );

}


// ==========================================================
// Apply Theme
// ==========================================================

function applyTheme(
    darkModeEnabled
) {

    document.body.classList.toggle(

        "light-theme",

        !darkModeEnabled

    );


    document.body.setAttribute(

        "data-theme",

        darkModeEnabled
            ? "dark"
            : "light"

    );


    // ======================================================
    // Keep Global Theme Storage Compatible
    // ======================================================

    localStorage.setItem(

        "theme",

        darkModeEnabled
            ? "dark"
            : "light"

    );


    // ======================================================
    // Update Theme Icon If Available
    // ======================================================

    const themeToggle =
        document.getElementById(
            "themeToggle"
        );


    const icon =
        themeToggle?.querySelector(
            "i"
        );


    if (
        icon
    ) {

        icon.className =
            darkModeEnabled
                ? "fa-solid fa-sun"
                : "fa-solid fa-moon";

    }

}


// ==========================================================
// Change Password
// ==========================================================

async function changePassword() {

    showToast(

        "Info",

        "Password settings will be available soon.",

        "info"

    );

}


// ==========================================================
// Logout
// ==========================================================

function logout() {

    const confirmLogout =
        window.confirm(

            "Are you sure you want to logout?"

        );


    if (
        !confirmLogout
    ) {

        return;

    }


    // ======================================================
    // Remove Authentication Data
    // ======================================================

    localStorage.removeItem(
        "access_token"
    );


    localStorage.removeItem(
        "refresh_token"
    );


    localStorage.removeItem(
        "user"
    );


    localStorage.removeItem(
        "user_id"
    );


    localStorage.removeItem(
        "username"
    );


    localStorage.removeItem(
        "full_name"
    );


    localStorage.removeItem(
        "email"
    );


    localStorage.removeItem(
        "is_active"
    );


    localStorage.removeItem(
        "is_verified"
    );


    sessionStorage.clear();


    // ======================================================
    // Redirect
    // ======================================================

    window.location.replace(
        "login.html"
    );

}


// ==========================================================
// Public Functions
// ==========================================================

window.loadSettings =
    loadSettings;


window.saveSettings =
    saveSettings;


window.toggleTheme =
    toggleTheme;


window.changePassword =
    changePassword;


window.logout =
    logout;


// ==========================================================
// Settings Ready
// ==========================================================

console.log(
    "SecureGuard Settings Loaded Successfully"
);