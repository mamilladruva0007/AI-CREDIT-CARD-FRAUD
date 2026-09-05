"use strict";

// ==========================================================
// SecureGuard AI - Global WebSocket Manager
// ==========================================================

let socket = null;

let reconnectTimer = null;

let heartbeatTimer = null;

let manuallyDisconnected = false;

let reconnectAttempts = 0;


// ==========================================================
// Configuration
// ==========================================================

const WS_CONFIG = {

    reconnectDelay: 3000,

    maxReconnectDelay: 30000,

    heartbeatInterval: 30000

};


// ==========================================================
// Get WebSocket URL
// ==========================================================

function getWebSocketURL() {

    const token = localStorage.getItem(
        "access_token"
    );

    if (!token) {

        return null;

    }

    const protocol =
        window.location.protocol === "https:"
            ? "wss:"
            : "ws:";

    /*
     * Use the same backend host that the frontend
     * is communicating with.
     *
     * Local development:
     * http://127.0.0.1:8000
     *
     * Therefore:
     * ws://127.0.0.1:8000/ws
     */

    const host =
        "127.0.0.1:8000";

    return `${protocol}//${host}/ws?token=${encodeURIComponent(token)}`;

}


// ==========================================================
// Connect WebSocket
// ==========================================================

function connectWebSocket() {

    manuallyDisconnected = false;

    const token = localStorage.getItem(
        "access_token"
    );

    if (!token) {

        console.log(
            "WebSocket: Access token not found."
        );

        return;

    }


    // ======================================================
    // Prevent Duplicate Connections
    // ======================================================

    if (

        socket &&

        (

            socket.readyState ===
            WebSocket.OPEN ||

            socket.readyState ===
            WebSocket.CONNECTING

        )

    ) {

        console.log(
            "WebSocket: Connection already active."
        );

        return;

    }


    // ======================================================
    // Clear Existing Reconnect Timer
    // ======================================================

    if (
        reconnectTimer
    ) {

        clearTimeout(
            reconnectTimer
        );

        reconnectTimer = null;

    }


    const url =
        getWebSocketURL();

    if (!url) {

        return;

    }


    console.log(
        "WebSocket: Connecting..."
    );


    try {

        socket =
            new WebSocket(
                url
            );

    }

    catch (error) {

        console.error(
            "WebSocket connection creation failed:",
            error
        );

        scheduleReconnect();

        return;

    }


    // ======================================================
    // Connected
    // ======================================================

    socket.onopen = () => {

        console.log(
            "WebSocket Connected"
        );

        reconnectAttempts = 0;

        if (
            reconnectTimer
        ) {

            clearTimeout(
                reconnectTimer
            );

            reconnectTimer = null;

        }

        startHeartbeat();

    };


    // ======================================================
    // Receive Message
    // ======================================================

    socket.onmessage = event => {

        // ==================================================
        // Handle Pong
        // ==================================================

        if (
            event.data === "pong"
        ) {

            return;

        }


        // ==================================================
        // Parse JSON
        // ==================================================

        let message;

        try {

            message =
                JSON.parse(
                    event.data
                );

        }

        catch (error) {

            console.warn(
                "WebSocket: Invalid message received.",
                event.data
            );

            return;

        }


        if (
            !message
        ) {

            return;

        }


        console.log(
            "WebSocket Message:",
            message
        );


        // ==================================================
        // Normalize WebSocket Message
        // ==================================================

        /*
         * Backend format:
         *
         * {
         *     "event": "transaction.created",
         *     "data": {...}
         * }
         *
         * Older frontend format:
         *
         * {
         *     "type": "dashboard_update",
         *     ...
         * }
         */

        const eventType =
            message?.event ||
            message?.type ||
            null;

        const eventData =
            message?.data ||
            message;


        console.log(
            "WebSocket Event Type:",
            eventType
        );


        // ==================================================
        // Dashboard Update
        // ==================================================

        if (

            eventType ===
            "dashboard_update" ||

            eventType ===
            "dashboard.updated" ||

            eventType ===
            "transaction.created" ||

            eventType ===
            "transaction.updated" ||

            eventType ===
            "transaction_update" ||

            eventType ===
            "transaction.prediction" ||

            eventType ===
            "fraud.prediction"

        ) {

            console.log(
                "Dashboard refresh triggered by:",
                eventType
            );


            if (
                typeof window.loadDashboard ===
                "function"
            ) {

                window.loadDashboard();

            }

        }


        // ==================================================
        // Fraud Alert
        // ==================================================

        if (

            eventType ===
            "fraud_alert" ||

            eventType ===
            "fraud.alert"

        ) {

            console.log(
                "Fraud alert received:",
                eventData
            );


            if (
                typeof window.showToast ===
                "function"
            ) {

                window.showToast(

                    eventData?.title ||
                    message?.title ||
                    "Fraud Alert",

                    eventData?.message ||
                    message?.message ||
                    "Suspicious transaction detected.",

                    "error"

                );

            }


            if (
                typeof window.loadAlerts ===
                "function"
            ) {

                window.loadAlerts();

            }


            if (
                typeof window.loadDashboardAlerts ===
                "function"
            ) {

                window.loadDashboardAlerts();

            }

        }


        // ==================================================
        // Prediction Update
        // ==================================================

        if (

            eventType ===
            "prediction" ||

            eventType ===
            "prediction.updated" ||

            eventType ===
            "transaction.prediction"

        ) {

            console.log(
                "Prediction update received:",
                eventData
            );


            if (
                typeof window.handlePredictionUpdate ===
                "function"
            ) {

                window.handlePredictionUpdate(
                    message
                );

            }

            else if (
                typeof window.loadPredictions ===
                "function"
            ) {

                window.loadPredictions();

            }

        }


        // ==================================================
        // Profile Update
        // ==================================================

        if (

            eventType ===
            "profile_update" ||

            eventType ===
            "profile.updated"

        ) {

            console.log(
                "Profile update received:",
                eventData
            );


            if (
                typeof window.profileUpdated ===
                "function"
            ) {

                window.profileUpdated(
                    message
                );

            }

        }


        // ==================================================
        // Profile Statistics Update
        // ==================================================

        if (

            eventType ===
            "profile_statistics" ||

            eventType ===
            "profile.statistics"

        ) {

            console.log(
                "Profile statistics update received:",
                eventData
            );


            if (
                typeof window.updateProfileStatistics ===
                "function"
            ) {

                window.updateProfileStatistics(
                    message
                );

            }

        }


        // ==================================================
        // Transaction Update
        // ==================================================

        if (

            eventType ===
            "transaction_update" ||

            eventType ===
            "transaction.updated" ||

            eventType ===
            "transaction.created"

        ) {

            console.log(
                "Transaction update received:",
                eventData
            );


            if (
                typeof window.loadTransactions ===
                "function"
            ) {

                window.loadTransactions();

            }

        }


        // ==================================================
        // Notification Update
        // ==================================================

        if (
            typeof window.loadNotifications ===
            "function"
        ) {

            window.loadNotifications();

        }


        // ==================================================
        // Notification Badge
        // ==================================================

        if (
            typeof window.loadNotificationBadge ===
            "function"
        ) {

            window.loadNotificationBadge();

        }

    };


    // ======================================================
    // Connection Closed
    // ======================================================

    socket.onclose = event => {

        console.log(
            "WebSocket Disconnected.",
            `Code: ${event.code}`
        );


        stopHeartbeat();


        socket = null;


        if (
            manuallyDisconnected
        ) {

            console.log(
                "WebSocket: Manual disconnect."
            );

            return;

        }


        scheduleReconnect();

    };


    // ======================================================
    // Connection Error
    // ======================================================

    socket.onerror = error => {

        console.error(
            "WebSocket Error:",
            error
        );

    };

}


