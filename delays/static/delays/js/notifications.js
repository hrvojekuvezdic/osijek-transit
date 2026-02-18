function loadDelays() {
  fetch(NAVBAR_DELAYS_URL)
    .then(res => res.text())
    .then(html => {
      const list = document.getElementById('delay-list');
      const badge = document.getElementById('delay-badge');
      list.innerHTML = html;
      const count = list.querySelectorAll('a').length;
      if (count > 0) {
        badge.classList.remove('d-none');
      } else {
        badge.classList.add('d-none');
      }
    });
}

document.addEventListener('DOMContentLoaded', loadDelays);
