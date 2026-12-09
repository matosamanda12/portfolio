// Índice: ao passar o mouse (ou focar pelo teclado) num nome,
// ele fica em contorno e a capa aparece borrada no fundo.
(function () {
  var fundo = document.querySelector('.fundo');
  var img = fundo && fundo.querySelector('img');
  var info = document.querySelector('[data-info-atual]');
  var links = document.querySelectorAll('.lista a');
  if (!img) return;
  var padrao = info ? info.textContent : '';

  function ativar(a) {
    links.forEach(function (l) { l.classList.toggle('ativo', l === a); });
    img.src = a.getAttribute('data-capa');
    fundo.classList.add('visivel');
    if (info) info.textContent = a.getAttribute('data-info');
  }
  function limpar() {
    links.forEach(function (l) { l.classList.remove('ativo'); });
    fundo.classList.remove('visivel');
    if (info) info.textContent = padrao;
  }

  var semMouse = window.matchMedia('(hover: none)').matches;
  links.forEach(function (a) {
    if (!semMouse) a.addEventListener('mouseenter', function () { ativar(a); });
    a.addEventListener('focus', function () { ativar(a); });
  });
  document.querySelector('.lista').addEventListener('mouseleave', limpar);

  // pré-carrega as capas pequenas depois que a página abriu
  window.addEventListener('load', function () {
    links.forEach(function (a) { new Image().src = a.getAttribute('data-capa'); });
  });
})();
