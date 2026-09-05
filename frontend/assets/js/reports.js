"use strict";

// ==========================================================
// SecureGuard AI - Reports Module
// ==========================================================

let reportChart = null;
let reportSummary = {};
let reportsInitialized = false;
let reportRefreshTimer = null;
let reportRefreshInProgress = false;

const REPORTS_REFRESH_INTERVAL = 60000;


// ==========================================================
// API ENDPOINTS
// ==========================================================

const REPORTS_SUMMARY_API =
    "/api/v1/reports/summary";

const REPORTS_TRANSACTIONS_API =
    "/api/v1/reports/transactions";

const REPORTS_PREDICTIONS_API =
    "/api/v1/reports/predictions";

const REPORTS_ALERTS_API =
    "/api/v1/reports/alerts";

const PREDICTIONS_API =
    "/api/v1/predictions/";


// ==========================================================
// DOM READY
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    initializeReports
);


// ==========================================================
// INITIALIZE
// ==========================================================

async function initializeReports() {

    if (reportsInitialized) {
        return;
    }

    reportsInitialized = true;

    initializeSidebar();

    registerReportEvents();

    await loadReports();

    startReportsAutoRefresh();

    console.log(
        "SecureGuard AI Reports Module Ready"
    );
}


// ==========================================================
// SIDEBAR
// ==========================================================

