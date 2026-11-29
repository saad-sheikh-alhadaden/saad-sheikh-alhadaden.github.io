(() => {
  const section = document.getElementById("bathroom-mirrors");
  const query = new URLSearchParams(location.search);
  if (!section || query.get("mirror-view") === "grid") return;

  const gallery = section.querySelector("[data-mirror-gallery]");
  const models = JSON.parse(section.dataset.mirrorModels);
  const shapes = [
    ["oval", "بيضاوية"], ["arched", "مقوّسة"], ["round", "دائرية"], ["rectangular", "مستطيلة"],
  ].map(([key, label]) => ({
    label,
    models: models.filter(model => model.id.startsWith("led-mirror-" + key + "-")),
  }));
  const shapeOptions = gallery.querySelector("[data-mirror-shapes]");
  const sizes = gallery.querySelector("[data-mirror-sizes]");
  const colors = gallery.querySelector("[data-mirror-colors]");
  const photo = gallery.querySelector("[data-mirror-photo]");
  const title = gallery.querySelector("[data-mirror-title]");
  const name = gallery.querySelector("[data-mirror-name]");
  const size = gallery.querySelector("[data-mirror-size]");
  const price = gallery.querySelector("[data-mirror-price]");
  const description = gallery.querySelector("[data-mirror-description]");
  const add = gallery.querySelector("[data-mirror-add]");
  const amount = gallery.querySelector("[data-mirror-amount]");
  const confirmation = cartConfirmationFor(add);
  const requestedModel = models.find(model => model.id === query.get("model"));
  const activeShape = shapes.find(shape => shape.models.includes(requestedModel)) ?? shapes[0];
  let model = requestedModel ?? activeShape.models[0];
  let color = products[model.id].defaultColor;

  function option(label, value, select) {
    const button = document.createElement("button");
    button.type = "button";
    button.value = value;
    button.textContent = label;
    button.addEventListener("click", select);
    return button;
  }

  function markSelected(group, value) {
    for (const button of group.children) button.setAttribute("aria-pressed", String(button.value === value));
  }

  function showPhoto() {
    const product = products[model.id];
    photo.src = product.images[color];
    photo.alt = color === "STANDARD" ? model.ar : model.ar + " · " + itemColorLabel(product, color);
    price.textContent = amount.textContent = money(unitPrice(product, color));
    markSelected(colors, color);
    confirmation.clear();
  }

  function selectModel(selected) {
    model = selected;
    const product = products[model.id];
    if (!Object.hasOwn(product.images, color)) color = product.defaultColor;
    title.textContent = model.ar.split(" — ")[0];
    name.textContent = model.en.split(" — ")[0];
    size.textContent = model.size + " cm";
    description.textContent = model.description;
    markSelected(sizes, model.id);
    colors.replaceChildren(...Object.keys(product.images).filter(finish => finish !== "STANDARD").map(finish => {
      const button = option(itemColorLabel(product, finish), finish, () => {
        color = finish;
        showPhoto();
      });
      button.dataset.finish = finish;
      return button;
    }));
    colors.hidden = colors.children.length === 0;
    showPhoto();
  }

  function selectShape(shape, selected = shape.models[0]) {
    color = products[selected.id].defaultColor;
    markSelected(shapeOptions, shape.label);
    sizes.replaceChildren(...shape.models.map(choice => {
      const button = option(choice.size + " cm", choice.id, () => selectModel(choice));
      button.dir = "ltr";
      return button;
    }));
    sizes.hidden = shape.models.length === 1;
    selectModel(selected);
  }

  for (const shape of shapes) {
    const product = products[shape.models[0].id];
    const button = option(shape.label, shape.label, () => selectShape(shape));
    const thumbnail = document.createElement("img");
    thumbnail.src = product.images[product.defaultColor];
    thumbnail.alt = "";
    thumbnail.width = 790;
    thumbnail.height = 988;
    thumbnail.loading = "lazy";
    button.prepend(thumbnail);
    shapeOptions.append(button);
  }
  add.addEventListener("click", () => {
    if (add.hasAttribute("data-cart-added")) return;
    addCatalogItem(model.id, color, 1);
    confirmation.show(products[model.id], color, 1);
  });
  selectShape(activeShape, model);
  section.querySelector("[data-mirror-grid]").hidden = true;
  gallery.hidden = false;
})();
