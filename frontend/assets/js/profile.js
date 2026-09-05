"use strict";

// ==========================================================
// SecureGuard AI - Profile Module
// ==========================================================


// ==========================================================
// Global Variables
// ==========================================================

let profile = {};

let profileInitialized = false;


// ==========================================================
// Initialize Profile
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    initializeProfile
);


// ==========================================================
// Main Initialization
// ==========================================================

async function initializeProfile() {

    if (
        profileInitialized
    ) {

        return;

    }


    profileInitialized = true;


    initializeProfileSidebar();


    registerProfileEvents();


    await loadProfile();


    console.log(
        "SecureGuard AI Profile Module Initialized"
    );

}


// ==========================================================
// Load Sidebar
// ==========================================================

function initializeProfileSidebar() {

    if (
        typeof loadComponent ===
        "function"
    ) {

        loadComponent(
            "sidebarContainer",
            "../components/sidebar.html"
        );

    }

}


// ==========================================================
// Load Profile
// ==========================================================

async function loadProfile() {

    if (
        typeof showLoader ===
        "function"
    ) {

        showLoader();

    }


    try {

        const response =
            await apiGet(
                "/profile"
            );


        if (
            response &&
            typeof response ===
            "object"
        ) {

            profile =
                response;

        }

        else {

            profile = {};

        }


        renderProfile();


        console.log(
            "Profile Loaded:",
            profile
        );

    }

    catch (error) {

        console.error(
            "Profile Error:",
            error
        );


        renderProfileError();


        if (
            typeof showToast ===
            "function"
        ) {

            showToast(
                "Error",
                error?.message ||
                "Unable to load profile.",
                "error"
            );

        }

    }

    finally {

        if (
            typeof hideLoader ===
            "function"
        ) {

            hideLoader();

        }

    }

}


// ==========================================================
// Render Profile
// ==========================================================

function renderProfile() {

    const fullName =
        profile.full_name ??
        profile.fullName ??
        profile.name ??
        "Unknown User";


    const username =
        profile.username ??
        profile.user_name ??
        "";


    const email =
        profile.email ??
        "-";


    const role =
        profile.role ??
        profile.user_role ??
        "User";


    const memberSince =
        getDateValue(
            profile
        );


    const accountStatus =
        getAccountStatus(
            profile
        );


    // ------------------------------------------------------
    // Main Profile Card
    // ------------------------------------------------------

    setElementText(
        "fullName",
        fullName
    );


    setElementText(
        "username",
        username
            ? `@${username}`
            : "@username"
    );


    setElementText(
        "email",
        email
    );


    // ------------------------------------------------------
    // Account Information
    // ------------------------------------------------------

    setElementText(
        "accountFullName",
        fullName
    );


    setElementText(
        "accountUsername",
        username
            ? `@${username}`
            : "-"
    );


    setElementText(
        "accountEmail",
        email
    );


    setElementText(
        "accountRole",
        role
    );


    setElementText(
        "memberSince",
        formatDate(
            memberSince
        )
    );


    setElementText(
        "accountStatus",
        accountStatus
    );

}


// ==========================================================
// Get Account Status
// ==========================================================

function getAccountStatus(
    user
) {

    if (
        !user ||
        typeof user !== "object"
    ) {

        return "Active";

    }


    if (
        user.is_active === false
    ) {

        return "Inactive";

    }


    if (
        user.active === false
    ) {

        return "Inactive";

    }


    if (
        typeof user.status ===
        "string" &&
        user.status.trim() !== ""
    ) {

        return user.status;

    }


    return "Active";

}


// ==========================================================
// Get Profile Date
// ==========================================================

function getDateValue(
    object
) {

    if (
        !object ||
        typeof object !== "object"
    ) {

        return null;

    }


    const possibleDates = [

        object.created_at,

        object.createdAt,

        object.member_since,

        object.memberSince,

        object.joined_at,

        object.joinedAt,

        object.registration_date,

        object.registrationDate,

        object.date_joined,

        object.dateJoined

    ];


    for (
        const value of possibleDates
    ) {

        if (
            value !== null &&
            value !== undefined &&
            String(
                value
            ).trim() !== ""
        ) {

            return value;

        }

    }


    return null;

}


// ==========================================================
// Format Date
// ==========================================================

function formatDate(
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


    return parsedDate.toLocaleDateString(
        "en-IN",
        {

            day:
                "2-digit",

            month:
                "2-digit",

            year:
                "numeric"

        }
    );

}


// ==========================================================
// Render Profile Error
// ==========================================================

