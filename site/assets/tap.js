/* on a touch screen the first tap on a pin shows its name and the second opens the guide */
(function () {
  if (!window.matchMedia || !matchMedia('(hover: none)').matches) return;
  var on = null;
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.tp');
    if (a && a !== on) { e.preventDefault(); on = a; a.focus(); } else if (!a) on = null;
  });
})();
