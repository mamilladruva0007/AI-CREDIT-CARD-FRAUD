"use strict";

/* ==========================================================
   SECUREGUARD AI - DASHBOARD
   ========================================================== */

console.log("SecureGuard AI Dashboard Loading...");

/* ==========================================================
   CONFIGURATION
   ========================================================== */

const TRANSACTIONS_API =
    "/api/v1/transactions/";

const DASHBOARD_SUMMARY_API =
    "/api/v1/dashboard/summary";

const DASHBOARD_STATUS_API =
    "/api/v1/dashboard/status-chart";

const DASHBOARD_RISK_API =
    "/api/v1/dashboard/risk-chart";

const DASHBOARD_ALERTS_API =
    "/api/v1/dashboard/alerts";

const MAX_RECENT_TRANSACTIONS = 5;

const MAX_LIVE_ALERTS = 4;

const DASHBOARD_REFRESH_INTERVAL = 30000;


/* ==========================================================
   GLOBAL STATE
   ========================================================== */

let dashboardInitialized = false;

let dashboardTransactions = [];

let filteredDashboardTransactions = [];

let dashboardAlerts = [];

let dashboardData = {};

let statusChart = null;

let riskChart = null;

let dashboardRefreshTimer = null;

let dashboardClockTimer = null;


/* ==========================================================
   DOM READY
   ========================================================== */

if (
    document.readyState === "loading"
) {

    document.addEventListener(
        "DOMContentLoaded",
        initializeDashboard,
        {
            once: true
        }
    );

} else {

    initializeDashboard();

}


/* ==========================================================
   INITIALIZE DASHBOARD
   ========================================================== */

function initializeDashboard() {

    if (
        dashboardInitialized
    ) {

        return;

    }

    dashboardInitialized = true;

    console.log(
        "Initializing SecureGuard AI Dashboard..."
    );

    registerDashboardEvents();

    updateDashboardDateTime();

    loadDashboard();

    startDashboardTimers();

}


/* ==========================================================
   REGISTER EVENTS
   ========================================================== */

function registerDashboardEvents() {

    const refreshButton =
        document.getElementById(
            "refreshDashboard"
        );

    if (refreshButton) {

        refreshButton.addEventListener(
            "click",
            function (event) {

                event.preventDefault();

                refreshDashboard();

            }
        );

    }


    const searchInput =
        document.getElementById(
            "searchTransaction"
        );

    if (searchInput) {

        searchInput.addEventListener(
            "input",
            filterDashboardTransactions
        );

    }


    document.addEventListener(
        "visibilitychange",
        function () {

            if (
                document.visibilityState ===
                "visible"
            ) {

                loadDashboard();

            }

        }
    );

}


/* ==========================================================
   LOAD DASHBOARD
   ========================================================== */

async function loadDashboard() {

    showDashboardLoader();

    try {

        await Promise.allSettled(
            [

                loadDashboardSummary(),

                loadDashboardTransactions(),

                loadDashboardAlerts(),

                loadStatusChart(),

                loadRiskChart()

            ]
        );

    } catch (error) {

        console.error(
            "Dashboard loading error:",
            error
        );

    } finally {

        hideDashboardLoader();

    }

}


/* ==========================================================
   LOAD SUMMARY
   ========================================================== */

async function loadDashboardSummary() {

    try {

        if (
            typeof apiGet !==
            "function"
        ) {

            throw new Error(
                "apiGet function is not available."
            );

        }

        const data =
            await apiGet(
                DASHBOARD_SUMMARY_API
            );

        dashboardData =
            data || {};


        setDashboardValue(
            "totalTransactions",
            data?.total_transactions ??
            data?.totalTransactions ??
            0
        );


        setDashboardValue(
            "fraudTransactions",
            data?.fraud_transactions ??
            data?.fraudTransactions ??
            0
        );


        setDashboardValue(
            "safeTransactions",
            data?.safe_transactions ??
            data?.safeTransactions ??
            0
        );


        setDashboardValue(
            "approvedTransactions",
            data?.approved_transactions ??
            data?.approvedTransactions ??
            data?.safe_transactions ??
            data?.safeTransactions ??
            0
        );


        setDashboardValue(
            "pendingTransactions",
            data?.pending_transactions ??
            data?.pendingTransactions ??
            0
        );


        setDashboardValue(
            "fraudRate",
            formatPercentage(
                data?.fraud_rate ??
                data?.fraudRate ??
                0
            )
        );


        setDashboardValue(
            "averageRisk",
            formatPercentage(
                data?.average_risk ??
                data?.averageRisk ??
                0
            )
        );


        setDashboardValue(
            "todayTransactions",
            data?.today_transactions ??
            data?.todayTransactions ??
            0
        );


        setDashboardValue(
            "totalAmount",
            formatCurrency(
                data?.total_amount ??
                data?.totalAmount ??
                0,
                "INR"
            )
        );


    } catch (error) {

        console.error(
            "Dashboard Summary Error:",
            error
        );

    }

}


