function shareStation(stationName, path) {
  const url = window.location.origin + path;

  if (navigator.share) {
    navigator.share({
      title: `Stanica ${stationName} — Osijek Transit`,
      text: `Pogledaj raspored za stanicu ${stationName}`,
      url: url,
    });
    return;
  }

  navigator.clipboard.writeText(url).then(() => {
    showCopyToast();
  }).catch(() => {
    const input = document.createElement('input');
    input.value = url;
    document.body.appendChild(input);
    input.select();
    document.execCommand('copy');
    document.body.removeChild(input);
    showCopyToast();
  });
}

function showCopyToast() {
  const toast = document.getElementById('copyToast');
  const bsToast = new bootstrap.Toast(toast, { delay: 2500 });
  bsToast.show();
}
