"use strict";


// ==========================================================
// AUTH MODULE
// ==========================================================

console.log(
    "AUTH MODULE LOADED"
);


// ==========================================================
// DOM READY
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    () => {

        initializeAuth();

    }
);


// ==========================================================
// AUTH INITIALIZATION
// ==========================================================

function initializeAuth() {

    initLogin();

    initRegister();

    initPasswordToggle();

    loadRememberedUser();

}


// ==========================================================
// LOGIN INITIALIZATION
// ==========================================================

function initLogin() {

    const loginForm =
        document.getElementById(
            "loginForm"
        );

    if (!loginForm) {

        return;

    }


    /*
     * Prevent duplicate submit handlers.
     */

    if (
        loginForm.dataset.authInitialized ===
        "true"
    ) {

        return;

    }


    loginForm.dataset.authInitialized =
        "true";


    loginForm.addEventListener(
        "submit",
        handleLogin
    );

}


// ==========================================================
// LOGIN
// ==========================================================

async function handleLogin(event) {

    event.preventDefault();


    const usernameInput =
        document.getElementById(
            "username"
        );

    const passwordInput =
        document.getElementById(
            "password"
        );

    const rememberMe =
        document.getElementById(
            "rememberMe"
        );


    const username =
        usernameInput
            ?.value
            ?.trim() || "";


    const password =
        passwordInput
            ?.value || "";


    // ======================================================
    // Validation
    // ======================================================

    if (!username) {

        showToast(
            "Error",
            "Username or email is required.",
            "error"
        );

        usernameInput?.focus();

        return;

    }


    if (!password) {

        showToast(
            "Error",
            "Password is required.",
            "error"
        );

        passwordInput?.focus();

        return;

    }


    // ======================================================
    // Loading
    // ======================================================

    showLoader();


    try {

        // ==================================================
        // Login API
        // ==================================================

        const data =
            await apiPost(
                "/api/v1/auth/login",
                {
                    identifier:
                        username,

                    password:
                        password
                }
            );


        console.log(
            "Login response:",
            data
        );


        // ==================================================
        // Validate Response
        // ==================================================

        if (!data) {

            throw new Error(
                "Empty response received from server."
            );

        }


        if (
            !data.access_token
        ) {

            throw new Error(
                "Access token was not returned by the server."
            );

        }


        if (
            !data.user
        ) {

            throw new Error(
                "User information was not returned by the server."
            );

        }


        // ==================================================
        // Save Session
        // ==================================================

        saveSession(data);


        // ==================================================
        // Remember User
        // ==================================================

        if (
            rememberMe &&
            rememberMe.checked
        ) {

            localStorage.setItem(
                "remember_user",
                username
            );

        }

        else {

            localStorage.removeItem(
                "remember_user"
            );

        }


        // ==================================================
        // Verify Token Was Saved
        // ==================================================

        const savedToken =
            localStorage.getItem(
                "access_token"
            );


        if (!savedToken) {

            throw new Error(
                "Login succeeded but the session could not be saved."
            );

        }


        console.log(
            "Authentication successful."
        );

        console.log(
            "Access token saved:",
            true
        );


        // ==================================================
        // Hide Loader
        // ==================================================

        hideLoader();


        // ==================================================
        // Success Message
        // ==================================================

        showToast(
            "Success",
            "Login successful.",
            "success"
        );


        // ==================================================
        // Redirect
        // ==================================================

        setTimeout(
            () => {

                window.location.replace(
                    "dashboard.html"
                );

            },
            800
        );

    }


    catch (error) {

        hideLoader();


        console.error(
            "Login error:",
            error
        );


        showToast(
            "Login Failed",
            error.message ||
                "Unable to login.",
            "error"
        );

    }

}


// ==========================================================
// REGISTER INITIALIZATION
// ==========================================================

function initRegister() {

    const registerForm =
        document.getElementById("registerForm");

    if (!registerForm) {
        console.log("Register form not found.");
        return;
    }

    registerForm.onsubmit = handleRegister;

    registerForm.dataset.authInitialized = "true";

    console.log(
        "Register submit handler attached successfully."
    );
}


// ==========================================================
// REGISTER
// ==========================================================

