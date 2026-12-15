// Keep the race result and direct link usable even if Strava is unavailable.
async function showSwim() {
    const response = await fetch('/embeds/hever-2026');
    if (!response.ok) return;
    const {url} = await response.json();
    if (!url) return;

    const frame = document.createElement('iframe');
    frame.title = 'Merlin Halliday’s 2026 Hever Castle swim on Strava';
    frame.loading = 'lazy';
    frame.src = url;
    document.querySelector('.hever-result a').before(frame);
}

showSwim().catch(error => console.warn('Strava preview unavailable', error));
