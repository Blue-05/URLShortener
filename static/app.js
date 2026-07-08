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
    const token = localStorage.getItem('access_token');

    const response = await fetch("/api/shorten", {
        method: "POST",
        headers: {
            "Authorization":`Bearer ${token}`,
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

async function login() {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    const formdata = new URLSearchParams();

    formdata.append('username',username)
    formdata.append('password',password)

    const response = await fetch("/login",{
        method: "POST",
        headers: {"Content-Type":"application/x-www-form-urlencoded"},
        body:formdata
    });

    if(!response.ok){
        document.getElementById("error").innerText = "Invalid username or password";
        return;
    }

    const data= await response.json();
    localStorage.setItem("access_token",data.access_token);
    window.location.href = "/home"
}