async function handleRegister(event) {

    event.preventDefault();

    console.log(" REGISTER HANDLER FIRED");

    const form =
        document.getElementById("registerForm");

    if (!form) {
        console.error("Register form not found.");
        return;
    }

    const fullName =
        document.getElementById("full_name");

    const username =
        document.getElementById("username");

    const phoneNumber =
        document.getElementById("phone_number");

    const email =
        document.getElementById("email");

    const password =
        document.getElementById("password");

    const confirmPassword =
        document.getElementById("confirmPassword");

    const acceptTerms =
        document.getElementById("acceptTerms");

    const payload = {
        full_name:
            fullName?.value.trim(),

        username:
            username?.value.trim(),

        phone_number:
            phoneNumber?.value.trim(),

        email:
            email?.value.trim(),

        password:
            password?.value
    };

    console.log(
        "Registration payload:",
        {
            ...payload,
            password: "***"
        }
    );

    if (
        !payload.full_name ||
        !payload.username ||
        !payload.phone_number ||
        !payload.email ||
        !payload.password
    ) {

        showToast(
            "Error",
            "All fields are required.",
            "error"
        );

        return;
    }

    if (
        confirmPassword &&
        payload.password !== confirmPassword.value
    ) {

        showToast(
            "Error",
            "Passwords do not match.",
            "error"
        );

        return;
    }

    if (
        acceptTerms &&
        !acceptTerms.checked
    ) {

        showToast(
            "Error",
            "Please accept the Terms and Conditions.",
            "error"
        );

        return;
    }

    showLoader();

    try {

        console.log(
            "Sending registration request..."
        );

        const data =
            await window.apiPost(
                "/api/v1/auth/register",
                payload
            );

        console.log(
            "Registration response:",
            data
        );

        if (!data) {

            throw new Error(
                "Invalid registration response."
            );

        }

        hideLoader();

        showToast(
            "Success",
            "Account created successfully.",
            "success"
        );

        form.reset();

        setTimeout(
            () => {

                window.location.href =
                    "login.html";

            },
            1000
        );

    }

    catch (error) {

        hideLoader();

        console.error(
            "Registration error:",
            error
        );

        showToast(
            "Registration Failed",
            error.message ||
                "Unable to create account.",
            "error"
        );
    }
}


// ==========================================================
// SAVE SESSION
// ==========================================================

function saveSession(data) {

    if (
        !data ||
        !data.access_token ||
        !data.user
    ) {

        throw new Error(
            "Invalid authentication response."
        );

    }


    // ======================================================
    // Remove Old Authentication Data
    // ======================================================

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

    localStorage.removeItem(
        "role"
    );


    // ======================================================
    // Access Token
    // ======================================================

    localStorage.setItem(
        "access_token",
        String(
            data.access_token
        )
    );


    // ======================================================
    // Refresh Token
    // ======================================================

    if (
        data.refresh_token
    ) {

        localStorage.setItem(
            "refresh_token",
            String(
                data.refresh_token
            )
        );

    }


    // ======================================================
    // User ID
    // ======================================================

    if (
        data.user.id !== undefined &&
        data.user.id !== null
    ) {

        localStorage.setItem(
            "user_id",
            String(
                data.user.id
            )
        );

    }


    // ======================================================
    // Username
    // ======================================================

    if (
        data.user.username !== undefined
    ) {

        localStorage.setItem(
            "username",
            String(
                data.user.username
            )
        );

    }


    // ======================================================
    // Full Name
    // ======================================================

    if (
        data.user.full_name !== undefined
    ) {

        localStorage.setItem(
            "full_name",
            String(
                data.user.full_name
            )
        );

    }


    // ======================================================
    // Email
    // ======================================================

    if (
        data.user.email !== undefined
    ) {

        localStorage.setItem(
            "email",
            String(
                data.user.email
            )
        );

    }


    // ======================================================
    // Active Status
    // ======================================================

    if (
        data.user.is_active !== undefined
    ) {

        localStorage.setItem(
            "is_active",
            String(
                data.user.is_active
            )
        );

    }


    // ======================================================
    // Verification Status
    // ======================================================

    if (
        data.user.is_verified !== undefined
    ) {

        localStorage.setItem(
            "is_verified",
            String(
                data.user.is_verified
            )
        );

    }


    // ======================================================
    // Role
    // ======================================================

    if (
        data.user.role !== undefined
    ) {

        localStorage.setItem(
            "role",
            String(
                data.user.role
            )
        );

    }


    console.log(
        "Session saved successfully."
    );

}


