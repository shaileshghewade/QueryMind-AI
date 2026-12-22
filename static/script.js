// ========================================
// 1. DOM ELEMENTS
// ========================================

const byId = id => document.getElementById(id);

const canvas = byId("data-orbit");
const ctx = canvas.getContext("2d");

const question = byId("question");
const form = byId("query-form");
const status = byId("query-status");
const run = byId("run");

const heroSection = document.querySelector(".hero");
const workspaceSection = byId("workspace");
const resultsSection = byId("results");
const historySection = byId("history");

const mainContainer = document.querySelector("main");

const reduced = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
);

let latest = null;
let history = [];


// ========================================
// 2. AI ENGINE ANIMATION
// ========================================

function drawOrbit(time = 0) {

    const width = canvas.clientWidth;
    const height = canvas.clientHeight;

    // Skip animation if Workspace is hidden

    if (width === 0 || height === 0) {
        return;
    }

    const ratio = Math.min(
        window.devicePixelRatio || 1,
        1.5
    );

    if (
        canvas.width !== Math.round(width * ratio) ||
        canvas.height !== Math.round(height * ratio)
    ) {

        canvas.width = Math.round(width * ratio);
        canvas.height = Math.round(height * ratio);

    }

    ctx.setTransform(
        ratio, 0, 0, ratio, 0, 0
    );

    ctx.clearRect(0, 0, width, height);

    const cx = width / 2;
    const cy = height / 2;

    const radius = Math.min(
        width * 0.39,
        height * 0.46
    );

    const t = reduced.matches ? 0 : time / 1000;


    // Create orbital rings

    for (let ring = 0; ring < 6; ring++) {

        const angle =
            ring * Math.PI / 6 + t * 0.035;

        ctx.save();

        ctx.translate(cx, cy);
        ctx.rotate(angle);

        ctx.strokeStyle =
            "rgba(177, 194, 218, 0.23)";

        ctx.lineWidth = 0.8;

        ctx.beginPath();

        ctx.ellipse(
            0,
            0,
            radius,
            radius * 0.44,
            0,
            0,
            Math.PI * 2
        );

        ctx.stroke();


        // Create moving particles

        for (let j = 0; j < 3; j++) {

            const a =
                t * (0.45 + ring * 0.055)
                + j * 2.1
                + ring;

            ctx.fillStyle =
                j === 0 ? "#e7edf7" : "#8194b3";

            ctx.shadowColor = "#c4d8ff";

            ctx.shadowBlur =
                j === 0 ? 12 : 4;

            ctx.beginPath();

            ctx.arc(
                radius * Math.cos(a),
                radius * 0.44 * Math.sin(a),
                j === 0 ? 2.6 : 1.4,
                0,
                Math.PI * 2
            );

            ctx.fill();

        }

        ctx.restore();

    }

}


// ========================================
// 3. ANIMATION CONTROLLER
// ========================================

let animationId;

function animate(time) {

    if (!document.hidden && !heroSection.hidden) {

        drawOrbit(time);

    }

    if (!reduced.matches) {

        animationId =
            requestAnimationFrame(animate);

    }

}


function motion() {

    cancelAnimationFrame(animationId);

    if (reduced.matches) {

        drawOrbit();

    } else {

        animationId =
            requestAnimationFrame(animate);

    }

}

motion();

reduced.addEventListener("change", motion);

window.addEventListener("resize", () => {

    drawOrbit();

});


// ========================================
// 4. DATABASE SCHEMA INFORMATION
// ========================================

const databaseTables = [

    {
        name: "departments",

        columns: [
            ["department_id", "INTEGER", "PK"],
            ["name", "TEXT", ""],
            ["location", "TEXT", ""]
        ]
    },

    {
        name: "employees",

        columns: [
            ["employee_id", "INTEGER", "PK"],
            ["name", "TEXT", ""],
            ["salary", "REAL", ""],
            ["job_role", "TEXT", ""],
            ["hire_date", "TEXT", ""],
            ["department_id", "INTEGER", "FK"]
        ]
    },

    {
        name: "projects",

        columns: [
            ["project_id", "INTEGER", "PK"],
            ["name", "TEXT", ""],
            ["budget", "REAL", ""],
            ["department_id", "INTEGER", "FK"]
        ]
    }

];


