// ==========================================================
// SecureGuard AI - 404 Page
// Part 1
// ==========================================================

console.log(

    "404 Page Loaded"

);

// ==========================================================
// Global Elements
// ==========================================================

let goBackButton;

let dashboardButton;

let errorCard;

let errorNumber;

// ==========================================================
// Initialize
// ==========================================================

document.addEventListener(

    "DOMContentLoaded",

    () => {

        initialize404();

    }

);

function initialize404() {

    goBackButton =

        document.getElementById(

            "goBackButton"

        );

    dashboardButton =

        document.querySelector(

            ".btn-primary"

        );

    errorCard =

        document.querySelector(

            ".not-found-card"

        );

    errorNumber =

        document.querySelector(

            ".error-number"

        );

    registerEvents();

    initializeParallax();

}

// ==========================================================
// Register Events
// ==========================================================

function registerEvents() {

    // ------------------------------------------
    // Go Back
    // ------------------------------------------

    goBackButton?.addEventListener(

        "click",

        () => {

            if (

                history.length > 1

            ) {

                history.back();

            }

            else {

                window.location.href =

                    "index.html";

            }

        }

    );

    // ------------------------------------------
    // Dashboard
    // ------------------------------------------

    dashboardButton?.addEventListener(

        "click",

        event => {

            event.preventDefault();

            window.location.href =

                "dashboard.html";

        }

    );

    // ------------------------------------------
    // Keyboard Shortcuts
    // ------------------------------------------

    document.addEventListener(

        "keydown",

        event => {

            switch (

            event.key

            ) {

                case "Escape":

                    window.location.href =

                        "index.html";

                    break;

                case "Enter":

                    window.location.href =

                        "dashboard.html";

                    break;

                case "Backspace":

                    if (

                        history.length > 1

                    ) {

                        history.back();

                    }

                    break;

            }

        }

    );

}

// ==========================================================
// Mouse Parallax
// ==========================================================

function initializeParallax() {

    document.addEventListener(

        "mousemove",

        event => {

            if (

                !errorCard

            ) {

                return;

            }

            const x =

                (event.clientX /

                    window.innerWidth -

                    0.5) * 20;

            const y =

                (event.clientY /

                    window.innerHeight -

                    0.5) * 20;

            errorCard.style.transform =

                `rotateY(${x}deg)
                 rotateX(${-y}deg)`;

        }

    );

}
// ==========================================================
// Floating Animation
// ==========================================================

window.addEventListener(

    "load",

    () => {

        errorCard?.classList.add(

            "loaded"

        );

        animate404();

        show404Toast();

    }

);

// ==========================================================
// Animate 404 Number
// ==========================================================

function animate404() {

    if (

        !errorNumber

    ) {

        return;

    }

    setInterval(

        () => {

            errorNumber.animate(

                [

                    {

                        transform:

                            "translateY(0px)"

                    },

                    {

                        transform:

                            "translateY(-8px)"

                    },

                    {

                        transform:

                            "translateY(0px)"

                    }

                ],

                {

                    duration: 1800,

                    easing: "ease-in-out"

                }

            );

        },

        2200

    );

}

// ==========================================================
// Toast Notification
// ==========================================================

function show404Toast() {

    if (

        typeof showToast !==

        "function"

    ) {

        return;

    }

    showToast(

        "404 Error",

        "The page you requested does not exist.",

        "warning"

    );

}

// ==========================================================
// Auto Reset Transform
// ==========================================================

document.addEventListener(

    "mouseleave",

    () => {

        if (

            errorCard

        ) {

            errorCard.style.transform =

                "";

        }

    }

);

// ==========================================================
// Public API
// ==========================================================

window.notFound = {

    initialize:

        initialize404,

    goHome() {

        window.location.href =

            "dashboard.html";

    },

    goBack() {

        history.back();

    }

};

// ==========================================================
// Ready
// ==========================================================

console.log(

    "SecureGuard AI 404 Page Ready"

);