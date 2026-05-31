function trackVisit() {
    fetch('/track', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            page: window.location.pathname
        })
    })
    .then(res => res.json())
    .then(data => console.log("Tracked:", data.message))
    .catch(err => console.error(err));
}

window.addEventListener("load", trackVisit);