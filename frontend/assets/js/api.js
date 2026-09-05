"use strict";

// ==========================================================
// SecureGuard AI API Module
// ==========================================================

(function () {

    // ======================================================
    // Prevent Duplicate Initialization
    // ======================================================

    if (window.SecureGuardAPI) {

        console.log(
            "API MODULE ALREADY INITIALIZED"
        );

        return;
    }


    // ======================================================
    // API Configuration
    // ======================================================

    const BASE_URL =
        "http://127.0.0.1:8000/api/v1";


    // ======================================================
    // Access Token
    // ======================================================

    function getAccessToken() {

        return localStorage.getItem(
            "access_token"
        );

    }


    // ======================================================
    // Default Headers
    // ======================================================

    function getHeaders() {

        const headers = {
            "Content-Type": "application/json"
        };

        const token =
            getAccessToken();

        if (token) {

            headers.Authorization =
                `Bearer ${token}`;

        }

        return headers;

    }


    // ======================================================
    // Clear Authentication
    // ======================================================

    function clearAuthentication() {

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

    }


    // ======================================================
    // Check Public Page
    // ======================================================

    function isPublicPage() {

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

        return publicPages.includes(
            currentPage
        );

    }


    // ======================================================
    // Handle API Response
    // ======================================================

    async function handleResponse(
        response
    ) {

        const contentType =
            response.headers.get(
                "content-type"
            ) || "";

        let data = null;


        // ==================================================
        // Parse Response
        // ==================================================

        try {

            if (
                contentType.includes(
                    "application/json"
                )
            ) {

                data =
                    await response.json();

            } else {

                data =
                    await response.text();

            }

        } catch (error) {

            console.error(
                "Response parsing error:",
                error
            );

            data = null;

        }


        // ==================================================
        // Unauthorized
        // ==================================================

        if (
            response.status === 401
        ) {

            let message =
                "Authentication failed.";

            if (
                data &&
                typeof data === "object"
            ) {

                if (
                    typeof data.detail ===
                    "string"
                ) {

                    message =
                        data.detail;

                } else if (
                    typeof data.message ===
                    "string"
                ) {

                    message =
                        data.message;

                }

            }


            if (
                !isPublicPage()
            ) {

                clearAuthentication();

                window.location.replace(
                    "login.html"
                );

            }


            throw new Error(
                message
            );

        }


        // ==================================================
        // Other API Errors
        // ==================================================

        if (
            !response.ok
        ) {

            let message =
                "Request failed.";

            if (
                data &&
                typeof data === "object"
            ) {

                // ------------------------------------------
                // FastAPI detail string
                // ------------------------------------------

                if (
                    typeof data.detail ===
                    "string"
                ) {

                    message =
                        data.detail;

                }

                // ------------------------------------------
                // Generic message
                // ------------------------------------------

                else if (
                    typeof data.message ===
                    "string"
                ) {

                    message =
                        data.message;

                }

                // ------------------------------------------
                // FastAPI validation errors
                // ------------------------------------------

                else if (
                    Array.isArray(
                        data.detail
                    )
                ) {

                    message =
                        data.detail
                            .map(
                                item => {

                                    if (
                                        item &&
                                        typeof item.msg ===
                                        "string"
                                    ) {

                                        return item.msg;

                                    }

                                    if (
                                        item &&
                                        typeof item.message ===
                                        "string"
                                    ) {

                                        return item.message;

                                    }

                                    return "Validation error";

                                }
                            )
                            .join(", ");

                }

            } else if (
                data
            ) {

                message =
                    String(data);

            }


            throw new Error(
                message
            );

        }


        // ==================================================
        // Successful Response
        // ==================================================

        return data;

    }


    // ======================================================
    // API Request
    // ======================================================

    async function apiRequest(
        endpoint,
        method = "GET",
        body = null
    ) {

        if (
            !endpoint
        ) {

            throw new Error(
                "API endpoint is required."
            );

        }


        // ==================================================
        // Normalize Endpoint
        // ==================================================

        let normalizedEndpoint =
            endpoint;


        if (
            !normalizedEndpoint.startsWith("/")
        ) {

            normalizedEndpoint =
                "/" +
                normalizedEndpoint;

        }


        // ==================================================
        // Prevent Duplicate /api/v1
        // ==================================================

        if (
            normalizedEndpoint ===
            "/api/v1"
        ) {

            normalizedEndpoint =
                "";

        } else if (
            normalizedEndpoint.startsWith(
                "/api/v1/"
            )
        ) {

            normalizedEndpoint =
                normalizedEndpoint.substring(
                    "/api/v1".length
                );

        }


        // ==================================================
        // Normalize HTTP Method
        // ==================================================

        const requestMethod =
            String(
                method || "GET"
            ).toUpperCase();


        // ==================================================
        // Request Options
        // ==================================================

        const options = {

            method:
                requestMethod,

            headers:
                getHeaders(),

            credentials:
                "include"

        };


        // ==================================================
        // Request Body
        // ==================================================

        if (
            body !== null &&
            requestMethod !== "GET" &&
            requestMethod !== "HEAD"
        ) {

            options.body =
                JSON.stringify(
                    body
                );

        }


        // ==================================================
        // Send Request
        // ==================================================

        try {

            const response =
                await fetch(
                    `${BASE_URL}${normalizedEndpoint}`,
                    options
                );

            return await handleResponse(
                response
            );

        } catch (error) {

            console.error(
                "API Error:",
                error
            );


            if (
                error instanceof TypeError
            ) {

                throw new Error(
                    "Unable to connect to the backend server. " +
                    "Please make sure FastAPI is running on " +
                    "http://127.0.0.1:8000."
                );

            }


            throw error;

        }

    }


    // ======================================================
    // GET
    // ======================================================

    async function apiGet(
        endpoint
    ) {

        return await apiRequest(
            endpoint,
            "GET"
        );

    }


    // ======================================================
    // POST
    // ======================================================

    async function apiPost(
        endpoint,
        data = {}
    ) {

        return await apiRequest(
            endpoint,
            "POST",
            data
        );

    }


    // ======================================================
    // PUT
    // ======================================================

    async function apiPut(
        endpoint,
        data = {}
    ) {

        return await apiRequest(
            endpoint,
            "PUT",
            data
        );

    }


    // ======================================================
    // PATCH
    // ======================================================

    async function apiPatch(
        endpoint,
        data = {}
    ) {

        return await apiRequest(
            endpoint,
            "PATCH",
            data
        );

    }


    // ======================================================
    // DELETE
    // ======================================================

    async function apiDelete(
        endpoint
    ) {

        return await apiRequest(
            endpoint,
            "DELETE"
        );

    }


    // ======================================================
    // Global API Object
    // ======================================================

    window.SecureGuardAPI = {

        API_URL:
            BASE_URL,

        getAccessToken:
            getAccessToken,

        getHeaders:
            getHeaders,

        clearAuthentication:
            clearAuthentication,

        handleResponse:
            handleResponse,

        apiRequest:
            apiRequest,

        apiGet:
            apiGet,

        apiPost:
            apiPost,

        apiPut:
            apiPut,

        apiPatch:
            apiPatch,

        apiDelete:
            apiDelete

    };


    // ======================================================
    // Backward Compatibility
    // ======================================================

    window.API_URL =
        BASE_URL;

    window.getAccessToken =
        getAccessToken;

    window.getHeaders =
        getHeaders;

    window.clearAuthentication =
        clearAuthentication;

    window.handleResponse =
        handleResponse;

    window.apiRequest =
        apiRequest;

    window.apiGet =
        apiGet;

    window.apiPost =
        apiPost;

    window.apiPut =
        apiPut;

    window.apiPatch =
        apiPatch;

    window.apiDelete =
        apiDelete;


    // ======================================================
    // API Module Ready
    // ======================================================

    console.log(
        "API MODULE READY"
    );

    console.log(
        "API BASE URL:",
        BASE_URL
    );

    console.log(
        "apiGet:",
        typeof window.apiGet
    );

    console.log(
        "apiPost:",
        typeof window.apiPost
    );

    console.log(
        "apiPatch:",
        typeof window.apiPatch
    );

})();