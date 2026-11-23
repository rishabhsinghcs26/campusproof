// Instant suggestions for the Home search bar.
// As you type, we ask the server (/api/search) for matching colleges and show them
// in a dropdown. If the text looks like a claim, the first row offers "Check this claim".
// Keyboard: Arrow keys move, Enter opens, Escape closes.
// All text is inserted with textContent (never innerHTML), so typed text can't inject HTML.
(function () {
  const form = document.querySelector("[data-search]");
  if (!form) return;

  const input = form.querySelector(".search__input");
  const panel = form.querySelector(".search__panel");
  const list = form.querySelector(".search__results");
  const note = form.querySelector(".search__note");

  let options = [];      // the <li> rows currently shown
  let active = -1;       // index of the highlighted row, -1 = none
  let timer = null;
  let lastQuery = "";

  input.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(fetchSuggestions, 120);   // wait for a short pause in typing
  });

  async function fetchSuggestions() {
    const query = input.value.trim();
    if (query === lastQuery) return;
    lastQuery = query;
    if (!query) { close(); return; }

    try {
      const response = await fetch("/api/search?q=" + encodeURIComponent(query));
      const data = await response.json();
      if (input.value.trim() !== query) return;   // the user kept typing; ignore old answer
      render(data);
    } catch (error) {
      close();                                      // offline or server down: the form still works
    }
  }

  function render(data) {
    list.replaceChildren();
    options = [];
    active = -1;

    if (data.looks_like_claim) {
      addRow({
        url: "/check?q=" + encodeURIComponent(data.query),
        name: "Check this claim",
        meta: "“" + data.query + "”",
        isClaim: true,
      });
    }
    data.results.forEach((college) => addRow(college));

    if (options.length === 0) {
      const empty = document.createElement("li");
      empty.className = "search__empty";
      empty.textContent = "No college matches yet.";
      list.appendChild(empty);
    }

    // One shared "Sample" tag for the whole list when every result is sample data (R6).
    const allSample = data.results.length > 0 && data.results.every((c) => c.data_origin === "SAMPLE");
    note.replaceChildren();
    note.hidden = !allSample;
    if (allSample) {
      const tag = document.createElement("span");
      tag.className = "tag tag--sample";
      tag.textContent = "Sample";
      note.appendChild(tag);
    }
    open();
  }

  function addRow(item) {
    const row = document.createElement("li");
    row.className = "suggestion";
    row.setAttribute("role", "option");
    row.id = "suggestion-" + options.length;
    row.setAttribute("aria-selected", "false");

    const link = document.createElement("a");
    link.href = item.url;
    link.tabIndex = -1;

    if (item.isClaim) {
      const icon = document.createElement("span");
      icon.className = "suggestion__icon";
      icon.textContent = "✓";
      link.appendChild(icon);
    } else {
      const thumb = document.createElement("img");
      thumb.className = "suggestion__thumb";
      thumb.alt = "";
      if (item.photo) thumb.src = item.photo;
      link.appendChild(thumb);
    }

    const text = document.createElement("span");
    text.className = "suggestion__text";
    const name = document.createElement("span");
    name.className = "suggestion__name";
    name.textContent = item.name;
    const meta = document.createElement("span");
    meta.className = "suggestion__meta";
    meta.textContent = item.meta;
    text.append(name, meta);
    link.appendChild(text);

    row.appendChild(link);
    list.appendChild(row);
    options.push(row);
  }

  function highlight(index) {
    options.forEach((row, i) => row.setAttribute("aria-selected", i === index ? "true" : "false"));
    active = index;
    if (index >= 0) input.setAttribute("aria-activedescendant", options[index].id);
    else input.removeAttribute("aria-activedescendant");
  }

  function open() {
    panel.hidden = false;
    input.setAttribute("aria-expanded", "true");
  }

  function close() {
    panel.hidden = true;
    input.setAttribute("aria-expanded", "false");
    highlight(-1);
  }

  input.addEventListener("keydown", (event) => {
    if (panel.hidden || options.length === 0) return;
    if (event.key === "ArrowDown") {
      event.preventDefault();
      highlight((active + 1) % options.length);
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      highlight(active <= 0 ? options.length - 1 : active - 1);
    } else if (event.key === "Escape") {
      close();
    }
  });

  // Enter: open the highlighted row; with none highlighted, the form submits to /search
  // and the server decides (claim -> Check a claim, otherwise the best college match).
  form.addEventListener("submit", (event) => {
    if (active >= 0) {
      event.preventDefault();
      window.location.href = options[active].querySelector("a").href;
    }
  });

  // Close when clicking anywhere outside the search box.
  document.addEventListener("click", (event) => {
    if (!form.contains(event.target)) close();
  });
  input.addEventListener("focus", () => {
    if (options.length > 0 && input.value.trim()) open();
  });
})();
