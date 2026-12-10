let currentFileId = null;


// ----------------------------------
// PHASE 1: DATASET UPLOAD
// PHASE 2: DASHBOARD REDIRECT
// ----------------------------------

async function uploadDataset() {
    const fileInput = document.getElementById("fileInput");
    const status = document.getElementById("status");

    if (!fileInput.files.length) {
        status.textContent = "Please select a dataset.";
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    status.textContent = "Analyzing dataset...";

    try {
        const response = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Upload failed.");
        }

        currentFileId = data.file_id;

        if (!currentFileId) {
            throw new Error("File ID was not returned by the server.");
        }

        // Open Phase 2 visualization dashboard
        window.location.href = `/dashboard/${currentFileId}`;

    } catch (error) {
        status.textContent = error.message;
    }
}


// ----------------------------------
// PHASE 1: DATASET PREVIEW TABLE
// ----------------------------------

function renderTable(data) {
    const table = document.getElementById("previewTable");

    if (!data.length) {
        table.innerHTML = "";
        return;
    }

    const columns = Object.keys(data[0]);

    let html = "<thead><tr>";

    columns.forEach(column => {
        html += `<th>${escapeHTML(column)}</th>`;
    });

    html += "</tr></thead><tbody>";

    data.forEach(row => {
        html += "<tr>";

        columns.forEach(column => {
            html += `<td>${escapeHTML(row[column])}</td>`;
        });

        html += "</tr>";
    });

    html += "</tbody>";

    table.innerHTML = html;
}


// ----------------------------------
// HTML ESCAPE FUNCTION
// ----------------------------------

function escapeHTML(value) {
    const div = document.createElement("div");

    div.textContent = String(value ?? "");

    return div.innerHTML;
}


// ----------------------------------
// PHASE 1: DATA CLEANING
// ----------------------------------

async function cleanDataset() {
    if (!currentFileId) {
        return;
    }

    try {
        const response = await fetch(
            `/api/clean/${currentFileId}`,
            {
                method: "POST"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Cleaning failed.");
        }

        document.getElementById("results").textContent =
            `${data.message}. Rows before: ${data.before_rows}, after: ${data.after_rows}.`;

    } catch (error) {
        document.getElementById("results").textContent =
            error.message;
    }
}


// ----------------------------------
// PHASE 1: AUTOMATED DATA ANALYSIS
// ----------------------------------

async function analyzeDataset() {
    if (!currentFileId) {
        return;
    }

    try {
        const response = await fetch(
            `/api/analyze/${currentFileId}`
        );

        const data = await response.json();

        const results = document.getElementById("results");

        results.innerHTML = "";

        if (!response.ok || data.error) {
            results.textContent =
                data.error || "Analysis failed.";

            return;
        }

        data.insights.forEach(insight => {
            const card = document.createElement("div");

            const heading = document.createElement("h3");

            heading.textContent = insight.column;

            const content = document.createElement("p");

            content.textContent = Object.entries(insight)
                .filter(([key]) => key !== "column")
                .map(([key, value]) => `${key}: ${value}`)
                .join(" | ");

            card.appendChild(heading);

            card.appendChild(content);

            results.appendChild(card);
        });

    } catch (error) {
        document.getElementById("results").textContent =
            error.message;
    }
}