"use strict";

// ==========================================================
// SecureGuard AI - Fraud Alerts Page
// ==========================================================

loadComponent(
    "sidebar",
    "../components/sidebar.html"
);

let alerts = [];
let filtered = [];

let searchKeyword = "";
let severityValue = "";

let refreshTimer = null;


// ==========================================================
// Load Alerts
// ==========================================================

async function loadAlerts() {

    try {

        const response = await apiGet(
            "/api/v1/dashboard/alerts"
        );

        alerts = Array.isArray(response)
            ? response
            : [];

        applyFilters();

        await updateUnresolvedCount();

    } catch (error) {

        console.error(
            "Failed to load alerts:",
            error
        );

        alerts = [];
        filtered = [];

        renderError(
            error.message ||
            "Failed to load alerts."
        );

    }

}


// ==========================================================
// Apply Filters
// ==========================================================

function applyFilters() {

    filtered = alerts.filter(
        alert => {

            const title =
                String(
                    alert?.title ?? ""
                ).toLowerCase();

            const severity =
                String(
                    alert?.severity ?? ""
                ).toUpperCase();

            const matchesSearch =
                !searchKeyword ||
                title.includes(
                    searchKeyword
                );

            const matchesSeverity =
                !severityValue ||
                severity === severityValue;

            return (
                matchesSearch &&
                matchesSeverity
            );

        }
    );

    render();

}


// ==========================================================
// Render Alerts
// ==========================================================

function render() {

    const tbody =
        document.getElementById(
            "alertTable"
        );

    if (!tbody) {
        return;
    }

    if (!filtered.length) {

        tbody.innerHTML = `
            <tr>
                <td
                    colspan="6"
                    class="text-center"
                >
                    No alerts found
                </td>
            </tr>
        `;

        return;
    }

    tbody.innerHTML =
        filtered
            .map(
                alert => {

                    const id =
                        alert?.id ?? "-";

                    const title =
                        alert?.title ??
                        "Fraud Alert";

                    const severity =
                        String(
                            alert?.severity ??
                            "UNKNOWN"
                        ).toUpperCase();

                    const riskScore =
                        Number(
                            alert?.risk_score ?? 0
                        );

                    const resolved =
                        alert?.resolved === true;

                    const createdAt =
                        alert?.created_at
                            ? formatDate(
                                alert.created_at
                            )
                            : "-";

                    const severityClass =
                        severity
                            .toLowerCase()
                            .replace(
                                /\s+/g,
                                "-"
                            );

                    return `
                        <tr>

                            <td>
                                ${escapeHTML(id)}
                            </td>

                            <td>
                                ${escapeHTML(title)}
                            </td>

                            <td>
                                <span
                                    class="badge ${escapeHTML(
                                        severityClass
                                    )}"
                                >
                                    ${escapeHTML(
                                        severity
                                    )}
                                </span>
                            </td>

                            <td>
                                ${riskScore.toFixed(2)}%
                            </td>

                            <td>

                                ${
                                    resolved
                                        ? `
                                            <span class="alert-status resolved">
                                                Resolved
                                            </span>
                                        `
                                        : `
                                            <button
                                                type="button"
                                                class="btn btn-primary resolve-alert-btn"
                                                data-alert-id="${escapeHTML(id)}"
                                            >
                                                Resolve
                                            </button>
                                        `
                                }

                            </td>

                            <td>
                                ${escapeHTML(
                                    createdAt
                                )}
                            </td>

                        </tr>
                    `;

                }
            )
            .join("");

    attachResolveHandlers();

}


// ==========================================================
// Render Error
// ==========================================================

function renderError(message) {

    const tbody =
        document.getElementById(
            "alertTable"
        );

    if (!tbody) {
        return;
    }

    tbody.innerHTML = `
        <tr>
            <td
                colspan="6"
                class="text-center"
            >
                ${escapeHTML(message)}
            </td>
        </tr>
    `;

}


// ==========================================================
// Attach Resolve Handlers
// ==========================================================

function attachResolveHandlers() {

    const buttons =
        document.querySelectorAll(
            ".resolve-alert-btn"
        );

    buttons.forEach(
        button => {

            button.addEventListener(
                "click",
                async function () {

                    const alertId =
                        this.dataset.alertId;

                    if (!alertId) {
                        return;
                    }

                    await resolveAlert(
                        alertId,
                        this
                    );

                }
            );

        }
    );

}


// ==========================================================
// Resolve Alert
// ==========================================================

async function resolveAlert(
    alertId,
    button
) {

    if (!alertId) {
        return;
    }

    const confirmed =
        window.confirm(
            `Resolve fraud alert #${alertId}?`
        );

    if (!confirmed) {
        return;
    }

    const originalText =
        button
            ? button.textContent
            : "Resolve";

    try {

        if (button) {

            button.disabled = true;

            button.textContent =
                "Resolving...";

        }

        const response =
            await apiPatch(
                `/api/v1/alerts/${encodeURIComponent(
                    alertId
                )}/resolve`
            );

        console.log(
            "Alert resolved:",
            response
        );

        showMessage(
            "Alert resolved successfully."
        );

        await loadAlerts();

        await updateUnresolvedCount();

    } catch (error) {

        console.error(
            "Failed to resolve alert:",
            error
        );

        showMessage(
            error?.message ||
            "Failed to resolve alert.",
            true
        );

        if (button) {

            button.disabled = false;

            button.textContent =
                originalText;

        }

    }

}


