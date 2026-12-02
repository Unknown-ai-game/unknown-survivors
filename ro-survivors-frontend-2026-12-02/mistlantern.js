const copy = {
  subtitle: ["A retro fantasy expedition", "霧火年代的復古奇幻遠征", "Una expedición de fantasía retro"],
  welcome: ["The lantern trail awaits", "霧燈小徑，等你出發", "Te espera la senda de los faroles"],
  choose: ["Pick a calling and face the wilds.", "選擇職業，迎戰荒野怪群。", "Elige un oficio y enfréntate a la horda."],
  save: ["Your adventurers and gear are saved in this browser.", "角色和裝備會儲存在這個瀏覽器。", "Tus personajes y su equipo se guardan en este navegador."],
  solo: ["Enter as a guest and set out on your own.", "以訪客身分踏上單人遠征。", "Entra como invitado y emprende una expedición en solitario."],
  credits: ["Credits", "製作名單", "Créditos"],
  notes: ["Local game data", "本機遊玩資料", "Datos de juego local"],
  plaza: ["Lanterncourt", "燈火中庭", "Patio de los faroles"],
};

function updateTitleCopy() {
  const language = (document.documentElement.lang || navigator.language).toLowerCase();
  const index = language.startsWith("zh") ? 1 : language.startsWith("es") ? 2 : 0;
  for (const element of document.querySelectorAll("[data-mistlantern-copy]")) {
    element.textContent = copy[element.dataset.mistlanternCopy][index];
  }
}

document.addEventListener("DOMContentLoaded", updateTitleCopy);
window.addEventListener("ro-lang", updateTitleCopy);