function initializeSidebar() {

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
// REGISTER EVENTS
// ==========================================================

function registerReportEvents() {

    const refreshButton =
        document.getElementById(
            "refreshReports"
        );

    const transactionsButton =
        document.getElementById(
            "downloadTransactions"
        );

    const predictionsButton =
        document.getElementById(
            "downloadPredictions"
        );

    const alertsButton =
        document.getElementById(
            "downloadAlerts"
        );


    if (refreshButton) {

        refreshButton.addEventListener(
            "click",
            refreshReports
        );
    }


    if (transactionsButton) {

        transactionsButton.addEventListener(
            "click",
            downloadTransactions
        );
    }


    if (predictionsButton) {

        predictionsButton.addEventListener(
            "click",
            downloadPredictions
        );
    }


    if (alertsButton) {

        alertsButton.addEventListener(
            "click",
            downloadAlerts
        );
    }
}


// ==========================================================
// LOAD REPORTS
// ==========================================================

async function loadReports(
    showSuccessToast = false
) {

    if (reportRefreshInProgress) {
        return;
    }

    reportRefreshInProgress = true;

    showReportsLoader();

    try {

        const summaryData =
            await apiGet(
                REPORTS_SUMMARY_API
            );


        reportSummary =
            normalizeReportSummary(
                summaryData
            );


        // ==================================================
        // LOAD PREDICTIONS FOR KPI SYNCHRONIZATION
        // ==================================================

        let predictions = [];


        try {

            const predictionData =
                await apiGet(
                    PREDICTIONS_API
                );


            predictions =
                extractPredictionRecords(
                    predictionData
                );


        }
        catch (predictionError) {

            console.error(
                "Reports Prediction KPI Error:",
                predictionError
            );
        }


        // ==================================================
        // KPI CALCULATION
        // ==================================================

        const totalPredictions =
            predictions.length;


        const fraudCases =
            predictions.filter(
                prediction => {

                    const riskScore =
                        getRiskScore(
                            prediction
                        );


                    return (
                        riskScore >= 70
                    );
                }
            ).length;


        const safeTransactions =
            Math.max(
                0,
                totalPredictions -
                fraudCases
            );


        // ==================================================
        // SYNCHRONIZED REPORT SUMMARY
        // ==================================================

        reportSummary =
            {
                ...reportSummary,

                transactions:
                    totalPredictions,

                total_transactions:
                    totalPredictions,

                total_predictions:
                    totalPredictions,

                fraud_cases:
                    fraudCases,

                fraud_transactions:
                    fraudCases,

                fraud_detected:
                    fraudCases,

                safe_transactions:
                    safeTransactions,

                safe_predictions:
                    safeTransactions
            };


        // ==================================================
        // UPDATE UI
        // ==================================================

        updateSummaryCards(
            reportSummary
        );


        drawReportChart(
            reportSummary
        );


        if (showSuccessToast) {

            showReportsToast(
                "Success",
                "Reports updated successfully.",
                "success"
            );
        }

    }
    catch (error) {

        console.error(
            "Reports Load Error:",
            error
        );


        reportSummary = {};


        updateSummaryCards(
            reportSummary
        );


        showReportsToast(
            "Error",
            error?.message ||
            "Unable to load reports.",
            "error"
        );

    }
    finally {

        hideReportsLoader();

        reportRefreshInProgress = false;
    }
}


// ==========================================================
// EXTRACT PREDICTION RECORDS
// ==========================================================

function extractPredictionRecords(
    data
) {

    if (
        Array.isArray(data)
    ) {

        return data;
    }


    if (
        Array.isArray(
            data?.predictions
        )
    ) {

        return data.predictions;
    }


    if (
        Array.isArray(
            data?.data
        )
    ) {

        return data.data;
    }


    if (
        Array.isArray(
            data?.items
        )
    ) {

        return data.items;
    }


    if (
        Array.isArray(
            data?.results
        )
    ) {

        return data.results;
    }


    return [];
}


// ==========================================================
// GET RISK SCORE
// ==========================================================

function getRiskScore(
    prediction
) {

    if (
        !prediction ||
        typeof prediction !==
        "object"
    ) {

        return 0;
    }


    const possibleRiskScores = [

        prediction?.risk_score,

        prediction?.riskScore,

        prediction?.prediction?.risk_score,

        prediction?.prediction?.riskScore,

        prediction?.prediction_result?.risk_score,

        prediction?.prediction_result?.riskScore,

        prediction?.result?.risk_score,

        prediction?.result?.riskScore
    ];


    for (
        const value of possibleRiskScores
    ) {

        if (
            value !== undefined &&
            value !== null &&
            value !== ""
        ) {

            const score =
                Number(value);


            if (
                Number.isFinite(score)
            ) {

                return score;
            }
        }
    }


    return 0;
}


// ==========================================================
// RISK LEVEL
// ==========================================================

function getRiskLevel(
    riskScore
) {

    const score =
        Number(riskScore);


    if (
        score < 50
    ) {

        return "TRUSTED";
    }


    if (
        score < 70
    ) {

        return "VERIFIED";
    }


    return "HIGH RISK";
}


// ==========================================================
// NORMALIZE SUMMARY
// ==========================================================

function normalizeReportSummary(
    data
) {

    if (
        !data ||
        typeof data !== "object"
    ) {

        return {};
    }


    return data;
}


// ==========================================================
// UPDATE KPI CARDS
// ==========================================================

function updateSummaryCards(
    summary
) {

    setElementText(
        "transactionCount",
        summary?.transactions ??
        summary?.total_predictions ??
        summary?.total_transactions ??
        0
    );


    setElementText(
        "fraudCount",
        summary?.fraud_transactions ??
        summary?.fraud_cases ??
        summary?.fraud_detected ??
        0
    );


    setElementText(
        "safeCount",
        summary?.safe_transactions ??
        summary?.safe_predictions ??
        0
    );


    const reportCount =
        summary?.reports ??
        summary?.total_reports ??
        3;


    const reportElement =
        document.querySelector(
            ".reports-summary .summary-card:nth-child(4) h2"
        );


    if (reportElement) {

        reportElement.textContent =
            reportCount;
    }
}


// ==========================================================
// DRAW REPORT CHART
// ==========================================================

function drawReportChart(
    summary
) {

    const canvas =
        document.getElementById(
            "reportChart"
        );


    if (!canvas) {
        return;
    }


    if (
        typeof Chart !==
        "function"
    ) {

        console.error(
            "Chart.js is not loaded."
        );

        return;
    }


    const transactionReports =
        Number(
            summary?.transaction_reports ??
            summary?.transactions ??
            0
        );


    const predictionReports =
        Number(
            summary?.prediction_reports ??
            summary?.predictions ??
            summary?.total_predictions ??
            0
        );


    const fraudAlertReports =
        Number(
            summary?.fraud_alert_reports ??
            summary?.alerts ??
            summary?.fraud_cases ??
            0
        );


    const labels = [
        "Transactions",
        "Predictions",
        "Fraud Alerts"
    ];


    const values = [
        transactionReports,
        predictionReports,
        fraudAlertReports
    ];


    if (reportChart) {

        reportChart.data.labels =
            labels;


        reportChart.data.datasets[0].data =
            values;


        reportChart.update();

        return;
    }


    reportChart =
        new Chart(
            canvas,
            {

                type: "bar",

                data: {

                    labels: labels,

                    datasets: [

                        {

                            label:
                                "Reports",

                            data:
                                values,

                            backgroundColor: [
                                "#18C7F5",
                                "#00C67A",
                                "#FF4D5A"
                            ],

                            hoverBackgroundColor: [
                                "#30D5FF",
                                "#17E695",
                                "#FF6A75"
                            ],

                            borderRadius: 10,

                            borderSkipped: false
                        }

                    ]
                },


                options: {

                    responsive: true,

                    maintainAspectRatio:
                        false,

                    animation: {

                        duration: 500
                    },


                    plugins: {

                        legend: {

                            display: false
                        },


                        tooltip: {

                            backgroundColor:
                                "#1F2937",

                            titleColor:
                                "#FFFFFF",

                            bodyColor:
                                "#E5E7EB"
                        }
                    },


                    scales: {

                        x: {

                            grid: {

                                display: false
                            },


                            ticks: {

                                color:
                                    "#CBD5E1"
                            }
                        },


                        y: {

                            beginAtZero: true,

                            ticks: {

                                precision: 0,

                                color:
                                    "#CBD5E1"
                            },


                            grid: {

                                color:
                                    "rgba(255,255,255,0.08)"
                            }
                        }
                    }
                }
            }
        );
}


// ==========================================================
// REFRESH REPORTS
// ==========================================================

async function refreshReports() {

    await loadReports(
        true
    );
}


// ==========================================================
// DOWNLOAD TRANSACTIONS
// ==========================================================

async function downloadTransactions() {

    await downloadReport(
        REPORTS_TRANSACTIONS_API,
        "transactions"
    );
}


// ==========================================================
// DOWNLOAD PREDICTIONS
// ==========================================================

async function downloadPredictions() {

    await downloadReport(
        REPORTS_PREDICTIONS_API,
        "predictions"
    );
}


// ==========================================================
// DOWNLOAD ALERTS
// ==========================================================

async function downloadAlerts() {

    await downloadReport(
        REPORTS_ALERTS_API,
        "fraud-alerts"
    );
}


// ==========================================================
// DOWNLOAD REPORT
// ==========================================================

async function downloadReport(
    endpoint,
    reportName
) {

    showReportsLoader();


    try {

        const url =
            getFullApiUrl(
                endpoint
            );


        console.log(
            "Report Download URL:",
            url
        );


        const response =
            await fetchReportFile(
                endpoint
            );


        console.log(
            "Report Response:",
            response.status,
            response.statusText
        );


        if (!response.ok) {

            const message =
                await getDownloadError(
                    response,
                    reportName
                );


            throw new Error(
                message
            );
        }


        const contentType =
            response.headers.get(
                "content-type"
            ) || "";


        console.log(
            "Report Content-Type:",
            contentType
        );


        const blob =
            await response.blob();


        console.log(
            "Report Blob:",
            blob.type,
            blob.size
        );


        if (
            !blob ||
            blob.size === 0
        ) {

            throw new Error(
                "The server returned an empty report."
            );
        }


        let filename =
            getFilename(
                response,
                reportName
            );


        if (
            !filename ||
            !filename.trim()
        ) {

            filename =
                `${reportName}-report-${getCurrentDate()}.csv`;
        }


        if (
            !filename
                .toLowerCase()
                .endsWith(".csv")
        ) {

            filename += ".csv";
        }


        downloadBlob(
            blob,
            filename
        );


        showReportsToast(
            "Success",
            `${formatReportName(reportName)} report downloaded successfully.`,
            "success"
        );

    }
    catch (error) {

        console.error(
            `${reportName} Report Error:`,
            error
        );


        showReportsToast(
            "Download Failed",
            error?.message ||
            `Unable to download ${formatReportName(reportName)} report.`,
            "error"
        );

    }
    finally {

        hideReportsLoader();
    }
}


// ==========================================================
// FETCH REPORT FILE
// ==========================================================

async function fetchReportFile(
    endpoint
) {

    const url =
        getFullApiUrl(
            endpoint
        );


    let token = null;


    if (
        typeof getAccessToken ===
        "function"
    ) {

        try {

            token =
                getAccessToken();

        }
        catch (error) {

            console.warn(
                "getAccessToken() failed:",
                error
            );
        }
    }


    if (!token) {

        token =
            localStorage.getItem(
                "access_token"
            );
    }


    const headers = {

        "Accept":
            "text/csv"
    };


    if (token) {

        headers.Authorization =
            `Bearer ${token}`;
    }


    console.log(
        "Fetching Report:",
        url
    );


    console.log(
        "Authorization Present:",
        Boolean(token)
    );


    return await fetch(
        url,
        {

            method: "GET",

            headers: headers,

            credentials: "include",

            cache: "no-store"
        }
    );
}


// ==========================================================
// GET FULL API URL
// ==========================================================

function getFullApiUrl(
    endpoint
) {

    const cleanEndpoint =
        endpoint.startsWith("/")
            ? endpoint
            : `/${endpoint}`;


    let base = "";


    if (
        typeof SecureGuardAPI !==
        "undefined" &&
        SecureGuardAPI.API_URL
    ) {

        base =
            String(
                SecureGuardAPI.API_URL
            )
                .replace(
                    /\/+$/,
                    ""
                );
    }

    else if (
        typeof API_URL !==
        "undefined"
    ) {

        base =
            String(
                API_URL
            )
                .replace(
                    /\/+$/,
                    ""
                );
    }


    if (!base) {

        return cleanEndpoint;
    }


    if (
        base.endsWith("/api/v1") &&
        cleanEndpoint.startsWith("/api/v1/")
    ) {

        return (
            base +
            cleanEndpoint.substring(
                "/api/v1".length
            )
        );
    }


    return (
        base +
        cleanEndpoint
    );
}


// ==========================================================
// DOWNLOAD ERROR
// ==========================================================

async function getDownloadError(
    response,
    reportName
) {

    let message =
        `Unable to download ${formatReportName(reportName)} report.`;


    if (
        response.status === 401
    ) {

        clearReportAuthentication();


        window.location.replace(
            "login.html"
        );


        return "Authentication expired. Please login again.";
    }


    if (
        response.status === 403
    ) {

        return (
            "You do not have permission to download this report."
        );
    }


    if (
        response.status === 404
    ) {

        return (
            `${formatReportName(reportName)} report endpoint was not found.`
        );
    }


    try {

        const contentType =
            response.headers.get(
                "content-type"
            ) || "";


        if (
            contentType.includes(
                "application/json"
            )
        ) {

            const data =
                await response.json();


            if (
                typeof data?.detail ===
                "string"
            ) {

                message =
                    data.detail;
            }

            else if (
                typeof data?.message ===
                "string"
            ) {

                message =
                    data.message;
            }
        }

        else {

            const text =
                await response.text();


            if (
                text &&
                text.trim()
            ) {

                message =
                    text.trim();
            }
        }

    }
    catch (error) {

        console.error(
            "Report error parsing failed:",
            error
        );
    }


    return message;
}


// ==========================================================
// GET FILENAME
// ==========================================================

function getFilename(
    response,
    reportName
) {

    const contentDisposition =
        response.headers.get(
            "content-disposition"
        );


    if (contentDisposition) {

        const utf8Match =
            contentDisposition.match(
                /filename\*=UTF-8''([^;]+)/i
            );


        if (
            utf8Match &&
            utf8Match[1]
        ) {

            try {

                const filename =
                    decodeURIComponent(
                        utf8Match[1]
                    ).trim();


                if (filename) {

                    return filename;
                }

            }
            catch (error) {

                console.warn(
                    "UTF-8 filename decode failed:",
                    error
                );
            }
        }


        const match =
            contentDisposition.match(
                /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/
            );


        if (
            match &&
            match[1]
        ) {

            const filename =
                match[1]
                    .replace(
                        /['"]/g,
                        ""
                    )
                    .trim();


            if (filename) {

                return filename;
            }
        }
    }


    return (
        `${reportName}-report-${getCurrentDate()}.csv`
    );
}


// ==========================================================
// CURRENT DATE
// ==========================================================

function getCurrentDate() {

    return new Date()
        .toISOString()
        .slice(
            0,
            10
        );
}


// ==========================================================
// DOWNLOAD BLOB
// ==========================================================

function downloadBlob(
    blob,
    filename
) {

    if (
        !blob ||
        blob.size === 0
    ) {

        throw new Error(
            "Cannot download an empty file."
        );
    }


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
        filename;


    link.style.display =
        "none";


    link.setAttribute(
        "download",
        filename
    );


    document.body.appendChild(
        link
    );


    try {

        link.click();

    }
    finally {

        setTimeout(
            () => {

                if (
                    link.parentNode
                ) {

                    link.parentNode.removeChild(
                        link
                    );
                }


                URL.revokeObjectURL(
                    url
                );

            },
            1000
        );
    }
}


// ==========================================================
// AUTO REFRESH
// ==========================================================

function startReportsAutoRefresh() {

    if (reportRefreshTimer) {

        clearInterval(
            reportRefreshTimer
        );
    }


    reportRefreshTimer =
        setInterval(
            () => {

                if (
                    document.visibilityState !==
                    "visible"
                ) {

                    return;
                }


                if (
                    reportRefreshInProgress
                ) {

                    return;
                }


                loadReports();

            },
            REPORTS_REFRESH_INTERVAL
        );
}


// ==========================================================
// DESTROY CHART
// ==========================================================

function destroyReportChart() {

    if (reportChart) {

        reportChart.destroy();

        reportChart = null;
    }
}


// ==========================================================
// DESTROY MODULE
// ==========================================================

function destroyReportsModule() {

    if (reportRefreshTimer) {

        clearInterval(
            reportRefreshTimer
        );

        reportRefreshTimer = null;
    }


    destroyReportChart();


    reportSummary = {};


    reportsInitialized = false;
}


// ==========================================================
// AUTHENTICATION CLEANUP
// ==========================================================

function clearReportAuthentication() {

    if (
        typeof clearAuthentication ===
        "function"
    ) {

        clearAuthentication();

        return;
    }


    localStorage.removeItem(
        "access_token"
    );


    localStorage.removeItem(
        "refresh_token"
    );
}


// ==========================================================
// SET ELEMENT TEXT
// ==========================================================

function setElementText(
    id,
    value
) {

    const element =
        document.getElementById(
            id
        );


    if (element) {

        element.textContent =
            value;
    }
}


// ==========================================================
// FORMAT REPORT NAME
// ==========================================================

function formatReportName(
    name
) {

    return String(
        name || ""
    )
        .replace(
            /-/g,
            " "
        )
        .replace(
            /\b\w/g,
            character =>
                character.toUpperCase()
        );
}


// ==========================================================
// LOADER
// ==========================================================

function showReportsLoader() {

    if (
        typeof showLoader ===
        "function"
    ) {

        showLoader();
    }
}


function hideReportsLoader() {

    if (
        typeof hideLoader ===
        "function"
    ) {

        hideLoader();
    }
}


// ==========================================================
// TOAST
// ==========================================================

function showReportsToast(
    title,
    message,
    type = "info"
) {

    if (
        typeof showToast ===
        "function"
    ) {

        showToast(
            title,
            message,
            type
        );

        return;
    }


    console.log(
        `[${type.toUpperCase()}] ${title}: ${message}`
    );
}


// ==========================================================
// PUBLIC API
// ==========================================================

window.loadReports =
    loadReports;


window.refreshReports =
    refreshReports;


window.downloadTransactions =
    downloadTransactions;


window.downloadPredictions =
    downloadPredictions;


window.downloadAlerts =
    downloadAlerts;


window.fetchReportSummary =
    fetchReportSummary;


window.destroyReportsModule =
    destroyReportsModule;


// ==========================================================
// FETCH SUMMARY
// ==========================================================

async function fetchReportSummary() {

    if (
        typeof apiGet !==
        "function"
    ) {

        throw new Error(
            "API module is not loaded."
        );
    }


    return await apiGet(
        REPORTS_SUMMARY_API
    );
}


// ==========================================================
// READY
// ==========================================================

console.log(
    "SecureGuard AI Reports Module Loaded"
);


console.log(
    "Reports Summary API:",
    REPORTS_SUMMARY_API
);


console.log(
    "Reports Transactions API:",
    REPORTS_TRANSACTIONS_API
);


console.log(
    "Reports Predictions API:",
    REPORTS_PREDICTIONS_API
);


console.log(
    "Reports Alerts API:",
    REPORTS_ALERTS_API
);


console.log(
    "Reports KPI Source:",
    PREDICTIONS_API
);