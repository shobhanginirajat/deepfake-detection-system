const fileInput = document.getElementById("fileInput");
const videoPreview = document.getElementById("videoPreview");
const imagePreview = document.getElementById("imagePreview");
const analyzeBtn = document.getElementById("analyzeBtn");
const resultBox = document.getElementById("result");
const prediction = document.getElementById("prediction");
let lastResult = null;

// FILE PREVIEW
if (fileInput && videoPreview && imagePreview) {
    fileInput.addEventListener("change", function () {
    const file = fileInput.files[0];
    if (!file) return;

    // RESET
    videoPreview.pause();
    videoPreview.removeAttribute("src");
    imagePreview.removeAttribute("src");

    videoPreview.style.display = "none";
    imagePreview.style.display = "none";

    const url = URL.createObjectURL(file);

    if (file.type.startsWith("video")) {
        videoPreview.src = url;
        videoPreview.style.display = "block";
        videoPreview.load();
    } 
    else if (file.type.startsWith("image")) {
        imagePreview.src = url;
        imagePreview.style.display = "block";
    } 
    else {
        alert("Unsupported file type!");
    }
});
}
// ANALYZE (RANDOM RESULT)
if (analyzeBtn) {
    analyzeBtn.onclick = async function () {

        const file = fileInput.files[0];
        if (!file) {
            alert("Please upload file first");
            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        document.getElementById("loading").style.display = "block";
        resultBox.style.display = "none";

        try {
            const response = await fetch("/analyze", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            prediction.innerText =
                "Result: " + data.result + " (" + data.confidence + "%)";

            prediction.style.color =
                data.result === "Fake" ? "red" : "green";

            resultBox.style.display = "block";

        } catch (error) {
            alert("Error analyzing file");
        }

        document.getElementById("loading").style.display = "none";
    };
}

// OPEN LOGIN
function openLogin() {
    document.getElementById("loginModal").style.display = "block";
}

// CLOSE LOGIN
function closeLogin() {
    document.getElementById("loginModal").style.display = "none";
}

// GOOGLE LOGIN (DUMMY)
function googleLogin() {
    window.open("https://accounts.google.com/", "_blank");
}

function goBack() {
    window.location.href = "/";
}

// LOGIN
const loginForm = document.getElementById("loginForm");
if (loginForm) {
    loginForm.onsubmit = async function (e) {
        e.preventDefault();

        const formData = new FormData(loginForm);

        const res = await fetch("/login", {
            method: "POST",
            body: formData
        });

        const data = await res.json();

        const msg = document.getElementById("loginMsg");
        msg.innerText = data.message;
        msg.style.color = data.status === "success" ? "green" : "red";

        if (data.status === "success") {
            setTimeout(() => {
                window.location.href = "/";
            }, 1000);
        }
    };
}


// REGISTER
const registerForm = document.getElementById("registerForm");
if (registerForm) {
    registerForm.onsubmit = async function (e) {
        e.preventDefault();

        const formData = new FormData(registerForm);

        const res = await fetch("/register", {
            method: "POST",
            body: formData
        });

        const data = await res.json();

        const msg = document.getElementById("registerMsg");
        msg.innerText = data.message;
        msg.style.color = data.status === "success" ? "green" : "red";
    };
}