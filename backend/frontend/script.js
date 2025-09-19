async function checkStatus() {
  const res = await fetch("/status");
  const data = await res.json();
  document.getElementById("status").innerText = data.ready ? "✅ Backend Ready" : "❌ Not Ready";
}

async function uploadLog() {
  const fileInput = document.getElementById("logFile");
  if (!fileInput.files.length) {
    alert("Please select a file first.");
    return;
  }
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  const res = await fetch("/upload-log", { method: "POST", body: formData });
  const data = await res.json();
  document.getElementById("output").textContent = JSON.stringify(data, null, 2);
}

async function diagnose() {
  const query = document.getElementById("query").value;
  if (!query) {
    alert("Enter a query first.");
    return;
  }

  const res = await fetch("/diagnose", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });

  const data = await res.json();
  document.getElementById("output").textContent = JSON.stringify(data, null, 2);
}
