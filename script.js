// setup all the features and their unique values
const fieldConfigs = {
    time_period: {
        label: "Time Period",
        type: "select",
        options: generateRange(1, 11)
    },
    property_type_x: {
        label: "Property Type",
        type: "select",
        options: [
            "Apartment",
            "Detached house",
            "Other flats",
            "Semi detached house",
            "Terrace house"
        ]
    },
    bedrooms_num: {
        label: "Bedrooms",
        type: "select",
        options: [1.0, 1.5, 2.0, 3.0, 4.0]
    },
    is_county_aggregate_x: {
        label: "County Aggregate",
        type: "checkbox"
    },
    year_y: {
        label: "Year",
        type: "select",
        options: generateRange(2020, 2025)
    },
    half_y: {
        label: "Which half of the Year",
        type: "select",
        options: generateRange(1, 2)
    },
    province_y: {
        label: "Province",
        type: "select",
        options: [
            "Connacht",
            "Leinster",
            "Munster",
            "Ulster"
        ]
    },
    area_y: {
        label: "Area",
        type: "select",
        options: [
            "Carlow",
            "Cavan",
            "Clare",
            "Cork",
            "Donegal",
            "Dublin",
            "Galway",
            "Kerry",
            "Kildare",
            "Kilkenny",
            "Laois",
            "Leitrim",
            "Limerick",
            "Longford",
            "Louth",
            "Mayo",
            "Meath",
            "Monaghan",
            "Offaly",
            "Roscommon",
            "Sligo",
            "Tipperary",
            "Waterford",
            "Westmeath",
            "Wexford",
            "Wicklow"
        ]
    },
    is_city_y: {
        label: "Is City?",
        type: "checkbox"
    }
}

function buildForm() {
    const form = document.getElementById("prediction-form");
    if (!form) return;
    
    Object.entries(fieldConfigs).forEach(([fieldName, config]) => {
        const wrapper = document.createElement("div");
        wrapper.className = "field-group";

        const label = document.createElement("label");
        label.htmlFor = fieldName;
        label.textContent = config.label || fieldName;

        let input;

        if (config.type === "select") {
            label.className = "field-label";
            input = document.createElement("select");
            input.className = "field-select";
            input.name = fieldName;
            input.id = fieldName;
            input.required = true;

            config.options.forEach((opt) => {
                const option = document.createElement("option");
                option.value = opt;
                option.textContent = opt;
                input.appendChild(option);
            });
        }
        else if (config.type === "number") {
            label.className = "field-label";
            input = document.createElement("input");
            input.className = "field-input";
            input.type = "number";
            input.name = fieldName;
            input.id = fieldName;
            input.required = true;
            if (config.min !== undefined) input.min = config.min;
            if (config.max !== undefined) input.max = config.max;
            if (config.step !== undefined) input.step = config.step;
        }
        else if (config.type === "checkbox") {
            label.className = "field-label field-label--checkbox";
            input = document.createElement("input");
            input.className = "field-checkbox";
            input.type = "checkbox";
            input.name = fieldName;
            input.id = fieldName;
            wrapper.appendChild(input);
            wrapper.appendChild(label);
            form.appendChild(wrapper);
            return;
        }

        wrapper.appendChild(label);
        wrapper.appendChild(input);
        form.appendChild(wrapper);
    });

    const submitBtn = document.createElement("button");
    submitBtn.type = "submit";
    submitBtn.className = "btn-submit";
    submitBtn.id = "submit-btn";
    submitBtn.textContent = "Predict Rent";
    form.appendChild(submitBtn);
}
function normalizePayload(form, formData) {
    const payload = {};
    Object.entries(fieldConfigs).forEach(([key, config]) => {
        const element = form.elements[key];
        if (config.type === "checkbox") {
            payload[key] = Boolean(element && element.checked);
            return;
        }

        const rawValue = formData.get(key);
        if (config.type === "number") {
            payload[key] = rawValue === "" || rawValue === null ? null : Number(rawValue);
        }
        else if (config.type === "select" && typeof config.options[0] === "number") {
            payload[key] = Number(rawValue);
        }
        else {
            payload[key] = rawValue;
        }
    });
    return payload;
}

function renderStatus(message, isError = false, isLoading = false) {
    const resultDiv = document.getElementById("results");
    if (!resultDiv) return;
    
    // Clear previous state classes
    resultDiv.className = "result";
    
    if (isLoading) {
        resultDiv.classList.add("result--loading", "result--visible");
        resultDiv.innerHTML = `<span class="spinner" aria-hidden="true"></span><span class="result__text">${message}</span>`;
    } else if (isError) {
        resultDiv.classList.add("result--error", "result--visible");
        resultDiv.innerHTML = `<span class="result__text">${message}</span>`;
    } else {
        resultDiv.classList.add("result--success", "result--visible");
        resultDiv.innerHTML = `<span class="result__text">${message}</span>`;
    }
}

async function handleSubmit(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const submitBtn = document.getElementById("submit-btn");
    const formData = new FormData(form);
    const payload = normalizePayload(form, formData);
    if (submitBtn) submitBtn.disabled = true;
    renderStatus("Calculating predicted rent...", false, true);
    
    // Log payload for debugging
    console.log("Sending payload:", payload);
    
    try {
        const response = await fetch("http://localhost:8000/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        
        let data = null;
        let responseText = "";
        try {
            responseText = await response.text();
            console.log("Raw response:", responseText);
            data = responseText ? JSON.parse(responseText) : null;
        } catch (e) {
            console.error("Failed to parse response:", e);
            data = null;
        }
        
        // If response is OK but we couldn't parse JSON, treat as error
        if (response.ok && data === null && responseText) {
            renderStatus(`Error: Server returned invalid response: ${responseText.substring(0, 200)}`, true, false);
            console.error("Invalid JSON response:", responseText);
            return;
        }
        
        if (!response.ok) {
            let detail = `Request failed with status ${response.status}`;
            if (data && data.detail) {
                detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
            } else if (responseText) {
                detail = responseText;
            }
            renderStatus(`Error (${response.status}): ${detail}`, true, false);
            console.error("Server error:", detail);
            return;
        }
        
        // Handle null data or missing Results field
        if (!data) {
            renderStatus("Error: Empty or invalid response from server", true, false);
            console.error("No data received, responseText:", responseText);
            return;
        }
        
        const predictedRent = data.Results || data.prediction;
        if (predictedRent !== undefined && predictedRent !== null) {
            renderStatus(`Estimated Rent: €${predictedRent.toFixed(2)}`, false, false);
        }
        else {
            renderStatus("Prediction succeeded, but no rent value was returned.", true, false);
            console.warn("Unexpected response format - missing Results/prediction:", data);
        }
    }
    catch (error) {
        const errorMsg = `Network or client error: ${error.message}`;
        renderStatus(errorMsg, true, false);
        console.error("Fetch error:", error);
    }
    finally {
        if (submitBtn) submitBtn.disabled = false;
    }
}

document.addEventListener("DOMContentLoaded", () => {
    buildForm();
    const form = document.getElementById("prediction-form");
    if (form) {
        form.addEventListener("submit", handleSubmit);
    }
});

function generateRange(start, end) {
    const result = [];
    for (let i = start; i <= end; i++) {
        result.push(i);
    }
    return result;
}