// ==========================================================
// Update Unresolved Alert Count
// ==========================================================

async function updateUnresolvedCount() {

    try {

        const response =
            await apiGet(
                "/api/v1/alerts/unresolved/count"
            );

        const count =
            Number(
                response?.unresolved_alerts ?? 0
            );

        const elements =
            document.querySelectorAll(
                "[data-unresolved-alerts]"
            );

        elements.forEach(
            element => {

                element.textContent =
                    String(count);

            }
        );

        const countElement =
            document.getElementById(
                "unresolvedAlertCount"
            );

        if (countElement) {

            countElement.textContent =
                String(count);

        }

    } catch (error) {

        console.error(
            "Failed to update unresolved alert count:",
            error
        );

    }

}


// ==========================================================
// Format Date
// ==========================================================

function formatDate(value) {

    const date =
        new Date(value);

    if (
        Number.isNaN(
            date.getTime()
        )
    ) {

        return String(value);

    }

    return date.toLocaleString();

}


// ==========================================================
// Escape HTML
// ==========================================================

function escapeHTML(value) {

    return String(value)
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );

}


// ==========================================================
// Export Alerts
// ==========================================================

function exportAlerts() {

    if (!filtered.length) {

        window.alert(
            "There are no alerts to export."
        );

        return;
    }

    const headers = [
        "ID",
        "Title",
        "Severity",
        "Risk Score",
        "Status",
        "Created At"
    ];

    const rows =
        filtered.map(
            alert => [

                alert?.id ?? "",

                alert?.title ?? "",

                alert?.severity ?? "",

                alert?.risk_score ?? "",

                alert?.resolved === true
                    ? "Resolved"
                    : "Pending",

                alert?.created_at ?? ""

            ]
        );

    const csv =
        [
            headers,
            ...rows
        ]
            .map(
                row =>
                    row
                        .map(
                            value =>
                                `"${String(
                                    value
                                ).replace(
                                    /"/g,
                                    '""'
                                )}"`
                        )
                        .join(",")
            )
            .join("\n");

    const blob =
        new Blob(
            [csv],
            {
                type:
                    "text/csv;charset=utf-8;"
            }
        );

    const url =
        URL.createObjectURL(
            blob
        );

    const link =
        document.createElement(
            "a"
        );

    link.href =
        url;

    link.download =
        `fraud-alerts-${new Date()
            .toISOString()
            .slice(0, 10)}.csv`;

    document.body.appendChild(
        link
    );

    link.click();

    document.body.removeChild(
        link
    );

    URL.revokeObjectURL(
        url
    );

}


// ==========================================================
// Show Message
// ==========================================================

function showMessage(
    message,
    isError = false
) {

    if (
        typeof window.showToast ===
        "function"
    ) {

        window.showToast(
            message,
            isError
                ? "error"
                : "success"
        );

        return;
    }

    if (isError) {

        console.error(
            message
        );

    } else {

        console.log(
            message
        );

    }

}


// ==========================================================
// Initialize Alerts Page
// ==========================================================

function initializeAlertsPage() {

    const searchInput =
        document.getElementById(
            "searchAlert"
        );

    const severityFilter =
        document.getElementById(
            "severityFilter"
        );

    const exportButton =
        document.getElementById(
            "exportAlerts"
        );


    // ======================================================
    // Search
    // ======================================================

    if (searchInput) {

        searchInput.addEventListener(
            "input",
            function () {

                searchKeyword =
                    this.value
                        .trim()
                        .toLowerCase();

                applyFilters();

            }
        );

    }


    // ======================================================
    // Severity Filter
    // ======================================================

    if (severityFilter) {

        severityFilter.addEventListener(
            "change",
            function () {

                severityValue =
                    this.value
                        .trim()
                        .toUpperCase();

                applyFilters();

            }
        );

    }


    // ======================================================
    // Export
    // ======================================================

    if (exportButton) {

        exportButton.addEventListener(
            "click",
            exportAlerts
        );

    }


    // ======================================================
    // Initial Load
    // ======================================================

    loadAlerts();


    // ======================================================
    // Auto Refresh
    // ======================================================

    if (refreshTimer) {

        clearInterval(
            refreshTimer
        );

    }

    refreshTimer =
        setInterval(
            async function () {

                await loadAlerts();

            },
            10000
        );

}


// ==========================================================
// DOM Ready
// ==========================================================

if (
    document.readyState ===
    "loading"
) {

    document.addEventListener(
        "DOMContentLoaded",
        initializeAlertsPage
    );

} else {

    initializeAlertsPage();

}