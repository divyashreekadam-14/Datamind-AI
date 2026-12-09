let currentFileId = null;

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
            throw new Error(data.error);
        }

        currentFileId = data.file_id;

        document.getElementById("dashboard").hidden = false;

        document.getElementById("rows").textContent =
            data.profile.rows;

        document.getElementById("columns").textContent =
            data.profile.columns;

        document.getElementById("duplicates").textContent =
            data.profile.duplicate_rows;

        renderTable(data.preview);

        status.textContent = data.message;

    } catch (error) {
        status.textContent = error.message;
    }
}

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

function escapeHTML(value) {
    const div = document.createElement("div");
    div.textContent = String(value ?? "");
    return div.innerHTML;
}

async function cleanDataset() {
    if (!currentFileId) return;

    const response = await fetch(
        `/api/clean/${currentFileId}`,
        { method: "POST" }
    );

    const data = await response.json();

    document.getElementById("results").textContent =
        data.message
        ? `${data.message}. Rows before: ${data.before_rows}, after: ${data.after_rows}.`
        : data.error;
}

async function analyzeDataset() {
    if (!currentFileId) return;

    const response = await fetch(
        `/api/analyze/${currentFileId}`
    );

    const data = await response.json();

    const results = document.getElementById("results");

    results.innerHTML = "";

    if (data.error) {
        results.textContent = data.error;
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
}