// ========================================
// 5. CREATE SCHEMA PAGE
// ========================================

const schemaPage = document.createElement("section");

schemaPage.id = "schema-page";

schemaPage.className =
    "workspace separate-view";


// Calculate total columns

const totalColumns = databaseTables.reduce(

    (total, table) =>
        total + table.columns.length,

    0

);


// Generate database table cards

const schemaCards = databaseTables.map(table => {

    const rows = table.columns.map(column => {

        const [name, type, key] = column;

        let keyLabel = "—";

        if (key === "PK") {

            keyLabel =
                '<span class="schema-key pk">PK</span>';

        }

        if (key === "FK") {

            keyLabel =
                '<span class="schema-key fk">FK</span>';

        }

        return `
            <tr>
                <td class="column-name">${name}</td>

                <td class="column-type">${type}</td>

                <td>${keyLabel}</td>
            </tr>
        `;

    }).join("");


    return `
        <article class="schema-card">

            <div class="schema-card-header">

                <div>

                    <h3>${table.name}</h3>

                    <span>
                        ${table.columns.length} columns
                    </span>

                </div>

                <span class="table-symbol">▦</span>

            </div>


            <div class="schema-table-scroll">

                <table class="schema-data-table">

                    <thead>

                        <tr>
                            <th>Column</th>
                            <th>Type</th>
                            <th>Key</th>
                        </tr>

                    </thead>

                    <tbody>
                        ${rows}
                    </tbody>

                </table>

            </div>

        </article>
    `;

}).join("");


// Complete Schema page layout

schemaPage.innerHTML = `

    <div class="schema-page-heading">

        <div>

            <h2>Database Schema</h2>

            <p>
                Explore your database structure,
                columns and relationships.
            </p>

        </div>

        <div class="schema-database-label">
            SQLite Database
        </div>

    </div>


    <!-- Database Overview -->

    <div class="schema-overview">

        <div class="schema-stat">

            <span>Total Tables</span>

            <strong>
                ${databaseTables.length}
            </strong>

        </div>


        <div class="schema-stat">

            <span>Total Columns</span>

            <strong>
                ${totalColumns}
            </strong>

        </div>


        <div class="schema-stat">

            <span>Relationships</span>

            <strong>2</strong>

        </div>

    </div>


    <!-- Database Tables -->

    <div class="schema-section-heading">

        <h3>Database Tables</h3>

        <span>Primary & Foreign Keys</span>

    </div>


    <div class="schema-grid">

        ${schemaCards}

    </div>


    <!-- Table Relationships -->

    <section class="relationship-panel">

        <h3>Table Relationships</h3>

        <div class="relationship-diagram">


            <div class="relationship-node">

                <strong>employees</strong>

                <span>department_id</span>

                <small>Foreign Key</small>

            </div>


            <div class="relationship-connector">

                <span>Many-to-one</span>

                <div class="relationship-line">
                    ⟶
                </div>

            </div>


            <div class="relationship-node parent-node">

                <strong>departments</strong>

                <span>department_id</span>

                <small>Primary Key</small>

            </div>


            <div class="relationship-connector">

                <span>One-to-many</span>

                <div class="relationship-line">
                    ⟶
                </div>

            </div>


            <div class="relationship-node">

                <strong>projects</strong>

                <span>department_id</span>

                <small>Foreign Key</small>

            </div>

        </div>


        <div class="relationship-legend">

            <span>

                <span class="schema-key pk">
                    PK
                </span>

                Primary Key

            </span>


            <span>

                <span class="schema-key fk">
                    FK
                </span>

                Foreign Key

            </span>

        </div>

    </section>

`;

mainContainer.appendChild(schemaPage);


// ========================================
// 6. NAVIGATION AND SEPARATE VIEWS
// ========================================

let activeView = "workspace";


