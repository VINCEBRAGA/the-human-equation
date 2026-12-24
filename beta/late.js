// Runs after the cards and research data have arrived. Everything before this point already works.
fillArt();
$('profileFrame').contentWindow?.fillArt?.();
startScience();
document.documentElement.dataset.ready='true';