/* ==========================================================
   LOAD TRANSACTIONS
   ========================================================== */

async function loadDashboardTransactions() {

    try {

        if (
            typeof apiGet !==
            "function"
        ) {

            throw new Error(
                "apiGet function is not available."
            );

        }


        console.log(
            "Loading transactions from:",
            TRANSACTIONS_API
        );


        const data =
            await apiGet(
                TRANSACTIONS_API
            );


        console.log(
            "Transactions API response:",
            data
        );


        let transactionList = [];


        if (
            Array.isArray(data)
        ) {

            transactionList =
                data;

        }

        else if (
            data &&
            Array.isArray(
                data.transactions
            )
        ) {

            transactionList =
                data.transactions;

        }

        else if (
            data &&
            Array.isArray(
                data.items
            )
        ) {

            transactionList =
                data.items;

        }

        else if (
            data &&
            Array.isArray(
                data.data
            )
        ) {

            transactionList =
                data.data;

        }


        /*
         * Sort newest transaction first.
         *
         * created_at is used first because
         * your API returns it.
         */

        transactionList.sort(
            function (
                first,
                second
            ) {

                const firstDate =
                    new Date(
                        first?.created_at ??
                        first?.transaction_time ??
                        0
                    ).getTime();


                const secondDate =
                    new Date(
                        second?.created_at ??
                        second?.transaction_time ??
                        0
                    ).getTime();


                return (
                    secondDate -
                    firstDate
                );

            }
        );


        dashboardTransactions =
            transactionList;


        filteredDashboardTransactions =
            [
                ...dashboardTransactions
            ];


        /*
         * Dashboard displays only
         * the latest five transactions.
         */

        renderDashboardTransactions(
            filteredDashboardTransactions.slice(
                0,
                MAX_RECENT_TRANSACTIONS
            )
        );


        updateRecentTransactionCount(
            Math.min(
                filteredDashboardTransactions.length,
                MAX_RECENT_TRANSACTIONS
            )
        );


        console.log(
            "Total transactions:",
            dashboardTransactions.length
        );


        console.log(
            "Recent transactions:",
            dashboardTransactions.slice(
                0,
                MAX_RECENT_TRANSACTIONS
            )
        );


    } catch (error) {

        console.error(
            "Dashboard Transactions Error:",
            error
        );


        dashboardTransactions =
            [];

        filteredDashboardTransactions =
            [];


        renderDashboardTransactions(
            []
        );


        updateRecentTransactionCount(
            0
        );

    }

}


/* ==========================================================
   RENDER RECENT TRANSACTIONS
   ========================================================== */

