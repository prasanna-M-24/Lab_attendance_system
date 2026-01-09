const form = document.getElementById("attendanceForm");

form.addEventListener("submit", () => {
    setTimeout(() => {
        form.querySelector("button").disabled = true;
    }, 50);
});
