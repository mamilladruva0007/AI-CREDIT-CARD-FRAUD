"use strict";

console.log("SecureGuard Transactions Module Loading...");

/* ==========================================================
   API ENDPOINTS
   ========================================================== */

const TRANSACTIONS_BASE = "/api/v1/transactions";
const TRANSACTIONS_LIST_API = `${TRANSACTIONS_BASE}/`;
const PREDICTIONS_API = "/api/v1/predictions/";


/* ==========================================================
   GLOBAL STATE
   ========================================================== */

let transactions = [];
let filteredTransactions = [];
let currentPage = 1;
const pageSize = 10;
let currentTransaction = null;
let transactionsInitialized = false;
let refreshTimer = null;


/* ==========================================================
   DOM READY
   ========================================================== */

if (document.readyState === "loading") {

    document.addEventListener(
        "DOMContentLoaded",
        initializeTransactions
    );

} else {

    initializeTransactions();

}


/* ==========================================================
   INITIALIZE
   ========================================================== */

async function initializeTransactions() {

    if (transactionsInitialized) {
        return;
    }

    transactionsInitialized = true;

    console.log(
        "Initializing SecureGuard Transactions..."
    );

    registerTransactionEvents();

    await Promise.allSettled([
        loadTransactions(),
        loadPredictionKPIs()
    ]);

    startAutoRefresh();
}


/* ==========================================================
   REGISTER EVENTS
   ========================================================== */

function registerTransactionEvents() {

    const searchBox =
        document.getElementById("searchBox");

    const previousButton =
        document.getElementById("previousPage");

    const nextButton =
        document.getElementById("nextPage");

    const exportButton =
        document.getElementById("exportCSV");

    const refreshButton =
        document.getElementById("refreshTransactions");

    const closeModalButton =
        document.getElementById("closeModal");


    if (searchBox) {

        searchBox.addEventListener(
            "input",
            applyFilters
        );

    }


    if (previousButton) {

        previousButton.addEventListener(
            "click",
            previousPage
        );

    }


    if (nextButton) {

        nextButton.addEventListener(
            "click",
            nextPage
        );

    }


    if (exportButton) {

        exportButton.addEventListener(
            "click",
            exportTransactions
        );

    }


    if (refreshButton) {

        refreshButton.addEventListener(
            "click",
            refreshTransactions
        );

    }


    if (closeModalButton) {

        closeModalButton.addEventListener(
            "click",
            closeTransactionModal
        );

    }


    const modal =
        document.getElementById(
            "transactionModal"
        );


    if (modal) {

        modal.addEventListener(
            "click",
            event => {

                if (
                    event.target === modal
                ) {

                    closeTransactionModal();

                }

            }
        );

    }

}


/* ==========================================================
   LOAD TRANSACTIONS
   ========================================================== */

async function loadTransactions() {

    showTransactionLoader();

    try {

        if (
            typeof apiGet !== "function"
        ) {

            throw new Error(
                "API module is not loaded."
            );

        }


        console.log(
            "Loading transactions from:",
            TRANSACTIONS_LIST_API
        );


        const data =
            await apiGet(
                TRANSACTIONS_LIST_API
            );


        console.log(
            "Transactions API response:",
            data
        );


        if (Array.isArray(data)) {

            transactions = data;

        }

        else if (
            data &&
            Array.isArray(data.items)
        ) {

            transactions = data.items;

        }

        else if (
            data &&
            Array.isArray(data.transactions)
        ) {

            transactions = data.transactions;

        }

        else if (
            data &&
            Array.isArray(data.data)
        ) {

            transactions = data.data;

        }

        else {

            transactions = [];

        }


        filteredTransactions = [
            ...transactions
        ];

        currentPage = 1;

        updateTransactionKPIs();

        renderTransactions();


        console.log(
            `Loaded ${transactions.length} transactions`
        );


        return transactions;

    }

    catch (error) {

        console.error(
            "Transaction Load Error:",
            error
        );

        transactions = [];

        filteredTransactions = [];

        updateTransactionKPIs();

        renderTransactions();


        showToastSafe(
            "Error",
            error?.message ||
            "Unable to load transactions.",
            "error"
        );


        return [];

    }

    finally {

        hideTransactionLoader();

    }

}