function renderProfileError() {

    setElementText(
        "fullName",
        "Unable to load profile"
    );


    setElementText(
        "username",
        "@username"
    );


    setElementText(
        "email",
        "-"
    );


    setElementText(
        "accountFullName",
        "-"
    );


    setElementText(
        "accountUsername",
        "-"
    );


    setElementText(
        "accountEmail",
        "-"
    );


    setElementText(
        "accountRole",
        "-"
    );


    setElementText(
        "memberSince",
        "-"
    );


    setElementText(
        "accountStatus",
        "-"
    );

}


// ==========================================================
// Edit Profile
// ==========================================================

async function editProfile() {

    if (
        typeof showToast ===
        "function"
    ) {

        showToast(
            "Coming Soon",
            "Edit Profile will be available soon.",
            "info"
        );

    }

}


// ==========================================================
// Change Password
// ==========================================================

async function changePassword() {

    const currentPassword =
        window.prompt(
            "Enter Current Password"
        );


    if (
        !currentPassword
    ) {

        return;

    }


    const newPassword =
        window.prompt(
            "Enter New Password"
        );


    if (
        !newPassword
    ) {

        return;

    }


    if (
        newPassword.length < 8
    ) {

        if (
            typeof showToast ===
            "function"
        ) {

            showToast(
                "Error",
                "New password must contain at least 8 characters.",
                "error"
            );

        }

        return;

    }


    const confirmPassword =
        window.prompt(
            "Confirm New Password"
        );


    if (
        !confirmPassword
    ) {

        return;

    }


    if (
        newPassword !==
        confirmPassword
    ) {

        if (
            typeof showToast ===
            "function"
        ) {

            showToast(
                "Error",
                "New passwords do not match.",
                "error"
            );

        }

        return;

    }


    try {

        if (
            typeof showLoader ===
            "function"
        ) {

            showLoader();

        }


        await apiPut(
            "/profile/change-password",
            {

                current_password:
                    currentPassword,

                new_password:
                    newPassword

            }
        );


        if (
            typeof showToast ===
            "function"
        ) {

            showToast(
                "Success",
                "Password changed successfully.",
                "success"
            );

        }

    }

    catch (error) {

        console.error(
            "Change Password Error:",
            error
        );


        if (
            typeof showToast ===
            "function"
        ) {

            showToast(
                "Error",
                error?.message ||
                "Unable to change password.",
                "error"
            );

        }

    }

    finally {

        if (
            typeof hideLoader ===
            "function"
        ) {

            hideLoader();

        }

    }

}


// ==========================================================
// Logout
// ==========================================================

function logout() {

    if (
        window.auth &&
        typeof window.auth.logout ===
        "function"
    ) {

        window.auth.logout();

        return;

    }


    localStorage.removeItem(
        "access_token"
    );


    localStorage.removeItem(
        "refresh_token"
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


    window.location.href =
        "login.html";

}


// ==========================================================
// Register Events
// ==========================================================

function registerProfileEvents() {

    const editProfileButton =
        document.getElementById(
            "editProfileBtn"
        );


    const changePasswordButton =
        document.getElementById(
            "changePasswordBtn"
        );


    const logoutButton =
        document.getElementById(
            "logoutBtn"
        );


    if (
        editProfileButton &&
        editProfileButton.dataset.initialized !==
        "true"
    ) {

        editProfileButton.dataset.initialized =
            "true";


        editProfileButton.addEventListener(
            "click",
            editProfile
        );

    }


    if (
        changePasswordButton &&
        changePasswordButton.dataset.initialized !==
        "true"
    ) {

        changePasswordButton.dataset.initialized =
            "true";


        changePasswordButton.addEventListener(
            "click",
            changePassword
        );

    }


    if (
        logoutButton &&
        logoutButton.dataset.initialized !==
        "true"
    ) {

        logoutButton.dataset.initialized =
            "true";


        logoutButton.addEventListener(
            "click",
            logout
        );

    }

}


// ==========================================================
// Refresh Profile
// ==========================================================

async function refreshProfile() {

    await loadProfile();

}


// ==========================================================
// Utility - Set Element Text
// ==========================================================

function setElementText(
    id,
    value
) {

    const element =
        document.getElementById(
            id
        );


    if (!element) {

        return;

    }


    element.textContent =
        value;

}


// ==========================================================
// Export Functions
// ==========================================================

window.loadProfile =
    loadProfile;


window.refreshProfile =
    refreshProfile;


window.editProfile =
    editProfile;


window.changePassword =
    changePassword;


window.logout =
    logout;


window.renderProfile =
    renderProfile;


// ==========================================================
// Module Ready
// ==========================================================

console.log(
    "===================================================="
);


console.log(
    "SecureGuard AI Profile Module Loaded"
);


console.log(
    "Profile contains user details only."
);


console.log(
    "Transactions excluded."
);


console.log(
    "Predictions excluded."
);


console.log(
    "Fraud statistics excluded."
);


console.log(
    "Risk statistics excluded."
);


console.log(
    "===================================================="
);