// ==========================================================
// Heartbeat
// ==========================================================

function startHeartbeat() {

    stopHeartbeat();


    heartbeatTimer =
        setInterval(
            () => {

                if (

                    socket &&

                    socket.readyState ===
                    WebSocket.OPEN

                ) {

                    try {

                        socket.send(
                            "ping"
                        );

                    }

                    catch (error) {

                        console.error(
                            "WebSocket heartbeat failed:",
                            error
                        );

                    }

                }

            },

            WS_CONFIG.heartbeatInterval
        );

}


// ==========================================================
// Stop Heartbeat
// ==========================================================

function stopHeartbeat() {

    if (
        heartbeatTimer
    ) {

        clearInterval(
            heartbeatTimer
        );

        heartbeatTimer = null;

    }

}


// ==========================================================
// Reconnect
// ==========================================================

function scheduleReconnect() {

    if (
        manuallyDisconnected
    ) {

        return;

    }


    if (
        reconnectTimer
    ) {

        return;

    }


    reconnectAttempts++;


    const delay =
        Math.min(

            WS_CONFIG.reconnectDelay *
            Math.pow(
                2,
                reconnectAttempts - 1
            ),

            WS_CONFIG.maxReconnectDelay

        );


    console.log(
        `WebSocket: Reconnecting in ${delay / 1000}s...`
    );


    reconnectTimer =
        setTimeout(
            () => {

                reconnectTimer = null;

                connectWebSocket();

            },

            delay
        );

}