function showView(view, scroll = true) {

    activeView = view;


    // Hide all sections

    heroSection.hidden = true;

    workspaceSection.hidden = true;

    resultsSection.hidden = true;

    schemaPage.hidden = true;

    historySection.hidden = true;


    // Display selected section

    if (view === "workspace") {

        heroSection.hidden = false;

        workspaceSection.hidden = false;

        resultsSection.hidden = false;

        drawOrbit();

    } else if (view === "schema") {

        schemaPage.hidden = false;

    } else if (view === "history") {

        historySection.hidden = false;

    }


    // Highlight active navigation

    document.querySelectorAll(".nav-link")

        .forEach(link => {

            const isActive =
                link.getAttribute("href") === "#" + view;

            link.classList.toggle(
                "active",
                isActive
            );

            if (isActive) {

                link.setAttribute(
                    "aria-current",
                    "page"
                );

            } else {

                link.removeAttribute(
                    "aria-current"
                );

            }

        });


    // Scroll to top

    if (scroll) {

        window.scrollTo({

            top: 0,

            behavior: "instant"

        });

    }

}


// Navigate between pages

function navigateTo(view, scroll = true) {

    if (window.location.hash !== "#" + view) {

        window.history.pushState(

            null,

            "",

            "#" + view

        );

    }

    showView(view, scroll);

}


// Navigation click events

document.querySelectorAll(".nav-link")

    .forEach(link => {

        link.addEventListener("click", event => {

            event.preventDefault();

            const view = link

                .getAttribute("href")

                .substring(1);

            navigateTo(view);

        });

    });


// QueryMind logo

document.querySelector(".brand").addEventListener(

    "click",

    event => {

        event.preventDefault();

        navigateTo("workspace");

    }

);


// Restore current view

function restoreView() {

    const currentView =
        window.location.hash.substring(1);

    const validViews = [

        "workspace",

        "schema",

        "history"

    ];

    if (validViews.includes(currentView)) {

        showView(currentView);

    } else {

        showView("workspace", false);

    }

}


// Browser Back and Forward support

window.addEventListener(
    "popstate",
    restoreView
);

window.addEventListener(
    "hashchange",
    restoreView
);


// ========================================
// 7. SUGGESTED QUESTIONS
// ========================================

function reuse(text) {

    navigateTo("workspace", false);

    question.value = text;

    question.focus();

    workspaceSection.scrollIntoView({

        behavior: reduced.matches

            ? "auto"

            : "smooth"

    });

}


document.querySelectorAll(".example")

    .forEach(button => {

        button.addEventListener("click", () => {

            reuse(button.dataset.question);

        });

    });


// ========================================
// 8. LOAD QUERY HISTORY
// ========================================

try {

    history = JSON.parse(

        sessionStorage.getItem("qm-history") || "[]"

    );

    if (!Array.isArray(history)) {

        history = [];

    }

} catch {

    history = [];

}


// ========================================
// 9. RENDER QUERY HISTORY
// ========================================

function renderHistory() {

    const list = byId("history-list");

    list.replaceChildren();


    // Empty history

    if (!history.length) {

        const message = document.createElement("p");

        message.textContent =
            "Completed queries will appear here.";

        list.append(message);

        return;

    }


    // Display history items

    history.forEach(item => {

        const row = document.createElement("div");

        row.className = "history-row";


        const description =
            document.createElement("div");


        const title = document.createElement("p");

        title.textContent = item.question;


        const metadata =
            document.createElement("small");

        metadata.textContent = item.provider;


        description.append(

            title,

            metadata

        );


        const button =
            document.createElement("button");

        button.type = "button";

        button.className = "secondary";

        button.textContent = "Reuse";


        button.addEventListener("click", () => {

            reuse(item.question);

        });


        row.append(

            description,

            button

        );

        list.append(row);

    });

}


// ========================================
// 10. SAVE AND CLEAR HISTORY
// ========================================

function saveHistory() {

    try {

        sessionStorage.setItem(

            "qm-history",

            JSON.stringify(history)

        );

    } catch {

        // Browser storage is unavailable.

    }

    renderHistory();

}


byId("clear-history").addEventListener(

    "click",

    () => {

        history = [];

        saveHistory();

    }

);


// ========================================
// 11. DISPLAY QUERY RESULTS
// ========================================

