/*FOR AVATAR VIA FIRST INITIAL OF USER*/
const usernameEl = document.getElementById("username");
const nameText = usernameEl.textContent.trim();
const initial = nameText.charAt(0).toUpperCase();
document.getElementById("avatar").textContent = initial;


// LOGOUT FUNCTION
function logoutUser() {
    if (confirm("Are you sure you want to logout?")) {
        window.location.href = "/logout";
    }
}