function renderDashboardTransactions(
    transactionList
) {

    const tbody =
        document.getElementById(
            "transactionBody"
        );


    if (!tbody) {

        console.warn(
            "transactionBody element not found."
        );

        return;

    }


    tbody.innerHTML = "";


    if (
        !Array.isArray(
            transactionList
        ) ||
        transactionList.length === 0
    ) {

        tbody.innerHTML = `

            <tr>

                <td
                    colspan="9"
                    class="empty-state"
                >

                    <i
                        class="fa-solid fa-receipt"
                    ></i>

                    <br>

                    No transactions available.

                </td>

            </tr>

        `;

        return;

    }


    transactionList
        .slice(
            0,
            MAX_RECENT_TRANSACTIONS
        )
        .forEach(
            function (
                transaction
            ) {

                /*
                 * ==================================================
                 * TRANSACTION ID
                 * ==================================================
                 */

                const transactionId =
                    transaction?.transaction_id ??
                    transaction?.id ??
                    "-";


                /*
                 * ==================================================
                 * REFERENCE
                 * ==================================================
                 *
                 * Your current database does not have a
                 * transaction_reference column.
                 *
                 * Therefore transaction_id is used
                 * as the fallback reference.
                 */

                const reference =
                    transaction?.transaction_reference ??
                    transaction?.reference ??
                    transaction?.transaction_id ??
                    "-";


                /*
                 * ==================================================
                 * FULL NAME
                 * ==================================================
                 *
                 * IMPORTANT:
                 *
                 * DO NOT USE:
                 *
                 * transaction.card_holder_name
                 *
                 * DO NOT USE:
                 *
                 * transaction.cardHolderName
                 *
                 * CORRECT:
                 *
                 * transaction.full_name
                 *
                 * This value comes from users.full_name
                 * through the backend JOIN.
                 */

                const fullName =
                    transaction?.full_name ??
                    "-";


                /*
                 * ==================================================
                 * CARD NUMBER
                 * ==================================================
                 *
                 * Database column:
                 *
                 * cc_num
                 */

                const cardNumber =
                    transaction?.cc_num ??
                    "-";


                /*
                 * ==================================================
                 * MERCHANT
                 * ==================================================
                 */

                const merchant =
                    transaction?.merchant ??
                    "-";


                /*
                 * ==================================================
                 * CATEGORY
                 * ==================================================
                 */

                const category =
                    transaction?.category ??
                    "-";


                /*
                 * ==================================================
                 * AMOUNT
                 * ==================================================
                 */

                const amount =
                    Number(
                        transaction?.amount ??
                        0
                    );


                /*
                 * ==================================================
                 * DATE
                 * ==================================================
                 */

                const transactionDate =
                    transaction?.created_at ??
                    transaction?.transaction_time ??
                    null;


                /*
                 * ==================================================
                 * CURRENCY
                 * ==================================================
                 *
                 * Your transactions table does not contain
                 * currency.
                 *
                 * Use INR as the frontend default.
                 */

                const currency =
                    transaction?.currency ??
                    "INR";


                /*
                 * ==================================================
                 * CREATE ROW
                 * ==================================================
                 */

                const row =
                    document.createElement(
                        "tr"
                    );


                row.innerHTML = `

                    <td>

                        ${escapeHTML(
                            transactionId
                        )}

                    </td>


                    <td>

                        ${escapeHTML(
                            reference
                        )}

                    </td>


                    <td class="full-name-cell">

                        ${escapeHTML(
                            fullName
                        )}

                    </td>


                    <td class="card-number-cell">

                        ${escapeHTML(
                            maskCardNumber(
                                cardNumber
                            )
                        )}

                    </td>


                    <td>

                        ${escapeHTML(
                            merchant
                        )}

                    </td>


                    <td>

                        ${escapeHTML(
                            category
                        )}

                    </td>


                    <td>

                        ${formatCurrency(
                            amount,
                            currency
                        )}

                    </td>


                    <td>

                        ${escapeHTML(
                            formatDate(
                                transactionDate
                            )
                        )}

                    </td>


                    <td>

                        ${escapeHTML(
                            currency
                        )}

                    </td>

                `;


                tbody.appendChild(
                    row
                );

            }
        );

}


/* ==========================================================
   FILTER DASHBOARD TRANSACTIONS
   ========================================================== */

function filterDashboardTransactions() {

    const searchInput =
        document.getElementById(
            "searchTransaction"
        );


    if (!searchInput) {

        return;

    }


    const keyword =
        searchInput.value
            .trim()
            .toLowerCase();


    if (!keyword) {

        filteredDashboardTransactions =
            [
                ...dashboardTransactions
            ];

    }

    else {

        filteredDashboardTransactions =
            dashboardTransactions.filter(
                function (
                    transaction
                ) {

                    const searchableValues = [

                        /*
                         * Transaction ID
                         */

                        transaction?.transaction_id,

                        transaction?.id,


                        /*
                         * Reference
                         */

                        transaction?.transaction_reference,

                        transaction?.reference,


                        /*
                         * FULL NAME
                         */

                        transaction?.full_name,


                        /*
                         * CARD NUMBER
                         */

                        transaction?.cc_num,

                        transaction?.card_number,


                        /*
                         * MERCHANT
                         */

                        transaction?.merchant,


                        /*
                         * CATEGORY
                         */

                        transaction?.category,


                        /*
                         * LOCATION
                         */

                        transaction?.city,

                        transaction?.state,

                        transaction?.zip,


                        /*
                         * DEVICE
                         */

                        transaction?.device_type,

                        transaction?.device_identifier,


                        /*
                         * SOURCE
                         */

                        transaction?.transaction_source,


                        /*
                         * AMOUNT
                         */

                        transaction?.amount

                    ];


                    return searchableValues.some(
                        function (
                            value
                        ) {

                            return String(
                                value ??
                                ""
                            )
                                .toLowerCase()
                                .includes(
                                    keyword
                                );

                        }
                    );

                }
            );

    }


    renderDashboardTransactions(
        filteredDashboardTransactions.slice(
            0,
            MAX_RECENT_TRANSACTIONS
        )
    );


    updateRecentTransactionCount(
        Math.min(
            filteredDashboardTransactions.length,
            MAX_RECENT_TRANSACTIONS
        )
    );

}


