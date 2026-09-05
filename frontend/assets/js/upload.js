loadComponent(
    "sidebarContainer",
    "../components/sidebar.html"
);
// =====================================
// Dashboard Summary
// =====================================

async function loadSummary() {

    try {

        const response = await apiGet(
            "/dashboard/summary"
        );

        if (!response.ok) {
            throw new Error("Unable to load dashboard.");
        }

        const data = await response.json();

        document.getElementById(
            "totalTransactions"
        ).textContent = data.total_transactions;

        document.getElementById(
            "fraudTransactions"
        ).textContent = data.fraud_transactions;

        document.getElementById(
            "safeTransactions"
        ).textContent = data.safe_transactions;

        document.getElementById(
            "fraudRate"
        ).textContent = data.fraud_rate + "%";

    }

    catch (error) {

        console.error(error);

    }

}

// =====================================
// Status Chart
// =====================================

let statusChart = null;

async function loadStatusChart() {

    const response = await apiGet(
        "/dashboard/status-chart"
    );

    if (!response.ok) return;

    const data = await response.json();

    if (statusChart) {
        statusChart.destroy();
    }

    statusChart = new Chart(

        document.getElementById("statusChart"),

        {

            type: "bar",

            data: {

                labels: data.map(x => x.status),

                datasets: [{

                    label: "Transactions",

                    data: data.map(x => x.count),

                    backgroundColor: [

                        "#18C7F5",

                        "#00C67A",

                        "#FF4D5A",

                        "#F5B400"

                    ]

                }]

            },

            options: {

                responsive: true,

                plugins: {

                    legend: {

                        display: false

                    }

                }

            }

        }

    );

}

// =====================================
// Risk Chart
// =====================================

let riskChart = null;

async function loadRiskChart() {

    const response = await apiGet(
        "/dashboard/risk-chart"
    );

    if (!response.ok) return;

    const data = await response.json();

    if (riskChart) {
        riskChart.destroy();
    }

    riskChart = new Chart(

        document.getElementById("riskChart"),

        {

            type: "doughnut",

            data: {

                labels: data.map(x => x.risk_level),

                datasets: [{

                    data: data.map(x => x.count),

                    backgroundColor: [

                        "#00C67A",

                        "#F5B400",

                        "#FF4D5A"

                    ]

                }]

            },

            options: {

                responsive: true

            }

        }

    );

}

// =====================================
// Load Transactions
// =====================================

async function loadTransactions() {

    const response = await apiGet(
        "/transactions/"
    );

    if (!response.ok) return;

    const data = await response.json();

    const tbody = document.getElementById(
        "transactionBody"
    );

    tbody.innerHTML = "";

    data.forEach(transaction => {

        tbody.innerHTML += `

<tr>

<td>${transaction.transaction_reference}</td>

<td>${transaction.merchant}</td>

<td>₹${transaction.amount}</td>

<td>

<span class="status status-${transaction.status.toLowerCase()}">

${transaction.status}

</span>

</td>

<td>

<span class="fraud ${transaction.is_fraud ? "fraud-yes" : "fraud-no"}">

${transaction.is_fraud ? "Fraud" : "Safe"}

</span>

</td>

<td>

<button
class="predict-btn"
onclick="predictTransaction(${transaction.id})">

Predict

</button>

</td>

</tr>

`;

    });

}

// =====================================
// Predict Transaction
// =====================================

async function predictTransaction(id) {

    const response = await apiPost(
        `/transactions/${id}/predict`,
        {}
    );

    if (!response.ok) {

        alert("Prediction Failed");

        return;

    }

    alert("Prediction Completed");

    await refreshDashboard();

}

// =====================================
// Alerts
// =====================================

async function loadAlerts() {

    const response = await apiGet(
        "/dashboard/alerts"
    );

    if (!response.ok) return;

    const alerts = await response.json();

    const container = document.getElementById(
        "alertsContainer"
    );

    container.innerHTML = "";

    alerts.forEach(alert => {

        container.innerHTML += `

<div class="alert-item">

<div class="alert-title">

${alert.title}

</div>

<span class="badge ${alert.severity.toLowerCase()}">

${alert.severity}

</span>

<div class="alert-score">

Risk Score : ${alert.risk_score}

</div>

<div class="alert-time">

${new Date(alert.created_at).toLocaleString()}

</div>

</div>

`;

    });

}

// =====================================
// Refresh Dashboard
// =====================================

async function refreshDashboard() {

    await loadSummary();

    await loadStatusChart();

    await loadRiskChart();

    await loadTransactions();

    await loadAlerts();

}

// =====================================
// WebSocket Updates
// =====================================

function updateDashboard(data) {

    if (data.total_transactions !== undefined) {

        document.getElementById(
            "totalTransactions"
        ).textContent =
            data.total_transactions;

    }

    if (data.fraud_transactions !== undefined) {

        document.getElementById(
            "fraudTransactions"
        ).textContent =
            data.fraud_transactions;

    }

    if (data.safe_transactions !== undefined) {

        document.getElementById(
            "safeTransactions"
        ).textContent =
            data.safe_transactions;

    }

    if (data.alerts !== undefined) {

        const badge = document.getElementById(
            "fraudAlerts"
        );

        if (badge) {

            badge.textContent =
                data.alerts;

        }

    }

    loadTransactions();

    loadAlerts();

    loadStatusChart();

    loadRiskChart();

}

// =====================================
// Initial Load
// =====================================

window.addEventListener(
    "load",
    refreshDashboard
);

// =====================================
// Auto Refresh
// =====================================

setInterval(
    refreshDashboard,
    10000
);