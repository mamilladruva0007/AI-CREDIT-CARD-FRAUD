"use strict";

// ==========================================================
// SecureGuard AI - Predictions Module
// ==========================================================

let predictions = [];
let predictionChart = null;
let riskChart = null;
let predictionRefreshTimer = null;
let predictionsInitialized = false;
let selectedPredictionId = null;

const PREDICTIONS_API = "/api/v1/predictions/";

// ==========================================================
// Initialize
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    initializePredictions
);

async function initializePredictions() {
    if (predictionsInitialized) {
        return;
    }

    predictionsInitialized = true;

    registerPredictionEvents();

    await loadPredictions();

    startPredictionAutoRefresh();

    console.log(
        "SecureGuard AI Predictions Module Initialized"
    );
}

// ==========================================================
// Events
// ==========================================================

function registerPredictionEvents() {

    const searchBox =
        document.getElementById(
            "searchPrediction"
        );

    const refreshButton =
        document.getElementById(
            "refreshPredictions"
        );

    if (searchBox) {

        if (
            searchBox.dataset.initialized !==
            "true"
        ) {

            searchBox.dataset.initialized =
                "true";

            searchBox.addEventListener(
                "input",
                searchPredictions
            );
        }
    }

    if (refreshButton) {

        if (
            refreshButton.dataset.initialized !==
            "true"
        ) {

            refreshButton.dataset.initialized =
                "true";

            refreshButton.addEventListener(
                "click",
                refreshPredictions
            );
        }
    }

    if (
        document.body.dataset.predictionKeyboardInitialized !==
        "true"
    ) {

        document.body.dataset.predictionKeyboardInitialized =
            "true";

        document.addEventListener(
            "keydown",
            handlePredictionKeyboard
        );
    }
}

// ==========================================================
// Load Predictions
// ==========================================================

async function loadPredictions() {

    try {

        if (
            typeof showLoader ===
            "function"
        ) {

            showLoader();
        }

        console.log(
            "Loading predictions..."
        );

        const response =
            await apiGet(
                PREDICTIONS_API
            );

        console.log(
            "Predictions API response:",
            response
        );

        if (
            Array.isArray(response)
        ) {

            predictions =
                response;

        } else if (
            response &&
            Array.isArray(
                response.items
            )
        ) {

            predictions =
                response.items;

        } else if (
            response &&
            Array.isArray(
                response.predictions
            )
        ) {

            predictions =
                response.predictions;

        } else if (
            response &&
            Array.isArray(
                response.data
            )
        ) {

            predictions =
                response.data;

        } else {

            predictions = [];
        }

        console.log(
            "Predictions loaded:",
            predictions.length
        );

        if (
            predictions.length > 0
        ) {

            console.log(
                "First prediction:",
                predictions[0]
            );

            console.log(
                "SHAP data:",
                getShapData(
                    predictions[0]
                )
            );
        }

        renderPredictionTable(
            predictions
        );

        updateSummaryCards(
            predictions
        );

        drawPredictionChart(
            predictions
        );

        drawRiskChart(
            predictions
        );

        if (
            selectedPredictionId !== null
        ) {

            const selected =
                findPrediction(
                    selectedPredictionId
                );

            if (selected) {

                showPredictionDetails(
                    selectedPredictionId,
                    false
                );
            }
        }

    } catch (error) {

        console.error(
            "Prediction Load Error:",
            error
        );

        predictions = [];

        renderPredictionTable(
            predictions
        );

        updateSummaryCards(
            predictions
        );

        if (
            typeof showToast ===
            "function"
        ) {

            showToast(
                "Error",
                error?.message ||
                "Unable to load predictions.",
                "error"
            );
        }

    } finally {

        if (
            typeof hideLoader ===
            "function"
        ) {

            hideLoader();
        }
    }
}

// ==========================================================
// Risk Classification
// ==========================================================