/* ==========================================================
   TRANSACTION KPI
   ========================================================== */

function updateTransactionKPIs() {

    const totalAmount =
        transactions.reduce(
            (
                total,
                transaction
            ) => {

                const amount =
                    Number(
                        transaction?.amount
                    );


                if (
                    !Number.isFinite(amount)
                ) {

                    return total;

                }


                return total + amount;

            },
            0
        );


    setElementText(
        "totalAmount",
        formatCurrencySafe(
            totalAmount
        )
    );

}


/* ==========================================================
   NORMALIZE PREDICTIONS
   ========================================================== */

function normalizePredictionResponse(
    data
) {

    if (Array.isArray(data)) {

        return data;

    }


    if (
        data &&
        Array.isArray(data.items)
    ) {

        return data.items;

    }


    if (
        data &&
        Array.isArray(data.predictions)
    ) {

        return data.predictions;

    }


    if (
        data &&
        Array.isArray(data.data)
    ) {

        return data.data;

    }


    return [];

}


/* ==========================================================
   GET RISK SCORE
   ========================================================== */

function getPredictionRiskScore(
    prediction
) {

    const value =
        Number(
            prediction?.risk_score ??
            prediction?.riskScore ??
            prediction?.risk ??
            0
        );


    return Number.isFinite(value)
        ? value
        : 0;

}


/* ==========================================================
   RISK CLASSIFICATION
   ==========================================================

   < 50
       = TRUSTED

   50 - 69.99
       = VERIFIED

   >= 70
       = HIGH RISK

   NO COLOR LOGIC IS USED.
   ========================================================== */