// ==========================================================
// Disconnect WebSocket
// ==========================================================

function disconnectWebSocket() {

    manuallyDisconnected = true;


    if (
        reconnectTimer
    ) {

        clearTimeout(
            reconnectTimer
        );

        reconnectTimer = null;

    }


    stopHeartbeat();


    if (
        socket
    ) {

        try {

            socket.close(
                1000,
                "Client disconnected"
            );

        }

        catch (error) {

            console.error(
                "WebSocket close error:",
                error
            );

        }

    }


    socket = null;


    console.log(
        "WebSocket Disconnected Manually."
    );

}


// ==========================================================
// Reconnect Manually
// ==========================================================

function reconnectWebSocket() {

    manuallyDisconnected = true;

    if (
        reconnectTimer
    ) {

        clearTimeout(
            reconnectTimer
        );

        reconnectTimer = null;

    }

    stopHeartbeat();


    if (
        socket
    ) {

        try {

            socket.close(
                1000,
                "Client reconnect"
            );

        }

        catch (error) {

            console.error(
                "WebSocket reconnect close error:",
                error
            );

        }

    }


    socket = null;

    manuallyDisconnected = false;

    reconnectAttempts = 0;

    connectWebSocket();

}


// ==========================================================
// Check Connection Status
// ==========================================================

function isWebSocketConnected() {

    return Boolean(

        socket &&

        socket.readyState ===
        WebSocket.OPEN

    );

}


// ==========================================================
// Get WebSocket
// ==========================================================

function getWebSocket() {

    return socket;

}


// ==========================================================
// Browser Tab Visibility
// ==========================================================

document.addEventListener(
    "visibilitychange",
    () => {

        if (
            document.visibilityState ===
            "visible"
        ) {

            const token =
                localStorage.getItem(
                    "access_token"
                );


            if (

                token &&

                !isWebSocketConnected()

            ) {

                connectWebSocket();

            }

        }

    }
);


// ==========================================================
// Authentication Change
// ==========================================================

window.addEventListener(
    "storage",
    event => {

        if (
            event.key !==
            "access_token"
        ) {

            return;

        }


        if (
            event.newValue
        ) {

            reconnectWebSocket();

        }

        else {

            disconnectWebSocket();

        }

    }
);


// ==========================================================
// Public API
// ==========================================================

window.connectWebSocket =
    connectWebSocket;


window.disconnectWebSocket =
    disconnectWebSocket;


window.reconnectWebSocket =
    reconnectWebSocket;


window.isWebSocketConnected =
    isWebSocketConnected;


window.getWebSocket =
    getWebSocket;


// ==========================================================
// Auto Start
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    () => {

        connectWebSocket();

    }
);


// ==========================================================
// WebSocket Module Ready
// ==========================================================

console.log(
    "SecureGuard AI WebSocket Module Loaded Successfully"
);