const preview = document.querySelector("#preview");
const spriteSheet = document.querySelector("#sprite-sheet");
const select = document.querySelector("#icon-select");
const slider = document.querySelector("#icon-index");
const color = document.querySelector("#icon-color");
const cells = document.querySelector("#cells");
const support = document.querySelector("#support");
const hostCode = document.querySelector("#host-code");

const colonSyntax = CSS.supports("link-parameters", "param(--icon-index: 1)");
const supported = colonSyntax || CSS.supports("link-parameters", "param(--icon-index, 1)");
const parameterSeparator = colonSyntax || !supported ? ":" : ",";
support.classList.toggle("supported", supported);
support.textContent = supported
  ? "Linked Parameters syntax detected. Choose an icon to try it."
  : "Linked Parameters is not enabled; the preview shows index 0. See the setup instructions above.";

function updateCode(index) {
  hostCode.textContent = `<img class="icon" src="sprite.svg#icon"
     style="--icon-index: ${index}"
     alt="${preview.alt}">

.icon {
  --icon-color: ${color.value};
  link-parameters:
    param(--icon-index${parameterSeparator} var(--icon-index)),
    param(--icon-color${parameterSeparator} var(--icon-color));
}`;
}

updateCode(slider.value);

function initialize() {
  function choose(index) {
    const icon = icons[index];
    preview.style.setProperty("--icon-index", index);
    preview.alt = icon.name;
    select.value = index;
    slider.value = index;
    document.querySelector("#index-value").value = index;
    document.querySelector("#selected-name").textContent = `${index} / ${icon.name}`;
    document.querySelector("#coordinates").textContent = `Column ${index % 10} / Row ${Math.floor(index / 10)} (zero-based)`;
    for (const [cellIndex, button] of [...cells.children].entries()) {
      button.setAttribute("aria-pressed", cellIndex === index);
    }
    updateCode(index);
  }

  for (const icon of icons) {
    select.add(new Option(`${icon.index} / ${icon.name}`, icon.index));
    const button = document.createElement("button");
    button.type = "button";
    button.className = "cell";
    button.title = `${icon.index} / ${icon.name}`;
    button.setAttribute("aria-label", button.title);
    button.addEventListener("click", () => choose(icon.index));
    button.addEventListener("keydown", event => {
      const offsets = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -10, ArrowDown: 10 };
      if (!(event.key in offsets)) return;
      event.preventDefault();
      const next = icon.index + offsets[event.key];
      if (next >= 0 && next < icons.length) {
        choose(next);
        cells.children[next].focus();
      }
    });
    cells.append(button);
  }

  select.addEventListener("change", () => choose(Number(select.value)));
  slider.addEventListener("input", () => choose(Number(slider.value)));
  select.disabled = false;
  slider.disabled = false;
  choose(Number(slider.value));
}

color.addEventListener("input", () => {
  document.documentElement.style.setProperty("--icon-color", color.value);
  spriteSheet.style.setProperty("--icon-color", color.value);
  updateCode(slider.value);
});

initialize();
