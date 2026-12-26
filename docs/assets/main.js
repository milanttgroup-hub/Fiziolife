"use strict";
{
  const $ = (s, r = document) => r.querySelector(s);
  // glavni meni
  const menu = $("#menu"), burger = $("#burger");
  burger.addEventListener("click", () => {
    burger.setAttribute("aria-expanded", menu.classList.toggle("show"));
  });
  menu.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (b) b.setAttribute("aria-expanded", b.parentElement.classList.toggle("open"));
  });
  const closeMenus = () => {
    menu.classList.remove("show");
    burger.setAttribute("aria-expanded", false);
    for (const li of menu.querySelectorAll(".open")) {
      li.classList.remove("open");
      $("button", li).setAttribute("aria-expanded", false);
    }
  };
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeMenus(); });
  document.addEventListener("click", (e) => { if (!e.target.closest(".head")) closeMenus(); });
  // video se preuzima tek na klik
  const play = $("#play");
  play?.addEventListener("click", () => {
    const v = document.createElement("video");
    v.controls = true;
    v.playsInline = true;
    v.src = play.dataset.src;
    v.setAttribute("aria-label", play.dataset.title);
    if (play.dataset.track) {
      const t = document.createElement("track");
      Object.assign(t, { kind: "subtitles", srclang: "en", label: "English", src: play.dataset.track, default: true });
      v.append(t);
    }
    play.replaceWith(v);
    v.focus();
    v.play().catch(() => {});
  });
  // YouTube i Google mapa se učitavaju tek na klik
  for (const b of document.querySelectorAll("[data-frame]")) {
    b.addEventListener("click", () => {
      const f = document.createElement("iframe");
      f.src = b.dataset.frame;
      f.title = b.dataset.title;
      f.className = "frame";
      f.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
      f.allowFullscreen = true;
      b.replaceWith(f);
      f.focus();
    });
  }
  // sertifikati
  const box = $("#cert"), img = box && $("img", box);
  for (const b of document.querySelectorAll(".certs button")) {
    b.addEventListener("click", () => {
      img.src = b.dataset.full;
      img.alt = b.dataset.title;
      box.showModal();
    });
  }
  box?.addEventListener("click", (e) => { if (e.target !== img) box.close(); });
}
