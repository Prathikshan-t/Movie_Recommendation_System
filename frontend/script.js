document.getElementById('recommendBtn').onclick = () => {
    let name = document.getElementById('movieInput').value.trim();
    if (name.length === 0) return;

    localStorage.setItem("movie_name", name);

    window.location.href = "results.html";
};