/* ==========================================================
   LOAD ALERTS
   ========================================================== */

async function loadDashboardAlerts() {

    try {

        if (
            typeof apiGet !==
            "function"
        ) {

            return;

        }


        const data =
            await apiGet(
                DASHBOARD_ALERTS_API
            );


        let alerts = [];


        if (
            Array.isArray(data)
        ) {

            alerts =
                data;

        }

        else if (
            data &&
            Array.isArray(
                data.alerts
            )
        ) {

            alerts =
                data.alerts;

        }

        else if (
            data &&
            Array.isArray(
                data.items
            )
        ) {

            alerts =
                data.items;

        }


        dashboardAlerts =
            alerts
                .filter(
                    function (
                        alert
                    ) {

                        return (
                            alert?.resolved !== true
                        );

                    }
                )
                .slice(
                    0,
                    MAX_LIVE_ALERTS
                );


        renderDashboardAlerts();


    } catch (error) {

        console.error(
            "Dashboard Alerts Error:",
            error
        );

    }

}


/* ==========================================================
   RENDER ALERTS
   ========================================================== */

function renderDashboardAlerts() {

    const container =
        document.getElementById(
            "alertsContainer"
        );


    if (!container) {

        return;

    }


    container.innerHTML = "";


    if (
        dashboardAlerts.length === 0
    ) {

        container.innerHTML = `

            <div class="empty-alert">

                No active alerts.

            </div>

        `;

        return;

    }


    dashboardAlerts.forEach(
        function (
            alert
        ) {

            const title =
                alert?.title ??
                alert?.message ??
                "Security Alert";


            const severity =
                alert?.severity ??
                alert?.risk_level ??
                "UNKNOWN";


            const createdAt =
                alert?.created_at ??
                alert?.createdAt ??
                null;


            const riskScore =
                Number(
                    alert?.risk_score ??
                    0
                );


            container.innerHTML += `

                <div class="alert-item">

                    <div class="alert-header">

                        <strong>
                            ${escapeHTML(
                                title
                            )}
                        </strong>

                        <span>

                            ${escapeHTML(
                                severity
                            )}

                        </span>

                    </div>


                    <div class="alert-score">

                        Risk Score:

                        ${riskScore.toFixed(
                            2
                        )}

                    </div>


                    <div class="alert-time">

                        ${escapeHTML(
                            formatDate(
                                createdAt
                            )
                        )}

                    </div>

                </div>

            `;

        }
    );

}


/* ==========================================================
   STATUS CHART
   ========================================================== */