function renderResult(result) {

    latest = result;

    byId("empty").hidden = true;

    byId("result-content").hidden = false;


    // Result metrics

    byId("provider").textContent =
        result.provider;

    byId("row-count").textContent =
        result.rows.length;

    byId("elapsed").textContent =

        (result.elapsed_ms / 1000)

            .toFixed(2) + "s";


    // Generated SQL and explanation

    byId("sql").textContent =

        result.sql || "No SQL generated";

    byId("explanation").textContent =
        result.explanation;


    // Create result table

    const table = byId("result-table");

    table.replaceChildren();


    // Create table headers

    const head = table

        .createTHead()

        .insertRow();


    result.columns.forEach(value => {

        const th = document.createElement("th");

        th.textContent = value;

        head.append(th);

    });


    // Create table rows

    const body = table.createTBody();


    result.rows.forEach(row => {

        const tr = body.insertRow();

        row.forEach(value => {

            const cell = tr.insertCell();

            cell.textContent =

                value === null

                    ? "NULL"

                    : String(value);

        });

    });


    // Enable or disable result actions

    byId("download").disabled = !result.sql;

    byId("copy-sql").disabled = !result.sql;

}


// ========================================
// 12. GENERATE AND EXECUTE SQL
// ========================================

form.addEventListener(

    "submit",

    async event => {

        event.preventDefault();

        const text = question.value.trim();

        if (!text || run.disabled) {

            return;

        }


        // Loading state

        run.disabled = true;

        run.textContent = "Analyzing...";

        status.textContent =

            "Generating SQL and retrieving results...";


        latest = null;

        byId("result-content").hidden = true;

        byId("empty").hidden = false;


        try {

            const response = await fetch(

                "/api/query",

                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        question: text
                    })
                }

            );


            const result = await response.json();


            if (!response.ok) {

                throw new Error(

                    result.error ||
                    "Unable to run query."

                );

            }


            // Display returned data

            renderResult(result);


            status.textContent = result.sql

                ? "Query completed."

                : "No SQL query was generated.";


            // Save successful queries

            if (result.sql) {

                history.unshift({

                    question: text,

                    provider: result.provider

                });


                // Keep latest 10 queries

                history = history.slice(0, 10);

                saveHistory();

            }


            // Scroll only when Workspace is active

            if (activeView === "workspace") {

                resultsSection.scrollIntoView({

                    behavior: reduced.matches

                        ? "auto"

                        : "smooth"

                });

            }

        } catch (error) {

            status.textContent =

                error.message ||
                "Unable to connect. Please try again.";

        } finally {

            run.disabled = false;

            run.textContent = "Run Query →";

        }

    }

);


// ========================================
// 13. COPY GENERATED SQL
// ========================================

byId("copy-sql").addEventListener(

    "click",

    async () => {

        if (!latest?.sql) {

            return;

        }

        try {

            await navigator.clipboard.writeText(

                latest.sql

            );

            byId("copy-sql").textContent =

                "Copied!";


            setTimeout(() => {

                byId("copy-sql").textContent =

                    "Copy";

            }, 1500);

        } catch {

            byId("copy-sql").textContent =

                "Copy failed";


            setTimeout(() => {

                byId("copy-sql").textContent =

                    "Copy";

            }, 1500);

        }

    }

);


// ========================================
// 14. FORMAT CSV VALUES
// ========================================

function csvCell(value) {

    let text =

        value == null ? "" : String(value);


    // Reduce spreadsheet formula injection risk

    if (

        typeof value === "string" &&

        /^[\s]*[=+\-@\t\r\n]/.test(text)

    ) {

        text = "'" + text;

    }


    // Escape quotation marks

    return '"' +

        text.replaceAll('"', '""') +

        '"';

}


// ========================================
// 15. DOWNLOAD CSV
// ========================================

byId("download").addEventListener(

    "click",

    () => {

        if (!latest?.sql) {

            return;

        }


        const csv = [

            latest.columns,

            ...latest.rows

        ]

            .map(row =>

                row.map(csvCell).join(",")

            )

            .join("\r\n");


        const file = new Blob(

            [csv],

            {
                type: "text/csv;charset=utf-8"
            }

        );


        const url = URL.createObjectURL(file);


        const link = document.createElement("a");

        link.href = url;

        link.download = "query_results.csv";

        link.click();


        setTimeout(() => {

            URL.revokeObjectURL(url);

        }, 1000);

    }

);


// ========================================
// 16. INITIALIZE APPLICATION
// ========================================

renderHistory();

restoreView();