// ==========================================================
// LOAD REMEMBERED USER
// ==========================================================

function loadRememberedUser() {

    const usernameInput =
        document.getElementById(
            "username"
        );

    const rememberMe =
        document.getElementById(
            "rememberMe"
        );


    if (
        !usernameInput ||
        !rememberMe
    ) {

        return;

    }


    const rememberedUser =
        localStorage.getItem(
            "remember_user"
        );


    if (!rememberedUser) {

        return;

    }


    usernameInput.value =
        rememberedUser;

    rememberMe.checked =
        true;

}


// ==========================================================
// LOGOUT
// ==========================================================

function logout() {

    // ======================================================
    // Authentication
    // ======================================================

    localStorage.removeItem(
        "access_token"
    );

    localStorage.removeItem(
        "refresh_token"
    );


    // ======================================================
    // User Information
    // ======================================================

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

    localStorage.removeItem(
        "role"
    );


    // ======================================================
    // Session Storage
    // ======================================================

    sessionStorage.clear();


    // ======================================================
    // Redirect
    // ======================================================

    window.location.replace(
        "login.html"
    );

}


// ==========================================================
// REQUIRE AUTH
// ==========================================================

function requireAuth() {

    const token =
        localStorage.getItem(
            "access_token"
        );


    if (!token) {

        window.location.replace(
            "login.html"
        );

        return false;

    }


    return true;

}


// ==========================================================
// LOGIN STATUS
// ==========================================================

function isLoggedIn() {

    return Boolean(
        localStorage.getItem(
            "access_token"
        )
    );

}


// ==========================================================
// CURRENT USER
// ==========================================================

function getCurrentUser() {

    return {

        id:
            localStorage.getItem(
                "user_id"
            ),

        username:
            localStorage.getItem(
                "username"
            ),

        full_name:
            localStorage.getItem(
                "full_name"
            ),

        email:
            localStorage.getItem(
                "email"
            ),

        is_active:
            localStorage.getItem(
                "is_active"
            ) === "true",

        is_verified:
            localStorage.getItem(
                "is_verified"
            ) === "true",

        role:
            localStorage.getItem(
                "role"
            )

    };

}


// ==========================================================
// PASSWORD TOGGLE
// ==========================================================

function initPasswordToggle() {

    const passwordInput =
        document.getElementById(
            "password"
        );

    const togglePassword =
        document.getElementById(
            "togglePassword"
        );


    if (
        !passwordInput ||
        !togglePassword
    ) {

        return;

    }


    if (
        togglePassword.dataset.initialized ===
        "true"
    ) {

        return;

    }


    togglePassword.dataset.initialized =
        "true";


    togglePassword.addEventListener(
        "click",
        () => {

            const hidden =
                passwordInput.type ===
                "password";


            passwordInput.type =
                hidden
                    ? "text"
                    : "password";


            const icon =
                togglePassword.querySelector(
                    "i"
                );


            if (icon) {

                icon.className =
                    hidden
                        ? "fa-solid fa-eye-slash"
                        : "fa-solid fa-eye";

            }

        }
    );

}


// ==========================================================
// AUTO REDIRECT
// ==========================================================

(function autoRedirect() {

    const token =
        localStorage.getItem(
            "access_token"
        );


    const page =
        window.location.pathname
            .split("/")
            .pop()
            .toLowerCase();


    if (
        token &&
        (
            page === "login.html" ||
            page === ""
        )
    ) {

        window.location.replace(
            "dashboard.html"
        );

    }

})();


// ==========================================================
// GLOBAL AUTH OBJECT
// ==========================================================

window.auth = {

    requireAuth:
        requireAuth,

    isLoggedIn:
        isLoggedIn,

    getCurrentUser:
        getCurrentUser,

    logout:
        logout

};


window.logout =
    logout;


window.saveSession =
    saveSession;


window.handleLogin =
    handleLogin;


window.handleRegister =
    handleRegister;


// ==========================================================
// AUTH READY
// ==========================================================

console.log(
    "AUTH MODULE READY"
);