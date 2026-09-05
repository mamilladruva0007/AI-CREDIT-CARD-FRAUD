"use strict";

// ==========================================================
// SecureGuard AI - Create Transaction Module
// ==========================================================
//
// Frontend fields match the current backend:
//
// cc_num
// merchant
// category
// amount
// city
// state
// zip
// lat
// longitude
// device_identifier
// device_type
// transaction_source
// transaction_time
//
// Removed:
//
// card_holder_name
// transaction_type
// currency
// country
// ip_address
// gender
// job
// city_pop
// customer_age
//
// The logged-in user's identity is obtained by the backend
// through the authenticated user.
// ==========================================================

(function () {

    // ======================================================
    // PREVENT DUPLICATE INITIALIZATION
    // ======================================================

    if (
        window.secureGuardCreateTransactionReady
    ) {

        console.log(
            "Create Transaction Module Already Initialized"
        );

        return;

    }

    window.secureGuardCreateTransactionReady =
        true;


    // ======================================================
    // LOAD COMPONENTS
    // ======================================================

    function loadCreateTransactionComponents() {

        if (
            typeof loadComponent !==
            "function"
        ) {

            console.warn(
                "loadComponent is not available."
            );

            return;

        }

        try {

            loadComponent(
                "sidebarContainer",
                "../components/sidebar.html"
            );

            loadComponent(
                "loadingComponent",
                "../components/loading.html"
            );

            loadComponent(
                "toastComponent",
                "../components/toast.html"
            );

        }

        catch (error) {

            console.error(
                "Component loading failed:",
                error
            );

        }

    }


    // ======================================================
    // DOM READY
    // ======================================================

    if (
        document.readyState ===
        "loading"
    ) {

        document.addEventListener(
            "DOMContentLoaded",
            initializeCreateTransaction,
            {
                once: true
            }
        );

    }

    else {

        initializeCreateTransaction();

    }


    // ======================================================
    // INITIALIZE
    // ======================================================

    function initializeCreateTransaction() {

        loadCreateTransactionComponents();


        const form =
            document.getElementById(
                "transactionForm"
            );


        if (!form) {

            console.error(
                "Transaction form not found."
            );

            return;

        }


        if (
            form.dataset.initialized ===
            "true"
        ) {

            return;

        }


        form.dataset.initialized =
            "true";


        form.addEventListener(
            "submit",
            createTransaction
        );


        console.log(
            "SecureGuard Create Transaction Module Ready"
        );

    }


    // ======================================================
    // CREATE TRANSACTION
    // ======================================================

    async function createTransaction(
        event
    ) {

        event.preventDefault();

        event.stopPropagation();


        const form =
            event.currentTarget;


        const resultCard =
            document.getElementById(
                "result"
            );


        // ==================================================
        // AUTHENTICATION
        // ==================================================

        const token =
            typeof getAccessToken ===
            "function"

                ? getAccessToken()

                : localStorage.getItem(
                    "access_token"
                );


        if (!token) {

            showToastSafe(
                "Authentication Required",
                "Please login before creating a transaction.",
                "error"
            );


            displayErrorMessage(
                resultCard,
                "Authentication is required. Please login again."
            );


            setTimeout(
                function () {

                    window.location.href =
                        "login.html";

                },
                800
            );


            return;

        }


        // ==================================================
        // READ FORM VALUES
        // ==================================================

        const cardNumber =
            getInputValue(
                "card_number"
            );


        const merchant =
            getInputValue(
                "merchant"
            );


        const category =
            getInputValue(
                "category"
            );


        const amount =
            getNumberValue(
                "amount"
            );


        const city =
            getInputValue(
                "city"
            );


        const state =
            getInputValue(
                "state"
            );


        const zip =
            getInputValue(
                "zip"
            );


        const latitude =
            getNumberValue(
                "lat"
            );


        const longitude =
            getNumberValue(
                "long"
            );


        const deviceType =
            getInputValue(
                "device_type"
            );


        const transactionSource =
            getInputValue(
                "transaction_source"
            );


        const transactionTime =
            getInputValue(
                "transaction_time"
            );


        const deviceIdentifier =
            getInputValue(
                "device_identifier"
            );


        // ==================================================
        // STRICT INPUT VALIDATION
        // ==================================================

        const MAX_CARD_LENGTH = 20;

        const MAX_MERCHANT_LENGTH = 255;

        const MAX_CATEGORY_LENGTH = 100;

        const MAX_CITY_LENGTH = 100;

        const MAX_STATE_LENGTH = 100;

        const MAX_ZIP_LENGTH = 10;

        const MAX_DEVICE_TYPE_LENGTH = 100;

        const MAX_TRANSACTION_SOURCE_LENGTH = 100;

        const MAX_DEVICE_IDENTIFIER_LENGTH = 255;

        const MAX_AMOUNT = 999999999999.99;


        // ==================================================
        // REQUIRED FIELDS
        // ==================================================

        if (!cardNumber) {

            showValidationError(
                resultCard,
                "Card number is required."
            );

            return;

        }


        if (!merchant) {

            showValidationError(
                resultCard,
                "Merchant is required."
            );

            return;

        }


        if (!category) {

            showValidationError(
                resultCard,
                "Category is required."
            );

            return;

        }


        if (!city) {

            showValidationError(
                resultCard,
                "City is required."
            );

            return;

        }


        if (!state) {

            showValidationError(
                resultCard,
                "State is required."
            );

            return;

        }


        if (!zip) {

            showValidationError(
                resultCard,
                "ZIP code is required."
            );

            return;

        }


        // ==================================================
        // CARD NUMBER VALIDATION
        // ==================================================

        const normalizedCardNumber =
            cardNumber.replace(
                /\s+/g,
                ""
            );


        if (
            !/^\d+$/.test(
                normalizedCardNumber
            )
        ) {

            showValidationError(
                resultCard,
                "Card number must contain digits only."
            );

            return;

        }


        if (
            normalizedCardNumber.length < 1 ||
            normalizedCardNumber.length > MAX_CARD_LENGTH
        ) {

            showValidationError(
                resultCard,
                `Card number must contain 1 to ${MAX_CARD_LENGTH} digits.`
            );

            return;

        }


        // ==================================================
        // MERCHANT VALIDATION
        // ==================================================

        if (
            merchant.length >
            MAX_MERCHANT_LENGTH
        ) {

            showValidationError(
                resultCard,
                `Merchant must not exceed ${MAX_MERCHANT_LENGTH} characters.`
            );

            return;

        }


        if (
            /[<>]/.test(
                merchant
            )
        ) {

            showValidationError(
                resultCard,
                "Merchant contains invalid characters."
            );

            return;

        }


        // ==================================================
        // CATEGORY VALIDATION
        // ==================================================

        if (
            category.length >
            MAX_CATEGORY_LENGTH
        ) {

            showValidationError(
                resultCard,
                `Category must not exceed ${MAX_CATEGORY_LENGTH} characters.`
            );

            return;

        }


        if (
            /[<>]/.test(
                category
            )
        ) {

            showValidationError(
                resultCard,
                "Category contains invalid characters."
            );

            return;

        }


        // ==================================================
        // AMOUNT VALIDATION
        // ==================================================

        if (
            !Number.isFinite(
                amount
            )
        ) {

            showValidationError(
                resultCard,
                "Amount must be a valid number."
            );

            return;

        }


        if (
            amount <= 0
        ) {

            showValidationError(
                resultCard,
                "Amount must be greater than zero."
            );

            return;

        }


        if (
            amount > MAX_AMOUNT
        ) {

            showValidationError(
                resultCard,
                "Amount exceeds the allowed maximum."
            );

            return;

        }


        if (
            !/^\d+(\.\d{1,2})?$/.test(
                String(
                    amount
                )
            )
        ) {

            showValidationError(
                resultCard,
                "Amount must contain at most two decimal places."
            );

            return;

        }


        // ==================================================
        // CITY VALIDATION
        // ==================================================

        if (
            city.length >
            MAX_CITY_LENGTH
        ) {

            showValidationError(
                resultCard,
                `City must not exceed ${MAX_CITY_LENGTH} characters.`
            );

            return;

        }


        if (
            /[<>]/.test(
                city
            )
        ) {

            showValidationError(
                resultCard,
                "City contains invalid characters."
            );

            return;

        }


        // ==================================================
        // STATE VALIDATION
        // ==================================================

        if (
            state.length >
            MAX_STATE_LENGTH
        ) {

            showValidationError(
                resultCard,
                `State must not exceed ${MAX_STATE_LENGTH} characters.`
            );

            return;

        }


        if (
            /[<>]/.test(
                state
            )
        ) {

            showValidationError(
                resultCard,
                "State contains invalid characters."
            );

            return;

        }


        // ==================================================
        // ZIP CODE VALIDATION
        // ==================================================

        if (
            !/^\d+$/.test(
                zip
            )
        ) {

            showValidationError(
                resultCard,
                "ZIP code must contain digits only."
            );

            return;

        }


        if (
            zip.length < 3 ||
            zip.length > MAX_ZIP_LENGTH
        ) {

            showValidationError(
                resultCard,
                `ZIP code must contain 3 to ${MAX_ZIP_LENGTH} digits.`
            );

            return;

        }


        // ==================================================
        // DEVICE TYPE VALIDATION
        // ==================================================

        if (
            deviceType &&
            deviceType.length >
            MAX_DEVICE_TYPE_LENGTH
        ) {

            showValidationError(
                resultCard,
                `Device type must not exceed ${MAX_DEVICE_TYPE_LENGTH} characters.`
            );

            return;

        }


        if (
            deviceType &&
            /[<>]/.test(
                deviceType
            )
        ) {

            showValidationError(
                resultCard,
                "Device type contains invalid characters."
            );

            return;

        }


        // ==================================================
        // TRANSACTION SOURCE VALIDATION
        // ==================================================

        if (
            transactionSource &&
            transactionSource.length >
            MAX_TRANSACTION_SOURCE_LENGTH
        ) {

            showValidationError(
                resultCard,
                `Transaction source must not exceed ${MAX_TRANSACTION_SOURCE_LENGTH} characters.`
            );

            return;

        }


        if (
            transactionSource &&
            /[<>]/.test(
                transactionSource
            )
        ) {

            showValidationError(
                resultCard,
                "Transaction source contains invalid characters."
            );

            return;

        }


        // ==================================================
        // DEVICE IDENTIFIER VALIDATION
        // ==================================================

        if (
            deviceIdentifier &&
            deviceIdentifier.length >
            MAX_DEVICE_IDENTIFIER_LENGTH
        ) {

            showValidationError(
                resultCard,
                `Device identifier must not exceed ${MAX_DEVICE_IDENTIFIER_LENGTH} characters.`
            );

            return;

        }


        if (
            deviceIdentifier &&
            /[<>]/.test(
                deviceIdentifier
            )
        ) {

            showValidationError(
                resultCard,
                "Device identifier contains invalid characters."
            );

            return;

        }


        // ==================================================
        // LATITUDE VALIDATION
        // ==================================================

        if (
            !Number.isFinite(
                latitude
            ) ||
            latitude < -90 ||
            latitude > 90
        ) {

            showValidationError(
                resultCard,
                "Latitude must be between -90 and 90."
            );

            return;

        }


        // ==================================================
        // LONGITUDE VALIDATION
        // ==================================================

        if (
            !Number.isFinite(
                longitude
            ) ||
            longitude < -180 ||
            longitude > 180
        ) {

            showValidationError(
                resultCard,
                "Longitude must be between -180 and 180."
            );

            return;

        }


        // ==================================================
        // TRANSACTION TIME
        // ==================================================

        let formattedTransactionTime =
            null;


        if (
            transactionTime
        ) {

            const date =
                new Date(
                    transactionTime
                );


            if (
                Number.isNaN(
                    date.getTime()
                )
            ) {

                showValidationError(
                    resultCard,
                    "Invalid transaction date and time."
                );

                return;

            }


            formattedTransactionTime =
                transactionTime;

        }


        // ==================================================
        // PAYLOAD
        // ==================================================
        //
        // IMPORTANT:
        //
        // No card_holder_name
        // No country
        // No transaction_type
        // No currency
        // No IP address
        // No gender
        // No job
        // No city population
        // No customer age
        //
        // The backend obtains the authenticated user
        // through get_current_user().
        //
        // ==================================================

        const payload = {

            cc_num:
                normalizedCardNumber,

            merchant:
                merchant,

            category:
                category,

            amount:
                amount,

            city:
                city,

            state:
                state,

            zip:
                zip,

            lat:
                latitude,

            longitude:
                longitude,

            device_identifier:
                deviceIdentifier ||
                null,

            device_type:
                deviceType ||
                null,

            transaction_source:
                transactionSource ||
                null,

            transaction_time:
                formattedTransactionTime

        };


        // ==================================================
        // DEBUG
        // ==================================================

        console.log(
            "========================================"
        );

        console.log(
            "CREATE TRANSACTION REQUEST"
        );

        console.log(
            "Payload:",
            payload
        );

        console.log(
            "========================================"
        );


        // ==================================================
        // SHOW LOADER
        // ==================================================

        showLoaderSafe();


        const submitButton =
            form.querySelector(
                'button[type="submit"]'
            );


        const originalButtonHTML =
            submitButton
                ? submitButton.innerHTML
                : "";


        if (
            submitButton
        ) {

            submitButton.disabled =
                true;


            submitButton.innerHTML = `
                <i class="fa-solid fa-spinner fa-spin"></i>
                Creating...
            `;

        }


        try {

            // ==================================================
            // API CHECK
            // ==================================================

            if (
                typeof apiPost !==
                "function"
            ) {

                throw new Error(
                    "API module is not loaded. Please check api.js."
                );

            }


            // ==================================================
            // API REQUEST
            // ==================================================

            const data =
                await apiPost(
                    "/api/v1/transactions/",
                    payload
                );


            console.log(
                "Transaction creation response:",
                data
            );


            // ==================================================
            // SUCCESS
            // ==================================================

            displayResult(
                resultCard,
                data
            );


            // ==================================================
            // RESET FORM
            // ==================================================

            form.reset();


            // ==================================================
            // SUCCESS TOAST
            // ==================================================

            showToastSafe(
                "Success",
                "Transaction created and analyzed successfully.",
                "success"
            );

        }

        catch (error) {

            console.error(
                "========================================"
            );

            console.error(
                "TRANSACTION CREATION ERROR"
            );

            console.error(
                error
            );

            console.error(
                "========================================"
            );


            const message =
                error?.message ||
                "Unable to create transaction.";


            displayErrorMessage(
                resultCard,
                message
            );


            showToastSafe(
                "Transaction Failed",
                message,
                "error"
            );

        }

        finally {

            hideLoaderSafe();


            if (
                submitButton
            ) {

                submitButton.disabled =
                    false;


                submitButton.innerHTML =
                    originalButtonHTML;

            }

        }

    }


    // ======================================================
    // DISPLAY SUCCESS RESULT
    // ======================================================

    function displayResult(
        resultCard,
        data
    ) {

        if (!resultCard) {

            return;

        }


        const transaction =
            data?.transaction ||
            data ||
            {};


        const prediction =
            data?.prediction ||
            {};


        const transactionId =
            transaction?.transaction_id ??
            data?.transaction_id ??
            "N/A";


        const merchant =
            transaction?.merchant ??
            "N/A";


        const transactionAmount =
            transaction?.amount ??
            0;


        const transactionStatus =
            transaction?.status ??
            "N/A";


        const isFraud =
            transaction?.is_fraud;


        const predictionLabel =
            prediction?.prediction ??
            prediction?.label ??
            data?.prediction?.prediction ??
            "N/A";


        const fraudProbability =
            prediction?.fraud_probability ??
            transaction?.fraud_probability ??
            null;


        const anomalyScore =
            prediction?.anomaly_score ??
            transaction?.anomaly_score ??
            null;


        const riskScore =
            prediction?.risk_score ??
            transaction?.risk_score ??
            null;


        const riskLevel =
            prediction?.risk_level ??
            transaction?.risk_level ??
            "N/A";


        const confidenceScore =
            prediction?.confidence_score ??
            "N/A";


        const modelName =
            prediction?.model_name ??
            "N/A";


        // ==================================================
        // FORMAT FRAUD PROBABILITY
        // ==================================================

        let probabilityDisplay =
            "N/A";


        if (
            fraudProbability !== null &&
            fraudProbability !== undefined &&
            Number.isFinite(
                Number(
                    fraudProbability
                )
            )
        ) {

            const probability =
                Number(
                    fraudProbability
                );


            const percentage =
                probability >= 0 &&
                probability <= 1

                    ? probability * 100

                    : probability;


            probabilityDisplay =
                `${percentage.toFixed(2)}%`;

        }


        // ==================================================
        // RESULT STYLE
        // ==================================================

        resultCard.className =
            isFraud === true

                ? "result-card fraud"

                : "result-card success";


        resultCard.style.display =
            "block";


        // ==================================================
        // RESULT HTML
        // ==================================================

        resultCard.innerHTML = `

            <h2>
                Transaction Created Successfully
            </h2>

            <hr>

            <p>

                <strong>
                    Transaction ID:
                </strong>

                ${escapeHtml(
                    transactionId
                )}

            </p>


            <p>

                <strong>
                    Merchant:
                </strong>

                ${escapeHtml(
                    merchant
                )}

            </p>


            <p>

                <strong>
                    Amount:
                </strong>

                ₹${escapeHtml(
                    transactionAmount
                )}

            </p>


            <p>

                <strong>
                    Status:
                </strong>

                ${escapeHtml(
                    transactionStatus
                )}

            </p>


            <p>

                <strong>
                    Fraud:
                </strong>

                ${
                    isFraud === true
                        ? "FRAUD"
                        : "SAFE"
                }

            </p>


            <hr>


            <h3>
                AI Prediction
            </h3>


            <p>

                <strong>
                    Prediction:
                </strong>

                ${escapeHtml(
                    predictionLabel
                )}

            </p>


            <p>

                <strong>
                    Fraud Probability:
                </strong>

                ${escapeHtml(
                    probabilityDisplay
                )}

            </p>


            <p>

                <strong>
                    Anomaly Score:
                </strong>

                ${escapeHtml(
                    anomalyScore
                )}

            </p>


            <p>

                <strong>
                    Risk Score:
                </strong>

                ${escapeHtml(
                    riskScore
                )}

            </p>


            <p>

                <strong>
                    Risk Level:
                </strong>

                ${escapeHtml(
                    riskLevel
                )}

            </p>


            <p>

                <strong>
                    Confidence Score:
                </strong>

                ${escapeHtml(
                    confidenceScore
                )}

            </p>


            <p>

                <strong>
                    Model:
                </strong>

                ${escapeHtml(
                    modelName
                )}

            </p>

        `;

    }


    // ======================================================
    // DISPLAY ERROR
    // ======================================================

    function displayErrorMessage(
        resultCard,
        message
    ) {

        if (!resultCard) {

            return;

        }


        resultCard.className =
            "result-card";


        resultCard.style.display =
            "block";


        resultCard.innerHTML = `

            <h2>
                Transaction Error
            </h2>

            <hr>

            <p>
                ${escapeHtml(
                    message
                )}
            </p>

        `;

    }


    // ======================================================
    // VALIDATION ERROR
    // ======================================================

    function showValidationError(
        resultCard,
        message
    ) {

        showToastSafe(
            "Validation Error",
            message,
            "error"
        );


        displayErrorMessage(
            resultCard,
            message
        );

    }


    // ======================================================
    // GET INPUT VALUE
    // ======================================================

    function getInputValue(
        id
    ) {

        const element =
            document.getElementById(
                id
            );


        if (!element) {

            return "";

        }


        return String(
            element.value ??
            ""
        ).trim();

    }


    // ======================================================
    // GET NUMBER VALUE
    // ======================================================

    function getNumberValue(
        id
    ) {

        const element =
            document.getElementById(
                id
            );


        if (!element) {

            return NaN;

        }


        const value =
            element.value;


        if (
            value === "" ||
            value === null ||
            value === undefined
        ) {

            return NaN;

        }


        return Number(
            value
        );

    }


    // ======================================================
    // HTML ESCAPE
    // ======================================================

    function escapeHtml(
        value
    ) {

        const div =
            document.createElement(
                "div"
            );


        div.textContent =
            String(
                value ??
                ""
            );


        return div.innerHTML;

    }


    // ======================================================
    // LOADER
    // ======================================================

    function showLoaderSafe() {

        if (
            typeof showLoader ===
            "function"
        ) {

            showLoader();

        }

    }


    function hideLoaderSafe() {

        if (
            typeof hideLoader ===
            "function"
        ) {

            hideLoader();

        }

    }


    // ======================================================
    // TOAST
    // ======================================================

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

        }

        else {

            console.warn(
                `[${type}] ${title}: ${message}`
            );

        }

    }


    // ======================================================
    // PUBLIC API
    // ======================================================

    window.createTransaction =
        createTransaction;


    // ======================================================
    // MODULE READY
    // ======================================================

    console.log(
        "SecureGuard Create Transaction Module Loaded Successfully"
    );

})();