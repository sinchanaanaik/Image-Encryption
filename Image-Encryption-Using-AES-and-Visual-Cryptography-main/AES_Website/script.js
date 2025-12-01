// Encrypt
document.getElementById("encryptBtn").addEventListener("click", async () => {
    const fileInput = document.getElementById("imageInput");
    const file = fileInput.files[0];
    if (!file) {
        alert("Please upload an image first!");
        return;
    }

    const formData = new FormData();
    formData.append("image", file);

    try {
        const response = await fetch("/encrypt", { method: "POST", body: formData });
        const data = await response.json();
        alert("✅ " + data.message + "\nSaved file: " + data.cipher_file);
    } catch (err) {
        alert("❌ Error: " + err.message);
    }
});

// Decrypt
document.getElementById("decryptBtn").addEventListener("click", async () => {
    try {
        const response = await fetch("/decrypt", { method: "POST" });
        const data = await response.json();
        alert("✅ " + data.message + "\nRecovered file: " + data.decrypted_file);
    } catch (err) {
        alert("❌ Error: " + err.message);
    }
});
