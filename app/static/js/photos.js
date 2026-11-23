// Pop-in animation for photos and college cards (spec §9.6).
// When an element with class "pop-in" scrolls into view, we add "is-visible".
// The CSS then plays a short scale + fade, delayed by 80ms x its position (--i),
// which creates the staggered effect. Without JavaScript, everything simply shows.
(function () {
  const items = document.querySelectorAll(".pop-in");

  // Very old browsers: show everything at once.
  if (!("IntersectionObserver" in window)) {
    items.forEach((item) => item.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);   // animate only once
      }
    });
  }, { threshold: 0.15 });

  items.forEach((item) => observer.observe(item));
})();
