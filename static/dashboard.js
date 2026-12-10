let dashboardData = null;

async function loadDashboard() {
    const response = await fetch(
        `/api/visualize/${FILE_ID}`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                chart_type: "histogram"
            })
        }
    );

    const data = await response.json();

    if (!response.ok) {
        alert(data.error || "Unable to load dashboard.");
        return;
    }

    dashboardData = data;

    document.getElementById("rows").textContent =
        data.stats.rows.toLocaleString();

    document.getElementById("columns").textContent =
        data.stats.columns;

    document.getElementById("missing").textContent =
        data.stats.missing_values;

    const health = data.stats.rows * data.stats.columns > 0
        ? Math.round(
            100 * (
                1 - data.stats.missing_values /
                (data.stats.rows * data.stats.columns)
            )
        )
        : 0;

    document.getElementById("health").textContent =
        `${health}%`;

    populateColumns(data);
    populateRecommendations(data.recommendations);

    await generateChart();
}

function populateColumns(data) {
    const xSelect = document.getElementById("xColumn");
    const ySelect = document.getElementById("yColumn");
    const filterSelect = document.getElementById("filterColumn");

    xSelect.innerHTML = "";
    ySelect.innerHTML = "";
    filterSelect.innerHTML = '<option value="">No Filter</option>';

    data.column_names.forEach(column => {
        xSelect.add(new Option(column, column));
        ySelect.add(new Option(column, column));
        filterSelect.add(new Option(column, column));
    });

    if (data.numeric_columns.length) {
        xSelect.value = data.numeric_columns[0];
    }

    if (data.numeric_columns.length > 1) {
        ySelect.value = data.numeric_columns[1];
    } else if (data.numeric_columns.length) {
        ySelect.value = data.numeric_columns[0];
    }

    updateFilterValues();
}

function updateFilterValues() {
    const column = document.getElementById("filterColumn").value;
    const valuesSelect = document.getElementById("filterValue");

    valuesSelect.innerHTML = '<option value="">All Values</option>';

    if (!column || !dashboardData) return;

    const values = [
        ...new Set(
            dashboardData.column_names.includes(column)
                ? []
                : []
        )
    ];

    // Values are populated from the dataset API below.
    loadFilterValues(column);
}

async function loadFilterValues(column) {
    const response = await fetch(`/api/filter-values/${FILE_ID}?column=${encodeURIComponent(column)}`);
    if (!response.ok) return;

    const data = await response.json();
    const select = document.getElementById("filterValue");

    select.innerHTML = '<option value="">All Values</option>';

    data.values.forEach(value => {
        select.add(new Option(value, value));
    });
}

async function generateChart() {
    const chartType = document.getElementById("chartType").value;
    const x = document.getElementById("xColumn").value;
    const y = document.getElementById("yColumn").value;
    const filterColumn = document.getElementById("filterColumn").value;
    const filterValue = document.getElementById("filterValue").value;

    const response = await fetch(
        `/api/visualize/${FILE_ID}`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                chart_type: chartType,
                x: x,
                y: y,
                filter_column: filterColumn,
                filter_value: filterValue
            })
        }
    );

    const data = await response.json();

    if (!response.ok) {
        alert(data.error || "Chart generation failed.");
        return;
    }

    dashboardData = data;

    Plotly.react(
        "chart",
        JSON.parse(data.chart).data,
        JSON.parse(data.chart).layout,
        {
            responsive: true,
            displaylogo: false
        }
    );
}

function populateRecommendations(recommendations) {
    const container = document.getElementById("recommendations");

    container.innerHTML = "";

    recommendations.forEach(item => {
        const button = document.createElement("button");

        button.textContent = item.title;

        button.onclick = () => {
            document.getElementById("chartType").value = item.type;

            if (item.x) {
                document.getElementById("xColumn").value = item.x;
            }

            if (item.y) {
                document.getElementById("yColumn").value = item.y;
            }

            generateChart();
        };

        container.appendChild(button);
    });
}

document.getElementById("filterColumn").addEventListener(
    "change",
    updateFilterValues
);

document.getElementById("filterValue").addEventListener(
    "change",
    generateChart
);

loadDashboard();