async function loadStatusChart() {

    if (
        typeof Chart ===
        "undefined"
    ) {

        console.warn(
            "Chart.js is not loaded."
        );

        return;

    }


    const canvas =
        document.getElementById(
            "statusChart"
        );


    if (!canvas) {

        return;

    }


    try {

        const data =
            await apiGet(
                DASHBOARD_STATUS_API
            );


        let chartData = [];


        if (
            Array.isArray(data)
        ) {

            chartData =
                data;

        }

        else if (
            Array.isArray(
                data?.data
            )
        ) {

            chartData =
                data.data;

        }

        else if (
            Array.isArray(
                data?.items
            )
        ) {

            chartData =
                data.items;

        }


        const labels =
            chartData.map(
                function (
                    item
                ) {

                    return (
                        item?.status ??
                        item?.label ??
                        "Unknown"
                    );

                }
            );


        const values =
            chartData.map(
                function (
                    item
                ) {

                    return Number(
                        item?.count ??
                        item?.value ??
                        0
                    );

                }
            );


        if (
            statusChart
        ) {

            statusChart.data.labels =
                labels;

            statusChart.data.datasets[0].data =
                values;

            statusChart.update(
                "none"
            );

            return;

        }


        statusChart =
            new Chart(
                canvas,
                {

                    type: "bar",

                    data: {

                        labels:

                            labels,

                        datasets: [

                            {

                                label:
                                    "Transactions",

                                data:
                                    values,

                                backgroundColor: [

                                    "#18C7F5",

                                    "#22C55E",

                                    "#F59E0B",

                                    "#EF4444"

                                ],

                                borderRadius:
                                    8,

                                borderSkipped:
                                    false

                            }

                        ]

                    },


                    options: {

                        responsive:
                            true,

                        maintainAspectRatio:
                            false,

                        plugins: {

                            legend: {

                                display:
                                    false

                            }

                        },


                        scales: {

                            x: {

                                ticks: {

                                    color:
                                        "#94A3B8"

                                },

                                grid: {

                                    display:
                                        false

                                }

                            },


                            y: {

                                beginAtZero:
                                    true,

                                ticks: {

                                    precision:
                                        0,

                                    color:
                                        "#94A3B8"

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

    catch (error) {

        console.error(
            "Status chart error:",
            error
        );

    }

}


/* ==========================================================
   RISK CHART
   ========================================================== */

async function loadRiskChart() {

    if (
        typeof Chart ===
        "undefined"
    ) {

        return;

    }


    const canvas =
        document.getElementById(
            "riskChart"
        );


    if (!canvas) {

        return;

    }


    try {

        const data =
            await apiGet(
                DASHBOARD_RISK_API
            );


        let chartData = [];


        if (
            Array.isArray(data)
        ) {

            chartData =
                data;

        }

        else if (
            Array.isArray(
                data?.data
            )
        ) {

            chartData =
                data.data;

        }

        else if (
            Array.isArray(
                data?.items
            )
        ) {

            chartData =
                data.items;

        }


        const labels =
            chartData.map(
                function (
                    item
                ) {

                    return (
                        item?.risk_level ??
                        item?.label ??
                        "Unknown"
                    );

                }
            );


        const values =
            chartData.map(
                function (
                    item
                ) {

                    return Number(
                        item?.count ??
                        item?.value ??
                        0
                    );

                }
            );


        if (
            riskChart
        ) {

            riskChart.data.labels =
                labels;

            riskChart.data.datasets[0].data =
                values;

            riskChart.update(
                "none"
            );

            return;

        }


        riskChart =
            new Chart(
                canvas,
                {

                    type: "doughnut",

                    data: {

                        labels:
                            labels,

                        datasets: [

                            {

                                data:
                                    values,

                                backgroundColor: [

                                    "#22C55E",

                                    "#F59E0B",

                                    "#EF4444",

                                    "#18C7F5"

                                ],

                                borderWidth:
                                    2,

                                borderColor:
                                    "#111827"

                            }

                        ]

                    },


                    options: {

                        responsive:
                            true,

                        maintainAspectRatio:
                            false,

                        cutout:
                            "68%",

                        plugins: {

                            legend: {

                                position:
                                    "bottom",

                                labels: {

                                    color:
                                        "#94A3B8",

                                    padding:
                                        16

                                }

                            }

                        }

                    }

                }
            );

    }

    catch (error) {

        console.error(
            "Risk chart error:",
            error
        );

    }

}


/* ==========================================================
   REFRESH DASHBOARD
   ========================================================== */

async function refreshDashboard() {

    console.log(
        "Refreshing SecureGuard dashboard..."
    );


    await loadDashboard();


    showDashboardToast(
        "Dashboard Updated",
        "Latest transaction information loaded.",
        "success"
    );

}


window.refreshDashboard =
    refreshDashboard;


/* ==========================================================
   DATE / TIME
   ========================================================== */

function updateDashboardDateTime() {

    const element =
        document.getElementById(
            "currentDateTime"
        );


    if (!element) {

        return;

    }


    element.textContent =
        new Date().toLocaleString(
            "en-IN",
            {

                weekday:
                    "short",

                day:
                    "2-digit",

                month:
                    "short",

                year:
                    "numeric",

                hour:
                    "2-digit",

                minute:
                    "2-digit",

                second:
                    "2-digit"

            }
        );

}


/* ==========================================================
   START TIMERS
   ========================================================== */

function startDashboardTimers() {

    if (
        !dashboardClockTimer
    ) {

        dashboardClockTimer =
            setInterval(
                updateDashboardDateTime,
                1000
            );

    }


    if (
        !dashboardRefreshTimer
    ) {

        dashboardRefreshTimer =
            setInterval(
                function () {

                    if (
                        document.visibilityState ===
                        "visible"
                    ) {

                        loadDashboard();

                    }

                },
                DASHBOARD_REFRESH_INTERVAL
            );

    }

}


/* ==========================================================
   UPDATE RECENT TRANSACTION COUNT
   ========================================================== */

function updateRecentTransactionCount(
    count
) {

    const element =
        document.getElementById(
            "recentTransactionCount"
        );


    if (element) {

        element.textContent =
            String(
                Math.min(
                    Number(count) || 0,
                    MAX_RECENT_TRANSACTIONS
                )
            );

    }

}


/* ==========================================================
   MASK CARD NUMBER
   ========================================================== */

function maskCardNumber(
    value
) {

    if (
        value === undefined ||
        value === null ||
        String(value).trim() === ""
    ) {

        return "-";

    }


    const card =
        String(value)
            .replace(
                /\s+/g,
                ""
            );


    if (
        card.length <= 4
    ) {

        return card;

    }


    return (
        "•••• •••• •••• " +
        card.slice(-4)
    );

}


/* ==========================================================
   FORMAT CURRENCY
   ========================================================== */

function formatCurrency(
    value,
    currency = "INR"
) {

    const amount =
        Number(value);


    if (
        !Number.isFinite(
            amount
        )
    ) {

        return "-";

    }


    const currencyCode =
        String(
            currency ||
            "INR"
        ).toUpperCase();


    try {

        return new Intl.NumberFormat(
            "en-IN",
            {

                style:
                    "currency",

                currency:
                    currencyCode,

                minimumFractionDigits:
                    2,

                maximumFractionDigits:
                    2

            }
        ).format(
            amount
        );

    }

    catch (error) {

        return (
            currencyCode +
            " " +
            amount.toFixed(2)
        );

    }

}


/* ==========================================================
   FORMAT PERCENTAGE
   ========================================================== */

function formatPercentage(
    value
) {

    const number =
        Number(value);


    if (
        !Number.isFinite(
            number
        )
    ) {

        return "0%";

    }


    return (
        number.toFixed(2) +
        "%"
    );

}


/* ==========================================================
   FORMAT DATE
   ========================================================== */

function formatDate(
    value
) {

    if (!value) {

        return "-";

    }


    const date =
        new Date(
            value
        );


    if (
        Number.isNaN(
            date.getTime()
        )
    ) {

        return "-";

    }


    return date.toLocaleString(
        "en-IN"
    );

}


/* ==========================================================
   SET ELEMENT TEXT
   ========================================================== */

function setDashboardValue(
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


/* ==========================================================
   ESCAPE HTML
   ========================================================== */

function escapeHTML(
    value
) {

    return String(
        value ??
        ""
    )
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


/* ==========================================================
   LOADER
   ========================================================== */

function showDashboardLoader() {

    if (
        typeof showLoader ===
        "function"
    ) {

        showLoader();

    }

}


function hideDashboardLoader() {

    if (
        typeof hideLoader ===
        "function"
    ) {

        hideLoader();

    }

}


/* ==========================================================
   TOAST
   ========================================================== */

function showDashboardToast(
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


/* ==========================================================
   WEBSOCKET / LIVE UPDATE
   ========================================================== */

function dashboardUpdated(
    data
) {

    console.log(
        "Dashboard update received:",
        data
    );


    loadDashboard();

}


window.dashboardUpdated =
    dashboardUpdated;


/* ==========================================================
   PUBLIC FUNCTIONS
   ========================================================== */

window.loadDashboard =
    loadDashboard;

window.loadDashboardTransactions =
    loadDashboardTransactions;

window.filterDashboardTransactions =
    filterDashboardTransactions;

window.loadDashboardAlerts =
    loadDashboardAlerts;


/* ==========================================================
   FINAL LOG
   ========================================================== */

console.log(
    "SecureGuard AI Dashboard Module Ready"
);

console.log(
    "Transaction API:",
    TRANSACTIONS_API
);

console.log(
    "Recent transaction fields:",
    [
        "transaction_id",
        "full_name",
        "cc_num",
        "merchant",
        "category",
        "amount",
        "created_at"
    ]
);

console.log(
    "Card Holder Name field: REMOVED"
);

console.log(
    "Using users.full_name: YES"
);

console.log(
    "Using transactions.cc_num: YES"
);

console.log(
    "Recent transaction limit:",
    MAX_RECENT_TRANSACTIONS
);