function getRiskClassification(
    riskScore
) {

    const score =
        Number(riskScore);


    if (
        !Number.isFinite(score)
    ) {

        return "TRUSTED";

    }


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


/* ==========================================================
   FRAUD RULE
   ==========================================================

   HIGH RISK ONLY:

   risk_score >= 70
       = FRAUD

   risk_score < 70
       = SAFE
   ========================================================== */

function isPredictionFraud(
    prediction
) {

    const riskScore =
        getPredictionRiskScore(
            prediction
        );


    return riskScore >= 70;

}


/* ==========================================================
   TRUSTED RULE
   ========================================================== */

function isTrustedPrediction(
    prediction
) {

    const riskScore =
        getPredictionRiskScore(
            prediction
        );


    return riskScore < 50;

}


/* ==========================================================
   VERIFIED RULE
   ========================================================== */

function isVerifiedPrediction(
    prediction
) {

    const riskScore =
        getPredictionRiskScore(
            prediction
        );


    return (
        riskScore >= 50 &&
        riskScore < 70
    );

}


/* ==========================================================
   HIGH RISK RULE
   ========================================================== */

function isHighRiskPrediction(
    prediction
) {

    const riskScore =
        getPredictionRiskScore(
            prediction
        );


    return riskScore >= 70;

}


/* ==========================================================
   UPDATE PREDICTION KPIs
   ========================================================== */

function updatePredictionKPIs(
    predictions
) {

    const records =
        Array.isArray(predictions)
            ? predictions
            : [];


    const total =
        records.length;


    const fraud =
        records.filter(
            isPredictionFraud
        ).length;


    const safe =
        records.filter(
            prediction =>
                !isPredictionFraud(
                    prediction
                )
        ).length;


    const trusted =
        records.filter(
            isTrustedPrediction
        ).length;


    const verified =
        records.filter(
            isVerifiedPrediction
        ).length;


    const highRisk =
        records.filter(
            isHighRiskPrediction
        ).length;


    const riskValues =
        records
            .map(
                getPredictionRiskScore
            )
            .filter(
                value =>
                    Number.isFinite(value)
            );


    const averageRisk =
        riskValues.length > 0

            ? riskValues.reduce(
                (
                    sum,
                    value
                ) => sum + value,
                0
            ) / riskValues.length

            : 0;


    setElementText(
        "totalTransactions",
        total
    );


    setElementText(
        "fraudTransactions",
        fraud
    );


    setElementText(
        "approvedTransactions",
        safe
    );


    const averageRiskElement =
        document.getElementById(
            "averageRisk"
        );


    if (averageRiskElement) {

        averageRiskElement.textContent =
            `${averageRisk.toFixed(2)}%`;

    }


    console.log(
        "Prediction KPI:",
        {
            total,
            fraud,
            safe,
            trusted,
            verified,
            highRisk,
            averageRisk:
                averageRisk.toFixed(2)
        }
    );

}


/* ==========================================================
   LOAD PREDICTION KPIs
   ========================================================== */

async function loadPredictionKPIs() {

    try {

        if (
            typeof apiGet !== "function"
        ) {

            throw new Error(
                "API module is not loaded."
            );

        }


        console.log(
            "Loading predictions from:",
            PREDICTIONS_API
        );


        const data =
            await apiGet(
                PREDICTIONS_API
            );


        console.log(
            "Prediction API response:",
            data
        );


        const predictions =
            normalizePredictionResponse(
                data
            );


        updatePredictionKPIs(
            predictions
        );


        return predictions;

    }

    catch (error) {

        console.error(
            "Prediction KPI Load Error:",
            error
        );


        setElementText(
            "totalTransactions",
            0
        );


        setElementText(
            "fraudTransactions",
            0
        );


        setElementText(
            "approvedTransactions",
            0
        );


        const averageRiskElement =
            document.getElementById(
                "averageRisk"
            );


        if (averageRiskElement) {

            averageRiskElement.textContent =
                "0.00%";

        }


        return [];

    }

}


/* ==========================================================
   RENDER TRANSACTIONS
   ========================================================== */

function renderTransactions() {

    const tbody =
        document.getElementById(
            "transactionTable"
        );


    if (!tbody) {

        console.warn(
            "Transaction table body not found."
        );

        return;

    }


    const start =
        (
            currentPage - 1
        ) * pageSize;


    const end =
        start + pageSize;


    const rows =
        filteredTransactions.slice(
            start,
            end
        );


    if (!rows.length) {

        tbody.innerHTML = `
            <tr>
                <td
                    colspan="12"
                    class="text-center empty-state"
                >
                    <i
                        class="fa-solid fa-receipt"
                    ></i>
                    <br>
                    No transactions found.
                </td>
            </tr>
        `;


        updatePagination();

        return;

    }


    tbody.innerHTML =
        rows
            .map(
                createTransactionRow
            )
            .join("");


    updatePagination();

}


/* ==========================================================
   CREATE TRANSACTION ROW
   ========================================================== */

function createTransactionRow(
    transaction
) {

    const id =
        Number(
            transaction?.transaction_id ??
            transaction?.id ??
            0
        );


    const transactionId =
        transaction?.transaction_id ??
        transaction?.id ??
        "-";


    const fullName =
        transaction?.full_name ??
        "-";


    const cardNumber =
        transaction?.cc_num ??
        transaction?.card_number ??
        "";


    const merchant =
        transaction?.merchant ??
        "-";


    const category =
        transaction?.category ??
        "-";


    const amount =
        formatCurrencySafe(
            transaction?.amount
        );


    const currency =
        transaction?.currency ??
        "INR";


    const city =
        transaction?.city ??
        "-";


    const deviceType =
        transaction?.device_type ??
        "-";


    const transactionSource =
        transaction?.transaction_source ??
        "-";


    const createdAt =
        formatDateSafe(
            transaction?.created_at ??
            transaction?.transaction_time ??
            transaction?.transaction_date ??
            transaction?.date
        );


    return `
        <tr>

            <td>
                ${escapeHTML(transactionId)}
            </td>

            <td>
                ${escapeHTML(fullName)}
            </td>

            <td>
                ${maskCardNumber(cardNumber)}
            </td>

            <td>
                ${escapeHTML(merchant)}
            </td>

            <td>
                ${escapeHTML(category)}
            </td>

            <td>
                ${amount}
            </td>

            <td>
                ${escapeHTML(currency)}
            </td>

            <td>
                ${escapeHTML(city)}
            </td>

            <td>
                ${escapeHTML(deviceType)}
            </td>

            <td>
                ${escapeHTML(transactionSource)}
            </td>

            <td>
                ${escapeHTML(createdAt)}
            </td>

            <td class="action-buttons">

                <button
                    type="button"
                    class="view-btn"
                    onclick="viewTransaction(${id})"
                >
                    <i
                        class="fa-solid fa-eye"
                    ></i>
                    View
                </button>

            </td>

        </tr>
    `;

}


/* ==========================================================
   PAGINATION
   ========================================================== */

function updatePagination() {

    const pageInfo =
        document.getElementById(
            "pageInfo"
        );


    const previousButton =
        document.getElementById(
            "previousPage"
        );


    const nextButton =
        document.getElementById(
            "nextPage"
        );


    const totalPages =
        Math.max(
            1,
            Math.ceil(
                filteredTransactions.length /
                pageSize
            )
        );


    if (
        currentPage > totalPages
    ) {

        currentPage =
            totalPages;

    }


    if (pageInfo) {

        pageInfo.textContent =
            `Page ${currentPage} of ${totalPages}`;

    }


    if (previousButton) {

        previousButton.disabled =
            currentPage <= 1;

    }


    if (nextButton) {

        nextButton.disabled =
            currentPage >= totalPages;

    }

}


/* ==========================================================
   NEXT PAGE
   ========================================================== */

function nextPage() {

    const totalPages =
        Math.max(
            1,
            Math.ceil(
                filteredTransactions.length /
                pageSize
            )
        );


    if (
        currentPage < totalPages
    ) {

        currentPage++;

        renderTransactions();

    }

}


/* ==========================================================
   PREVIOUS PAGE
   ========================================================== */

function previousPage() {

    if (
        currentPage > 1
    ) {

        currentPage--;

        renderTransactions();

    }

}


/* ==========================================================
   SEARCH / FILTER
   ========================================================== */

function applyFilters() {

    const searchBox =
        document.getElementById(
            "searchBox"
        );


    const keyword =
        searchBox?.value
            ?.trim()
            .toLowerCase() ||
        "";


    filteredTransactions =
        transactions.filter(
            transaction => {

                if (!keyword) {

                    return true;

                }


                const values = [

                    transaction?.full_name,

                    transaction?.transaction_id,

                    transaction?.id,

                    transaction?.user_id,

                    transaction?.cc_num,

                    transaction?.card_number,

                    transaction?.merchant,

                    transaction?.category,

                    transaction?.amount,

                    transaction?.currency,

                    transaction?.city,

                    transaction?.state,

                    transaction?.country,

                    transaction?.zip,

                    transaction?.lat,

                    transaction?.latitude,

                    transaction?.longitude,

                    transaction?.long,

                    transaction?.device_type,

                    transaction?.device_identifier,

                    transaction?.ip_address,

                    transaction?.transaction_source,

                    transaction?.gender,

                    transaction?.job,

                    transaction?.city_pop,

                    transaction?.city_population,

                    transaction?.customer_age,

                    transaction?.age

                ];


                return values.some(
                    value =>
                        String(
                            value ?? ""
                        )
                            .toLowerCase()
                            .includes(
                                keyword
                            )
                );

            }
        );


    currentPage = 1;

    renderTransactions();

}


/* ==========================================================
   REFRESH
   ========================================================== */

async function refreshTransactions() {

    showTransactionLoader();

    try {

        await Promise.allSettled([
            loadTransactions(),
            loadPredictionKPIs()
        ]);


        showToastSafe(
            "Success",
            "Transactions refreshed successfully.",
            "success"
        );

    }

    finally {

        hideTransactionLoader();

    }

}


/* ==========================================================
   VIEW TRANSACTION
   ========================================================== */

async function viewTransaction(
    transactionId
) {

    if (
        !transactionId ||
        Number(transactionId) <= 0
    ) {

        showToastSafe(
            "Error",
            "Invalid transaction ID.",
            "error"
        );

        return;

    }


    showTransactionLoader();


    try {

        if (
            typeof apiGet !==
            "function"
        ) {

            throw new Error(
                "API module is not loaded."
            );

        }


        const data =
            await apiGet(
                `${TRANSACTIONS_BASE}/${transactionId}`
            );


        currentTransaction =
            data?.transaction ??
            data;


        const modal =
            document.getElementById(
                "transactionModal"
            );


        const body =
            document.getElementById(
                "modalBody"
            );


        if (
            !modal ||
            !body
        ) {

            throw new Error(
                "Transaction modal not found."
            );

        }


        body.innerHTML =
            createTransactionDetails(
                currentTransaction
            );


        modal.style.display =
            "flex";


        document.body.style.overflow =
            "hidden";

    }

    catch (error) {

        console.error(
            "View Transaction Error:",
            error
        );


        showToastSafe(
            "Error",
            error?.message ||
            "Unable to load transaction.",
            "error"
        );

    }

    finally {

        hideTransactionLoader();

    }

}


/* ==========================================================
   TRANSACTION DETAILS
   ========================================================== */

function createTransactionDetails(
    transaction
) {

    /*
     * ONLY NON-EMPTY VALUES ARE DISPLAYED.
     *
     * Hidden values:
     *
     * null
     * undefined
     * ""
     * whitespace-only
     * "-"
     * "N/A"
     *
     * No API logic is changed.
     */


    function hasValue(value) {

        if (
            value === null ||
            value === undefined
        ) {

            return false;

        }


        const text =
            String(value).trim();


        if (!text) {

            return false;

        }


        if (
            text === "-" ||
            text.toLowerCase() === "n/a" ||
            text.toLowerCase() === "null" ||
            text.toLowerCase() === "undefined"
        ) {

            return false;

        }


        return true;

    }


    function addDetail(
        label,
        value,
        formatter = null
    ) {

        if (
            !hasValue(value)
        ) {

            return "";

        }


        const finalValue =
            formatter
                ? formatter(value)
                : escapeHTML(value);


        return `
            <div class="detail-item">
                <span>${escapeHTML(label)}</span>
                <strong>${finalValue}</strong>
            </div>
        `;

    }


    function addFullDetail(
        label,
        value,
        formatter = null
    ) {

        if (
            !hasValue(value)
        ) {

            return "";

        }


        const finalValue =
            formatter
                ? formatter(value)
                : escapeHTML(value);


        return `
            <div class="detail-item full">
                <span>${escapeHTML(label)}</span>
                <strong>${finalValue}</strong>
            </div>
        `;

    }


    function addSection(
        icon,
        title,
        content
    ) {

        if (
            !content ||
            !content.trim()
        ) {

            return "";

        }


        return `
            <div class="detail-section-title">
                <i class="${escapeHTML(icon)}"></i>
                ${escapeHTML(title)}
            </div>

            ${content}
        `;

    }


    // ======================================================
    // USER INFORMATION
    // ======================================================

    const userId =
        transaction?.user_id;


    const fullName =
        transaction?.full_name;


    const userInformation =
        addDetail(
            "User ID",
            userId
        ) +

        addDetail(
            "Full Name",
            fullName
        );


    // ======================================================
    // TRANSACTION INFORMATION
    // ======================================================

    const transactionId =
        transaction?.transaction_id ??
        transaction?.id;


    const reference =
        transaction?.transaction_reference ??
        transaction?.reference;


    const merchant =
        transaction?.merchant;


    const category =
        transaction?.category;


    const rawAmount =
        transaction?.amount;


    const amount =
        hasValue(rawAmount)
            ? formatCurrencySafe(
                rawAmount
            )
            : null;


    const currency =
        transaction?.currency;


    const status =
        transaction?.status;


    const createdAt =
        transaction?.created_at ??
        transaction?.transaction_time ??
        transaction?.transaction_date ??
        transaction?.date;


    const transactionInformation =
        addDetail(
            "Transaction ID",
            transactionId
        ) +

        addDetail(
            "Reference",
            reference
        ) +

        addDetail(
            "Merchant",
            merchant
        ) +

        addDetail(
            "Category",
            category
        ) +

        addDetail(
            "Amount",
            amount,
            value => escapeHTML(value)
        ) +

        addDetail(
            "Currency",
            currency
        ) +

        addDetail(
            "Status",
            status
        ) +

        addDetail(
            "Transaction Date",
            createdAt,
            value =>
                escapeHTML(
                    formatDateSafe(value)
                )
        );


    // ======================================================
    // CARD INFORMATION
    // ======================================================

    const cardNumber =
        transaction?.cc_num ??
        transaction?.card_number;


    const cardInformation =
        addFullDetail(
            "Card Number",
            cardNumber,
            value =>
                maskCardNumber(value)
        );


    // ======================================================
    // LOCATION INFORMATION
    // ======================================================

    const city =
        transaction?.city;


    const state =
        transaction?.state;


    const country =
        transaction?.country;


    const zip =
        transaction?.zip;


    const latitude =
        transaction?.lat ??
        transaction?.latitude;


    const longitude =
        transaction?.longitude ??
        transaction?.long;


    const locationInformation =
        addDetail(
            "City",
            city
        ) +

        addDetail(
            "State",
            state
        ) +

        addDetail(
            "Country",
            country
        ) +

        addDetail(
            "ZIP Code",
            zip
        ) +

        addDetail(
            "Latitude",
            latitude
        ) +

        addDetail(
            "Longitude",
            longitude
        );


    // ======================================================
    // DEVICE & SOURCE INFORMATION
    // ======================================================

    const deviceType =
        transaction?.device_type;


    const deviceIdentifier =
        transaction?.device_identifier;


    const ipAddress =
        transaction?.ip_address;


    const transactionSource =
        transaction?.transaction_source;


    const deviceInformation =
        addDetail(
            "Device Type",
            deviceType
        ) +

        addDetail(
            "Device Identifier",
            deviceIdentifier
        ) +

        addDetail(
            "IP Address",
            ipAddress
        ) +

        addFullDetail(
            "Transaction Source",
            transactionSource
        );


    // ======================================================
    // ADDITIONAL TRANSACTION DATA
    // ======================================================

    const gender =
        transaction?.gender;


    const job =
        transaction?.job;


    const cityPopulation =
        transaction?.city_pop ??
        transaction?.city_population;


    const customerAge =
        transaction?.customer_age ??
        transaction?.age;


    const additionalInformation =
        addDetail(
            "Gender",
            gender
        ) +

        addDetail(
            "Job",
            job
        ) +

        addDetail(
            "Customer Age",
            customerAge
        ) +

        addDetail(
            "City Population",
            cityPopulation,
            value =>
                escapeHTML(
                    formatNumberSafe(value)
                )
        );


    // ======================================================
    // FINAL DETAILS
    // ======================================================

    return `
        <div class="transaction-detail-grid">

            ${addSection(
                "fa-solid fa-user",
                "User Information",
                userInformation
            )}

            ${addSection(
                "fa-solid fa-receipt",
                "Transaction Information",
                transactionInformation
            )}

            ${addSection(
                "fa-solid fa-credit-card",
                "Card Information",
                cardInformation
            )}

            ${addSection(
                "fa-solid fa-location-dot",
                "Location Information",
                locationInformation
            )}

            ${addSection(
                "fa-solid fa-mobile-screen-button",
                "Device & Source Information",
                deviceInformation
            )}

            ${addSection(
                "fa-solid fa-database",
                "Additional Transaction Data",
                additionalInformation
            )}

        </div>
    `;

}


/* ==========================================================
   MASK CARD
   ========================================================== */

function maskCardNumber(value) {

    if (
        value === undefined ||
        value === null ||
        value === ""
    ) {

        return "-";

    }


    const card =
        String(value)
            .replace(/\s/g, "");


    if (
        card.length <= 4
    ) {

        return escapeHTML(card);

    }


    return escapeHTML(
        `**** **** **** ${card.slice(-4)}`
    );

}


/* ==========================================================
   CLOSE MODAL
   ========================================================== */

function closeTransactionModal() {

    const modal =
        document.getElementById(
            "transactionModal"
        );


    if (modal) {

        modal.style.display =
            "none";

    }


    document.body.style.overflow =
        "";


    currentTransaction = null;

}


/* ==========================================================
   DELETE TRANSACTION
   ========================================================== */

async function deleteTransaction(
    transactionId
) {

    if (
        !transactionId ||
        Number(transactionId) <= 0
    ) {

        showToastSafe(
            "Error",
            "Invalid transaction ID.",
            "error"
        );

        return;

    }


    const confirmed =
        window.confirm(
            "Are you sure you want to delete this transaction?"
        );


    if (!confirmed) {

        return;

    }


    showTransactionLoader();


    try {

        if (
            typeof apiDelete !==
            "function"
        ) {

            throw new Error(
                "Delete API function is not available."
            );

        }


        await apiDelete(
            `${TRANSACTIONS_BASE}/${transactionId}`
        );


        showToastSafe(
            "Deleted",
            "Transaction deleted successfully.",
            "success"
        );


        await Promise.allSettled([
            loadTransactions(),
            loadPredictionKPIs()
        ]);

    }

    catch (error) {

        console.error(
            "Delete Transaction Error:",
            error
        );


        showToastSafe(
            "Delete Failed",
            error?.message ||
            "Unable to delete transaction.",
            "error"
        );

    }

    finally {

        hideTransactionLoader();

    }

}


/* ==========================================================
   EXPORT CSV
   ========================================================== */

function exportTransactions() {

    if (
        !filteredTransactions.length
    ) {

        showToastSafe(
            "Export",
            "There are no transactions to export.",
            "info"
        );

        return;

    }


    const headers = [

        "Transaction ID",
        "User ID",
        "Full Name",
        "Reference",
        "Card Number",
        "Merchant",
        "Category",
        "Amount",
        "Currency",
        "City",
        "State",
        "Country",
        "ZIP Code",
        "Latitude",
        "Longitude",
        "Device Type",
        "IP Address",
        "Transaction Source",
        "Gender",
        "Job",
        "City Population",
        "Customer Age",
        "Status",
        "Transaction Time"

    ];


    const rows =
        filteredTransactions.map(
            transaction => [

                transaction?.transaction_id ??
                transaction?.id ??
                "",

                transaction?.user_id ??
                "",

                transaction?.full_name ??
                "",

                transaction?.transaction_reference ??
                transaction?.reference ??
                "",

                maskCardNumberForCSV(
                    transaction?.cc_num ??
                    transaction?.card_number
                ),

                transaction?.merchant ??
                "",

                transaction?.category ??
                "",

                transaction?.amount ??
                "",

                transaction?.currency ??
                "INR",

                transaction?.city ??
                "",

                transaction?.state ??
                "",

                transaction?.country ??
                "",

                transaction?.zip ??
                "",

                transaction?.lat ??
                transaction?.latitude ??
                "",

                transaction?.longitude ??
                transaction?.long ??
                "",

                transaction?.device_type ??
                "",

                transaction?.ip_address ??
                "",

                transaction?.transaction_source ??
                "",

                transaction?.gender ??
                "",

                transaction?.job ??
                "",

                transaction?.city_pop ??
                transaction?.city_population ??
                "",

                transaction?.customer_age ??
                transaction?.age ??
                "",

                transaction?.status ??
                "",

                transaction?.transaction_time ??
                transaction?.created_at ??
                ""

            ]
        );


    const csvRows = [
        headers,
        ...rows
    ];


    const csv =
        csvRows
            .map(
                row =>
                    row
                        .map(
                            value =>
                                `"${String(
                                    value ?? ""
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
        URL.createObjectURL(blob);


    const link =
        document.createElement("a");


    link.href =
        url;


    link.download =
        `transactions-${new Date()
            .toISOString()
            .slice(0, 10)}.csv`;


    document.body.appendChild(link);

    link.click();

    document.body.removeChild(link);

    URL.revokeObjectURL(url);


    showToastSafe(
        "Export Complete",
        "Transaction details exported successfully.",
        "success"
    );

}


/* ==========================================================
   MASK CARD FOR CSV
   ========================================================== */

function maskCardNumberForCSV(value) {

    if (
        value === undefined ||
        value === null ||
        value === ""
    ) {

        return "";

    }


    const card =
        String(value)
            .replace(/\s/g, "");


    if (
        card.length <= 4
    ) {

        return card;

    }


    return `**** **** **** ${card.slice(-4)}`;

}


/* ==========================================================
   AUTO REFRESH
   ========================================================== */

function startAutoRefresh() {

    if (refreshTimer) {

        clearInterval(
            refreshTimer
        );

    }


    refreshTimer =
        setInterval(
            () => {

                if (
                    document.visibilityState ===
                    "visible"
                ) {

                    Promise.allSettled([
                        loadTransactions(),
                        loadPredictionKPIs()
                    ]);

                }

            },
            60000
        );

}


/* ==========================================================
   ESC KEY
   ========================================================== */

document.addEventListener(
    "keydown",
    event => {

        if (
            event.key !== "Escape"
        ) {

            return;

        }


        const modal =
            document.getElementById(
                "transactionModal"
            );


        if (
            modal &&
            modal.style.display === "flex"
        ) {

            closeTransactionModal();

        }

    }
);


/* ==========================================================
   SET ELEMENT TEXT
   ========================================================== */

function setElementText(
    id,
    value
) {

    const element =
        document.getElementById(id);


    if (element) {

        element.textContent =
            value;

    }

}


/* ==========================================================
   CURRENCY FORMAT
   ========================================================== */

function formatCurrencySafe(
    amount
) {

    const value =
        Number(amount || 0);


    if (
        typeof formatCurrency ===
        "function"
    ) {

        try {

            return formatCurrency(
                value
            );

        }

        catch (error) {

            console.warn(
                "formatCurrency failed:",
                error
            );

        }

    }


    return new Intl.NumberFormat(
        "en-IN",
        {
            style: "currency",
            currency: "INR",
            minimumFractionDigits: 2
        }
    ).format(value);

}


/* ==========================================================
   NUMBER FORMAT
   ========================================================== */

function formatNumberSafe(
    value
) {

    const number =
        Number(value);


    if (
        !Number.isFinite(number)
    ) {

        return value ?? "-";

    }


    return new Intl.NumberFormat(
        "en-IN"
    ).format(number);

}


/* ==========================================================
   DATE FORMAT
   ========================================================== */

function formatDateSafe(
    date
) {

    if (!date) {

        return "-";

    }


    if (
        typeof formatDate ===
        "function"
    ) {

        try {

            return formatDate(
                date
            );

        }

        catch (error) {

            console.warn(
                "formatDate failed:",
                error
            );

        }

    }


    const parsed =
        new Date(date);


    if (
        Number.isNaN(
            parsed.getTime()
        )
    ) {

        return "-";

    }


    return parsed.toLocaleString(
        "en-IN"
    );

}


/* ==========================================================
   ESCAPE HTML
   ========================================================== */

function escapeHTML(
    value
) {

    return String(
        value ?? ""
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

function showTransactionLoader() {

    if (
        typeof showLoader ===
        "function"
    ) {

        showLoader();

    }

}


function hideTransactionLoader() {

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

function showToastSafe(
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
   PUBLIC FUNCTIONS
   ========================================================== */

window.loadTransactions =
    loadTransactions;


window.refreshTransactions =
    refreshTransactions;


window.viewTransaction =
    viewTransaction;


window.deleteTransaction =
    deleteTransaction;


window.exportTransactions =
    exportTransactions;


window.closeTransactionModal =
    closeTransactionModal;


window.nextPage =
    nextPage;


window.previousPage =
    previousPage;


window.applyFilters =
    applyFilters;


window.getRiskClassification =
    getRiskClassification;


window.isPredictionFraud =
    isPredictionFraud;


window.isTrustedPrediction =
    isTrustedPrediction;


window.isVerifiedPrediction =
    isVerifiedPrediction;


window.isHighRiskPrediction =
    isHighRiskPrediction;


/* ==========================================================
   READY
   ========================================================== */

console.log(
    "SecureGuard Transactions Module Ready"
);


console.log(
    "Transaction KPIs synchronized with Prediction Dashboard"
);


console.log(
    "Risk classification: < 50 = TRUSTED"
);


console.log(
    "Risk classification: 50-69.99 = VERIFIED"
);


console.log(
    "Risk classification: >= 70 = HIGH RISK"
);


console.log(
    "Fraud rule: risk_score >= 70"
);


console.log(
    "Safe rule: risk_score < 70"
);