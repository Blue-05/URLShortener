async function shorten() {
    const url = document.getElementById("urlInput").value;
    const alias = document.getElementById("aliasInput").value;

    // Build request body
    let payload = {
        url: url
    };

    // Only send alias if the user entered one
    if (alias.trim() !== "") {
        payload.alias = alias.trim();
    }

    const response = await fetch("/api/shorten", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
    });

    const data = await response.json();

    if (!response.ok) {
        document.getElementById("result").innerText =
            data.detail || "Something went wrong";
        return;
    }

    document.getElementById("result").innerHTML =
        `Short URL:
        <a href="/${data.short_url}" target="_blank">
            ${window.location.origin}/${data.short_url}
        </a>`;
}