(() => {
  if (location.hostname !== 'saad1910.com') return;

  const measurementId = document.currentScript.dataset.measurementId;
  const referrer = document.referrer ? new URL(document.referrer) : null;
  window.dataLayer = window.dataLayer || [];

  function gtag() {
    window.dataLayer.push(arguments);
  }

  gtag('js', new Date());
  gtag('config', measurementId, {
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
    page_location: location.origin + location.pathname,
    page_referrer: referrer ? referrer.origin + referrer.pathname : '',
  });

  const googleTag = document.createElement('script');
  googleTag.async = true;
  googleTag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(measurementId);
  document.head.append(googleTag);
})();
