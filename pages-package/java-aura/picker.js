    const finishControl = document.createElement('label');
    finishControl.className = 'java-finish-control';
    const finishCaption = document.createElement('span');
    finishCaption.textContent = 'اللون';
    const availableFinishes = Object.entries(editionFinishes)
      .filter(([, label]) => Object.hasOwn(product.images, label));
    const finishPicker = availableFinishes.length > 1
      ? document.createElement('select')
      : document.createElement('bdi');
    finishPicker.dir = 'ltr';
    if (finishPicker instanceof HTMLSelectElement) {
      for (const [key, label] of availableFinishes) {
        finishPicker.add(new Option(label, key));
      }
      finishPicker.addEventListener('change', () => {
        javaMixFinish = finishPicker.value;
        const url = new URL(location.href);
        url.searchParams.set('color', javaMixFinish);
        history.replaceState(history.state, '', url);
        document.dispatchEvent(new Event('java-finish-change'));
      });
    } else {
      finishPicker.textContent = availableFinishes[0][1];
    }
    finishControl.append(finishCaption, finishPicker);
    purchaseCard.before(finishControl);

    function applyJavaFinish() {
      const current = editionFinishes[javaMixFinish];
      const next = Object.hasOwn(product.images, current) ? current : product.defaultColor;
      if (color !== next) {
        quantity = 1;
        quantityOutput.textContent = '1';
      }
      color = next;
      mixerFinishLabel.textContent = color;
      image.src = product.images[color];
      const heading = screen.querySelector('[data-screen-heading]');
      const finishArabic = heading?.querySelector('[data-java-finish-ar]');
      if (finishArabic) {
        finishArabic.textContent = javaFinishArabic[color];
        image.alt = heading.textContent.trim();
        if (!screen.hidden) document.title = javaProductTitle(heading);
      } else {
        image.alt = `${product.name} · ${color}`;
      }
      if (finishPicker instanceof HTMLSelectElement) finishPicker.value = javaMixFinish;
      for (const link of screen.querySelectorAll('[data-mixer-link]')) {
        const model = link.dataset.mixerLink;
        if (javaMixPage) {
          link.href = location.pathname + location.search + '#' + model;
        } else {
          const url = new URL(link.href);
          url.searchParams.set('color', javaMixFinish);
          link.href = url.href;
        }
      }
      syncOrder();
    }
    for (const link of screen.querySelectorAll('[data-mixer-link]')) {
      const url = new URL(link.href);
      link.dataset.mixerLink = url.hash.slice(1) || url.pathname.split('/')[1];
    }
    applyJavaFinish();
    document.addEventListener('java-finish-change', applyJavaFinish);