function getRiskClassification(
    riskScore
) {

    const score =
        Number(
            riskScore
        ) || 0;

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

function getDisplayPrediction(
    riskScore
) {

    return getRiskClassification(
        riskScore
    );
}

// ==========================================================
// Find Prediction
// ==========================================================

function findPrediction(
    id
) {

    const normalizedId =
        String(id);

    return predictions.find(
        prediction => {

            const internalId =
                prediction.id !== null &&
                prediction.id !== undefined
                    ? String(
                        prediction.id
                    )
                    : null;

            const transactionId =
                prediction.transaction_id !== null &&
                prediction.transaction_id !== undefined
                    ? String(
                        prediction.transaction_id
                    )
                    : null;

            return (
                internalId ===
                normalizedId ||
                transactionId ===
                normalizedId
            );
        }
    );
}

// ==========================================================
// Prediction Table
// ==========================================================

function renderPredictionTable(
    data
) {

    const tbody =
        document.getElementById(
            "predictionTableBody"
        );

    if (!tbody) {

        console.warn(
            "Prediction table body not found."
        );

        return;
    }

    tbody.innerHTML = "";

    if (
        !Array.isArray(data) ||
        data.length === 0
    ) {

        tbody.innerHTML = `
            <tr>
                <td
                    colspan="7"
                    class="text-center"
                >
                    No predictions found.
                </td>
            </tr>
        `;

        return;
    }

    data.forEach(
        (prediction, index) => {

            const transactionId =
                prediction.transaction_id ??
                prediction.id ??
                "-";

            const merchant =
                prediction.merchant ||
                "-";

            const amount =
                Number(
                    prediction.amount
                ) || 0;

            const riskScore =
                Number(
                    prediction.risk_score
                ) || 0;

            const riskLevel =
                String(
                    prediction.risk_level ||
                    "LOW"
                )
                .trim()
                .toUpperCase();

            const displayPrediction =
                getDisplayPrediction(
                    riskScore
                );

            const probability =
                (
                    Number(
                        prediction.fraud_probability
                    ) || 0
                ) * 100;

            const formattedProbability =
                probability.toFixed(2);

            const riskClass =
                getRiskBadgeClass(
                    riskLevel
                );

            const predictionClass =
                getPredictionClassificationClass(
                    displayPrediction
                );

            const row =
                document.createElement(
                    "tr"
                );

            row.dataset.predictionIndex =
                String(index);

            row.dataset.predictionId =
                String(transactionId);

            row.style.cursor =
                "pointer";

            if (
                selectedPredictionId !== null &&
                String(transactionId) ===
                String(selectedPredictionId)
            ) {

                row.classList.add(
                    "selected"
                );
            }

            row.innerHTML = `
                <td>
                    ${escapeHTML(
                        transactionId
                    )}
                </td>

                <td>
                    ${escapeHTML(
                        merchant
                    )}
                </td>

                <td>
                    ${formatPredictionCurrency(
                        amount
                    )}
                </td>

                <td>
                    <span
                        class="badge ${predictionClass}"
                    >
                        ${escapeHTML(
                            displayPrediction
                        )}
                    </span>
                </td>

                <td>
                    ${formattedProbability}%
                </td>

                <td>
                    ${riskScore.toFixed(2)}
                </td>

                <td>
                    <span
                        class="badge ${riskClass}"
                    >
                        ${escapeHTML(
                            riskLevel
                        )}
                    </span>
                </td>
            `;

            row.addEventListener(
                "click",
                () => {

                    const actualId =
                        prediction.id ??
                        prediction.transaction_id ??
                        index;

                    showPredictionDetails(
                        actualId
                    );
                }
            );

            tbody.appendChild(
                row
            );
        }
    );
}

// ==========================================================
// Summary Cards
// ==========================================================

function updateSummaryCards(
    data
) {

    if (
        !Array.isArray(data)
    ) {

        data = [];
    }

    const total =
        data.length;

    const highRisk =
        data.filter(
            prediction => {

                const riskScore =
                    Number(
                        prediction.risk_score
                    ) || 0;

                return (
                    riskScore >= 70
                );
            }
        ).length;

    const trusted =
        data.filter(
            prediction => {

                const riskScore =
                    Number(
                        prediction.risk_score
                    ) || 0;

                return (
                    riskScore < 50
                );
            }
        ).length;

    const verified =
        data.filter(
            prediction => {

                const riskScore =
                    Number(
                        prediction.risk_score
                    ) || 0;

                return (
                    riskScore >= 50 &&
                    riskScore < 70
                );
            }
        ).length;

    const averageRisk =
        total > 0
            ? (
                data.reduce(
                    (
                        sum,
                        prediction
                    ) => {

                        return (
                            sum +
                            (
                                Number(
                                    prediction.risk_score
                                ) || 0
                            )
                        );
                    },
                    0
                ) / total
            ).toFixed(2)
            : "0.00";

    setElementText(
        "totalPredictions",
        total
    );

    setElementText(
        "fraudPredictions",
        highRisk
    );

    setElementText(
        "safePredictions",
        trusted + verified
    );

    setElementText(
        "averageRisk",
        `${averageRisk}%`
    );
}

// ==========================================================
// Search
// ==========================================================

function searchPredictions() {

    const searchBox =
        document.getElementById(
            "searchPrediction"
        );

    if (!searchBox) {

        return;
    }

    const keyword =
        searchBox.value
            .trim()
            .toLowerCase();

    if (!keyword) {

        renderPredictionTable(
            predictions
        );

        return;
    }

    const filtered =
        predictions.filter(
            prediction => {

                const transactionId =
                    String(
                        prediction.transaction_id ??
                        prediction.id ??
                        ""
                    )
                    .toLowerCase();

                const merchant =
                    String(
                        prediction.merchant ??
                        ""
                    )
                    .toLowerCase();

                const riskLevel =
                    String(
                        prediction.risk_level ??
                        ""
                    )
                    .toLowerCase();

                const riskScore =
                    String(
                        prediction.risk_score ??
                        ""
                    )
                    .toLowerCase();

                const classification =
                    getRiskClassification(
                        prediction.risk_score
                    )
                    .toLowerCase();

                return (
                    transactionId.includes(
                        keyword
                    ) ||
                    merchant.includes(
                        keyword
                    ) ||
                    riskLevel.includes(
                        keyword
                    ) ||
                    riskScore.includes(
                        keyword
                    ) ||
                    classification.includes(
                        keyword
                    )
                );
            }
        );

    renderPredictionTable(
        filtered
    );
}

// ==========================================================
// Refresh
// ==========================================================

async function refreshPredictions() {

    await loadPredictions();

    if (
        typeof showToast ===
        "function"
    ) {

        showToast(
            "Success",
            "Predictions refreshed successfully.",
            "success"
        );
    }
}

// ==========================================================
// Show Prediction Details
// ==========================================================

function showPredictionDetails(
    id,
    showToastMessage = true
) {

    const prediction =
        findPrediction(
            id
        );

    if (!prediction) {

        if (
            showToastMessage &&
            typeof showToast ===
            "function"
        ) {

            showToast(
                "Error",
                "Prediction not found.",
                "error"
            );
        }

        return;
    }

    selectedPredictionId =
        prediction.id ??
        prediction.transaction_id;

    const transactionId =
        prediction.transaction_id ??
        prediction.id ??
        "--";

    const merchant =
        prediction.merchant ??
        "--";

    const amount =
        Number(
            prediction.amount
        ) || 0;

    const probability =
        (
            Number(
                prediction.fraud_probability
            ) || 0
        ) * 100;

    const riskScore =
        Number(
            prediction.risk_score
        ) || 0;

    const anomalyScore =
        prediction.anomaly_score ??
        "--";

    const riskLevel =
        String(
            prediction.risk_level ||
            "LOW"
        )
        .trim()
        .toUpperCase();

    const displayPrediction =
        getDisplayPrediction(
            riskScore
        );

    const confidenceScore =
        prediction.confidence_score;

    let confidence;

    if (
        confidenceScore !== null &&
        confidenceScore !== undefined &&
        confidenceScore !== ""
    ) {

        const confidenceNumber =
            Number(
                confidenceScore
            );

        confidence =
            Number.isFinite(
                confidenceNumber
            )
                ? (
                    confidenceNumber <= 1
                        ? confidenceNumber * 100
                        : confidenceNumber
                ).toFixed(2)
                : "--";

    } else {

        confidence =
            Math.max(
                probability,
                100 - probability
            ).toFixed(2);
    }

    const detailsContainer =
        document.getElementById(
            "predictionDetails"
        );

    if (detailsContainer) {

        detailsContainer.innerHTML = `
            <table class="info-table">

                <tr>
                    <th>
                        Transaction ID
                    </th>

                    <td>
                        ${escapeHTML(
                            transactionId
                        )}
                    </td>
                </tr>

                <tr>
                    <th>
                        Merchant
                    </th>

                    <td>
                        ${escapeHTML(
                            merchant
                        )}
                    </td>
                </tr>

                <tr>
                    <th>
                        Amount
                    </th>

                    <td>
                        ${formatPredictionCurrency(
                            amount
                        )}
                    </td>
                </tr>

                <tr>
                    <th>
                        Prediction
                    </th>

                    <td>
                        <span
                            class="badge ${getPredictionClassificationClass(
                                displayPrediction
                            )}"
                        >
                            ${escapeHTML(
                                displayPrediction
                            )}
                        </span>
                    </td>
                </tr>

                <tr>
                    <th>
                        Risk Score
                    </th>

                    <td>
                        ${riskScore.toFixed(2)}%
                    </td>
                </tr>

                <tr>
                    <th>
                        Risk Level
                    </th>

                    <td>
                        <span
                            class="badge ${getRiskBadgeClass(
                                riskLevel
                            )}"
                        >
                            ${escapeHTML(
                                riskLevel
                            )}
                        </span>
                    </td>
                </tr>

                <tr>
                    <th>
                        Fraud Probability
                    </th>

                    <td>
                        ${probability.toFixed(2)}%
                    </td>
                </tr>

                <tr>
                    <th>
                        Confidence
                    </th>

                    <td>
                        ${confidence}%
                    </td>
                </tr>


            </table>
        `;
    }

    setElementText(
        "confidenceScore",
        `${confidence}%`
    );

    setElementText(
        "riskLevel",
        riskLevel
    );

    setElementText(
        "fraudProbability",
        `${probability.toFixed(2)}%`
    );

    setElementText(
        "fraudProbabilityValue",
        `${probability.toFixed(2)}%`
    );

    setElementText(
        "anomalyScore",
        anomalyScore
    );

    renderShapExplanation(
        prediction
    );

    const progress =
        document.getElementById(
            "riskProgress"
        );

    if (progress) {

        const safeRiskScore =
            Math.max(
                0,
                Math.min(
                    100,
                    riskScore
                )
            );

        progress.style.width =
            `${safeRiskScore}%`;

        progress.textContent =
            `${safeRiskScore.toFixed(2)}%`;
    }

    document.querySelectorAll(
        "#predictionTableBody tr"
    )
    .forEach(
        row => {

            row.classList.remove(
                "selected"
            );
        }
    );

    document.querySelectorAll(
        "#predictionTableBody tr"
    )
    .forEach(
        row => {

            if (
                String(
                    row.dataset.predictionId
                ) ===
                String(
                    transactionId
                )
            ) {

                row.classList.add(
                    "selected"
                );
            }
        }
    );

    if (
        detailsContainer
    ) {

        setTimeout(
            () => {

                detailsContainer.scrollIntoView(
                    {
                        behavior:
                            "smooth",

                        block:
                            "center"
                    }
                );

            },
            100
        );
    }
}

// ==========================================================
// SHAP Data
// ==========================================================

function getShapData(
    prediction
) {

    if (!prediction) {

        return null;
    }

    let shapData =
        prediction.shap_summary ??
        prediction.shap_explanation ??
        prediction.explanation ??
        null;

    if (
        typeof shapData ===
        "string"
    ) {

        const trimmed =
            shapData.trim();

        if (
            trimmed === "" ||
            trimmed.toLowerCase() ===
            "null" ||
            trimmed.toLowerCase() ===
            "none" ||
            trimmed.toLowerCase() ===
            "undefined"
        ) {

            return null;
        }

        try {

            shapData =
                JSON.parse(
                    shapData
                );

        } catch (error) {

            console.warn(
                "SHAP JSON parsing failed:",
                error
            );

            return {
                available: true,
                text: shapData,
                top_factors: []
            };
        }
    }

    if (
        shapData !== null &&
        typeof shapData ===
        "object" &&
        !Array.isArray(shapData) &&
        shapData.available ===
        undefined
    ) {

        if (
            Array.isArray(
                shapData.top_factors
            ) ||
            Array.isArray(
                shapData.features
            ) ||
            Array.isArray(
                shapData.factors
            )
        ) {

            shapData = {
                ...shapData,
                available: true
            };
        }
    }

    return shapData;
}

// ==========================================================
// SHAP Feature Importance
// ==========================================================

function renderShapExplanation(
    prediction
) {

    const container =
        document.getElementById(
            "shapSummary"
        );

    if (!container) {

        console.error(
            "SHAP container #shapSummary was not found."
        );

        return;
    }

    const shapData =
        getShapData(
            prediction
        );

    if (
        !shapData ||
        typeof shapData !==
        "object"
    ) {

        renderNoShapExplanation(
            container,
            "The prediction API did not return SHAP data."
        );

        return;
    }

    if (
        shapData.available ===
        false
    ) {

        renderNoShapExplanation(
            container,
            shapData.error ||
            shapData.message ||
            "SHAP explanation is unavailable."
        );

        return;
    }

    let factors = [];

    if (
        Array.isArray(
            shapData.top_factors
        )
    ) {

        factors =
            shapData.top_factors;

    } else if (
        Array.isArray(
            shapData.features
        )
    ) {

        factors =
            shapData.features;

    } else if (
        Array.isArray(
            shapData.factors
        )
    ) {

        factors =
            shapData.factors;
    }

    const relevantFeatures = [
        "amount",
        "lat",
        "category",
        "merchant",
        "long"
    ];

    factors =
        factors
            .filter(
                factor => {

                    if (
                        !factor ||
                        !factor.feature
                    ) {

                        return false;
                    }

                    const featureName =
                        String(
                            factor.feature
                        )
                        .trim()
                        .toLowerCase();

                    return (
                        relevantFeatures.includes(
                            featureName
                        )
                    );
                }
            )
            .sort(
                (
                    a,
                    b
                ) => {

                    const aImpact =
                        Math.abs(
                            Number(
                                a.impact
                            ) || 0
                        );

                    const bImpact =
                        Math.abs(
                            Number(
                                b.impact
                            ) || 0
                        );

                    return (
                        bImpact -
                        aImpact
                    );
                }
            );

    if (
        factors.length ===
        0
    ) {

        renderNoShapExplanation(
            container,
            "No relevant SHAP features were found for this prediction."
        );

        return;
    }

    const baseValue =
        Number(
            shapData.base_value
        );

    const modelProbability =
        Number(
            shapData.model_fraud_probability
        );

    const maxImpact =
        Math.max(
            ...factors.map(
                factor =>
                    Math.abs(
                        Number(
                            factor.impact
                        ) || 0
                    )
            ),
            0.000001
        );

    container.innerHTML = `

        <div
            style="
                width:100%;
                box-sizing:border-box;
                padding:16px;
                border-radius:12px;
            "
        >

            <div
                style="
                    display:flex;
                    align-items:center;
                    gap:7px;
                    color:#60a5fa;
                    font-size:16px;
                    font-weight:700;
                    margin-bottom:8px;
                "
            >

                <i
                    class="fa-solid fa-brain"
                ></i>

                SHAP Feature Importance

            </div>


            <div
                style="
                    color:#94a3b8;
                    font-size:12px;
                    margin-bottom:16px;
                "
            >

                Explainable AI · Random Forest · TreeExplainer

            </div>


            ${
                Number.isFinite(
                    modelProbability
                )
                    ? `

                        <div
                            style="
                                display:flex;
                                justify-content:space-between;
                                align-items:center;
                                padding:12px;
                                margin-bottom:8px;
                                border-radius:8px;
                                background:#141c2c;
                            "
                        >

                            <span
                                style="
                                    color:#e5e7eb;
                                    font-size:14px;
                                    font-weight:500;
                                "
                            >
                                Model Fraud Probability
                            </span>


                            <strong
                                style="
                                    color:#ef4444;
                                    font-size:14px;
                                "
                            >

                                ${(
                                    modelProbability *
                                    100
                                ).toFixed(2)}%

                            </strong>

                        </div>

                    `
                    : ""
            }


            ${
                Number.isFinite(
                    baseValue
                )
                    ? `

                        <div
                            style="
                                display:flex;
                                justify-content:space-between;
                                align-items:center;
                                padding:8px 12px;
                                margin-bottom:16px;
                                color:#94a3b8;
                                font-size:12px;
                            "
                        >

                            <span>
                                SHAP Base Value
                            </span>


                            <span>
                                ${baseValue.toFixed(6)}
                            </span>

                        </div>

                    `
                    : ""
            }


            <div
                style="
                    display:flex;
                    flex-direction:column;
                    gap:10px;
                "
            >

                ${
                    factors
                        .map(
                            factor => {

                                const impact =
                                    Number(
                                        factor.impact
                                    ) || 0;

                                const absoluteImpact =
                                    Math.abs(
                                        impact
                                    );

                                const positive =
                                    impact > 0;

                                const negative =
                                    impact < 0;

                                const direction =
                                    positive
                                        ? "Increases fraud"
                                        : negative
                                            ? "Decreases fraud"
                                            : "Neutral";

                                const impactColor =
                                    positive
                                        ? "#ef4444"
                                        : negative
                                            ? "#22c55e"
                                            : "#94a3b8";

                                const width =
                                    Math.max(
                                        3,
                                        Math.min(
                                            100,
                                            (
                                                absoluteImpact /
                                                maxImpact
                                            ) * 100
                                        )
                                    );

                                return `

                                    <div
                                        style="
                                            padding:12px;
                                            border-radius:9px;
                                            background:#141c2c;
                                            box-sizing:border-box;
                                        "
                                    >

                                        <div
                                            style="
                                                display:flex;
                                                justify-content:space-between;
                                                align-items:center;
                                                gap:10px;
                                                margin-bottom:7px;
                                            "
                                        >

                                            <span
                                                style="
                                                    color:#e5e7eb;
                                                    font-size:13px;
                                                    font-weight:600;
                                                    word-break:break-word;
                                                "
                                            >

                                                ${escapeHTML(
                                                    factor.feature
                                                )}

                                            </span>


                                            <strong
                                                style="
                                                    color:${impactColor};
                                                    white-space:nowrap;
                                                    font-size:14px;
                                                "
                                            >

                                                ${
                                                    impact > 0
                                                        ? "+"
                                                        : ""
                                                }${impact.toFixed(6)}

                                            </strong>

                                        </div>


                                        <div
                                            style="
                                                display:flex;
                                                justify-content:space-between;
                                                align-items:center;
                                                gap:10px;
                                                color:#94a3b8;
                                                font-size:11px;
                                                margin-bottom:8px;
                                            "
                                        >

                                            <span
                                                style="
                                                    word-break:break-word;
                                                "
                                            >

                                                Value:
                                                ${escapeHTML(
                                                    factor.value ??
                                                    "N/A"
                                                )}

                                            </span>


                                            <span
                                                style="
                                                    color:${impactColor};
                                                    white-space:nowrap;
                                                    font-weight:500;
                                                "
                                            >

                                                ${direction}

                                            </span>

                                        </div>


                                        <div
                                            style="
                                                width:100%;
                                                height:6px;
                                                background:#1f2937;
                                                border-radius:4px;
                                                overflow:hidden;
                                            "
                                        >

                                            <div
                                                style="
                                                    width:${width}%;
                                                    height:100%;
                                                    background:${impactColor};
                                                    border-radius:4px;
                                                "
                                            ></div>

                                        </div>

                                    </div>

                                `;
                            }
                        )
                        .join("")
                }

            </div>

        </div>

    `;

    console.log(
        "SHAP rendered successfully:",
        factors.length,
        "relevant features"
    );
}

// ==========================================================
// SHAP Empty State
// ==========================================================

function renderNoShapExplanation(
    container,
    message
) {

    container.innerHTML = `

        <div
            class="empty-state"
            style="
                padding:24px;
                text-align:center;
            "
        >

            <i
                class="fa-solid fa-brain"
                style="
                    font-size:30px;
                    margin-bottom:12px;
                "
            ></i>


            <h4>
                No Explanation Available
            </h4>


            <p>
                ${escapeHTML(
                    message ||
                    "SHAP explanation is not available for this prediction."
                )}
            </p>

        </div>

    `;
}

// ==========================================================
// Prediction Distribution Chart
// ==========================================================

function drawPredictionChart(
    data
) {

    const canvas =
        document.getElementById(
            "predictionChart"
        );

    if (!canvas) {

        return;
    }

    const highRisk =
        data.filter(
            prediction =>
                (
                    Number(
                        prediction.risk_score
                    ) || 0
                ) >= 70
        ).length;

    const trusted =
        data.filter(
            prediction =>
                (
                    Number(
                        prediction.risk_score
                    ) || 0
                ) < 50
        ).length;

    const verified =
        data.filter(
            prediction => {

                const score =
                    Number(
                        prediction.risk_score
                    ) || 0;

                return (
                    score >= 50 &&
                    score < 70
                );
            }
        ).length;

    if (
        predictionChart
    ) {

        predictionChart.destroy();

        predictionChart =
            null;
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

    predictionChart =
        new Chart(
            canvas,
            {

                type:
                    "doughnut",

                data: {

                    labels: [
                        "Trusted",
                        "Verified",
                        "High Risk"
                    ],

                    datasets: [

                        {

                            data: [
                                trusted,
                                verified,
                                highRisk
                            ],

                            backgroundColor: [
                                "#22C55E",
                                "#F59E0B",
                                "#EF4444"
                            ],

                            borderWidth:
                                2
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

                            position:
                                "bottom"
                        }
                    }
                }
            }
        );
}

// ==========================================================
// Risk Chart
// ==========================================================

function drawRiskChart(
    data
) {

    const canvas =
        document.getElementById(
            "riskChart"
        );

    if (!canvas) {

        return;
    }

    const trusted =
        data.filter(
            prediction =>
                (
                    Number(
                        prediction.risk_score
                    ) || 0
                ) < 50
        ).length;

    const verified =
        data.filter(
            prediction => {

                const score =
                    Number(
                        prediction.risk_score
                    ) || 0;

                return (
                    score >= 50 &&
                    score < 70
                );
            }
        ).length;

    const highRisk =
        data.filter(
            prediction =>
                (
                    Number(
                        prediction.risk_score
                    ) || 0
                ) >= 70
        ).length;

    if (
        riskChart
    ) {

        riskChart.destroy();

        riskChart =
            null;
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

    riskChart =
        new Chart(
            canvas,
            {

                type:
                    "bar",

                data: {

                    labels: [
                        "Trusted",
                        "Verified",
                        "High Risk"
                    ],

                    datasets: [

                        {

                            label:
                                "Risk Classification",

                            data: [
                                trusted,
                                verified,
                                highRisk
                            ],

                            backgroundColor: [
                                "#22C55E",
                                "#F59E0B",
                                "#EF4444"
                            ],

                            borderRadius:
                                10
                        }

                    ]
                },

                options: {

                    responsive:
                        true,

                    maintainAspectRatio:
                        false,

                    scales: {

                        y: {

                            beginAtZero:
                                true,

                            ticks: {

                                precision:
                                    0
                            }
                        }
                    },

                    plugins: {

                        legend: {

                            display:
                                false
                        }
                    }
                }
            }
        );
}

// ==========================================================
// WebSocket Update
// ==========================================================

function handlePredictionUpdate(
    data
) {

    if (!data) {

        return;
    }

    if (
        data.type ===
        "prediction"
    ) {

        loadPredictions();
    }
}

// ==========================================================
// Keyboard
// ==========================================================

function handlePredictionKeyboard(
    event
) {

    if (
        event.ctrlKey &&
        event.key.toLowerCase() ===
        "r"
    ) {

        event.preventDefault();

        refreshPredictions();

        return;
    }

    if (
        event.key ===
        "Escape"
    ) {

        const searchBox =
            document.getElementById(
                "searchPrediction"
            );

        if (searchBox) {

            searchBox.value =
                "";
        }

        renderPredictionTable(
            predictions
        );
    }
}

// ==========================================================
// Auto Refresh
// ==========================================================

function startPredictionAutoRefresh() {

    if (
        predictionRefreshTimer
    ) {

        clearInterval(
            predictionRefreshTimer
        );
    }

    predictionRefreshTimer =
        setInterval(
            () => {

                if (
                    document.visibilityState ===
                    "visible"
                ) {

                    loadPredictions();
                }

            },
            30000
        );
}

// ==========================================================
// Utility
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
// Currency
// ==========================================================

function formatPredictionCurrency(
    amount
) {

    const numericAmount =
        Number(
            amount
        ) || 0;

    if (
        typeof formatCurrency ===
        "function"
    ) {

        try {

            return formatCurrency(
                numericAmount
            );

        } catch (error) {

            console.warn(
                "Currency formatting failed:",
                error
            );
        }
    }

    return numericAmount.toLocaleString(
        "en-IN",
        {
            style:
                "currency",

            currency:
                "INR",

            minimumFractionDigits:
                2
        }
    );
}

// ==========================================================
// Risk Badge
// ==========================================================

function getRiskBadgeClass(
    riskLevel
) {

    const level =
        String(
            riskLevel ||
            ""
        )
        .toLowerCase();

    if (
        level ===
        "critical"
    ) {

        return "badge-critical";
    }

    if (
        level ===
        "high"
    ) {

        return "badge-high";
    }

    if (
        level ===
        "medium"
    ) {

        return "badge-medium";
    }

    return "badge-low";
}

// ==========================================================
// Prediction Badge
// ==========================================================

function getPredictionClassificationClass(
    classification
) {

    const value =
        String(
            classification ||
            ""
        )
        .toLowerCase();

    if (
        value ===
        "trusted"
    ) {

        return "badge-success";
    }

    if (
        value ===
        "verified"
    ) {

        return "badge-medium";
    }

    if (
        value ===
        "high risk"
    ) {

        return "badge-danger";
    }

    return "badge-secondary";
}

// ==========================================================
// Escape HTML
// ==========================================================

function escapeHTML(
    value
) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";
    }

    return String(
        value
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

// ==========================================================
// Global Functions
// ==========================================================

window.loadPredictions =
    loadPredictions;

window.refreshPredictions =
    refreshPredictions;

window.searchPredictions =
    searchPredictions;

window.showPredictionDetails =
    showPredictionDetails;

window.handlePredictionUpdate =
    handlePredictionUpdate;

window.drawPredictionChart =
    drawPredictionChart;

window.drawRiskChart =
    drawRiskChart;

// ==========================================================
// Ready
// ==========================================================

console.log(
    "===================================================="
);

console.log(
    "SecureGuard AI Predictions Module Loaded"
);

console.log(
    "SHAP TreeExplainer frontend integration enabled"
);

console.log(
    "Risk classification:"
);

console.log(
    "Risk Score < 50 = TRUSTED"
);

console.log(
    "Risk Score 50-69.99 = VERIFIED"
);

console.log(
    "Risk Score >= 70 = HIGH RISK"
);

console.log(
    "SHAP relevant features:"
);

console.log(
    "amount | lat | category | merchant | long "
);

console.log(
    "Click any prediction row to view details."
);

console.log(
    "===================================================="
);