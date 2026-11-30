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
  const quantityOutput = gallery.querySelector("[data-mirror-quantity]");
  const quantityButtons = [...gallery.querySelectorAll("[data-mirror-step]")];
  const finishNames = {"CHROME": "Chrome", "ROSE GOLD": "Rose Gold", "BRUSHED GOLD": "Brushed Gold"};
  const confirmation = cartConfirmationFor(add);
  const requestedModel = models.find(model => model.id === query.get("model"));
  const activeShape = shapes.find(shape => shape.models.includes(requestedModel)) ?? shapes[0];
  let model = requestedModel ?? activeShape.models[0];
  let color = products[model.id].defaultColor;
  let quantity = 1;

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

  function updateOrder() {
    const unit = unitPrice(products[model.id], color);
    price.textContent = money(unit);
    amount.textContent = money(unit * quantity);
    quantityOutput.textContent = quantity;
    for (const button of quantityButtons) {
      button.disabled = button.dataset.mirrorStep === "-1" ? quantity === 1 : quantity === 99;
    }
    confirmation.clear();
  }

  function showPhoto() {
    const product = products[model.id];
    photo.src = product.images[color];
    photo.alt = color === "STANDARD" ? model.ar : model.ar + " · " + itemColorLabel(product, color);
    markSelected(colors, color);
    updateOrder();
  }

  function selectModel(selected) {
    model = selected;
    const product = products[model.id];
    if (!Object.hasOwn(product.images, color)) color = product.defaultColor;
    title.textContent = model.ar.split(" — ")[0];
    name.textContent = model.en.split(" — ")[0];
    size.textContent = model.size.replace(/^Ø\s*/, "") + " cm";
    description.textContent = model.description;
    markSelected(sizes, model.id);
    colors.replaceChildren(...Object.keys(product.images).filter(finish => finish !== "STANDARD").map(finish => {
      const button = option(finishNames[finish] ?? finish, finish, () => {
        color = finish;
        showPhoto();
      });
      button.dataset.finish = finish;
      button.lang = "en";
      button.dir = "ltr";
      return button;
    }));
    colors.parentElement.hidden = colors.children.length === 0;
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
    size.hidden = !sizes.hidden;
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
  for (const button of quantityButtons) {
    button.addEventListener("click", () => {
      quantity = Math.min(99, Math.max(1, quantity + Number(button.dataset.mirrorStep)));
      updateOrder();
    });
  }
  add.addEventListener("click", () => {
    if (add.hasAttribute("data-cart-added")) return;
    addCatalogItem(model.id, color, quantity);
    confirmation.show(products[model.id], color, quantity);
  });
  selectShape(activeShape, model);
  section.querySelector("[data-mirror-grid]").hidden = true;
  gallery.hidden = false;
})();
