const backendUrl = "http://127.0.0.1:8000";

// Status
document.getElementById("statusBtn").addEventListener("click", async () => {
    const statusEl = document.getElementById("status");
    statusEl.innerText = "Checking...";
    try {
        const res = await fetch(`${backendUrl}/status`);
        const data = await res.json();
        statusEl.innerText = data.ready ? "✅ Backend OK" : "❌ Backend not ready";
    } catch (err) {
        statusEl.innerText = "❌ Cannot reach backend";
    }
});

// Upload CSV
document.getElementById("uploadBtn").addEventListener("click", async () => {
    const fileInput = document.getElementById("fileInput");
    const resultEl = document.getElementById("uploadResult");

    if (!fileInput.files.length) {
        alert("Please select a CSV file first!");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    resultEl.innerText = "Uploading...";

    try {
        const res = await fetch(`${backendUrl}/upload-log`, {
            method: "POST",
            body: formData
        });
        const data = await res.json();
        resultEl.innerText = JSON.stringify(data, null, 2);
    } catch (err) {
        resultEl.innerText = "❌ Upload failed: " + err;
    }
});

// Diagnose
document.getElementById("diagnoseBtn").addEventListener("click", async () => {
    const query = document.getElementById("queryInput").value.trim();
    const resultEl = document.getElementById("diagnosisResult");

    resultEl.innerText = "Running diagnosis...";

    try {
        let res, data;
        if (!query) {
            res = await fetch(`${backendUrl}/demo`);
            data = await res.json();
        } else {
            res = await fetch(`${backendUrl}/diagnose`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ query })
            });
            data = await res.json();
        }
        resultEl.innerText = JSON.stringify(data, null, 2);
    } catch (err) {
        resultEl.innerText = "❌ Diagnosis failed: " + err;
    }
});
