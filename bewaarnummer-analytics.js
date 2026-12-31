/* Bewaarnummer analytics, using the existing production and internal-traffic policy. */
(function () {
  'use strict';
  if (!window.pnAnalyticsPolicy?.allowed) return;
  const campaign = 'bewaarnummer_2026';
  const magazine = location.pathname === '/specials/bewaarnummer-2026/';
  const params = new URLSearchParams(location.search);
  const partnerSources = new Set(['allard_pierson', 'bibliotheek_rotterdam', 'hva', 'inholland',
    'linkedin', 'nh_alkmaar', 'oneworld', 'singelpark', 'sleutelstad', 'the_optimist',
    'kit', 'newsletter', 'instagram', 'whatsapp', 'facebook', 'kroegpraat', 'liesbeth_rasker']);
  const mediumOptions = new Set(['earned', 'partner', 'social', 'email']);
  const source = params.get('utm_source');
  const medium = params.get('utm_medium');
  const attribution = params.get('utm_campaign') === campaign
    ? {campaign_source: partnerSources.has(source) ? source : 'other',
       campaign_medium: mediumOptions.has(medium) ? medium : 'other'} : {};
  window.sa_event = window.sa_event || function (...args) {
    (window.sa_event.q = window.sa_event.q || []).push(args);
  };
  function track(name, placement) {
    window.sa_event(name, {campaign, placement, ...attribution});
  }
  if (magazine) {
    window.pnLoadAnalytics?.();
    track('bewaarnummer_open', 'webmagazine');
  }
  document.addEventListener('click', function (event) {
    const link = event.target.closest?.('a');
    if (!link || event.defaultPrevented) return;
    if (link.closest('#pn-bewaarnummer-2026')) {
      track('bewaarnummer_cta_click', location.pathname === '/' ? 'homepage' : 'edition');
    } else if (magazine && link.matches('[download="PN-Bewaarnummer-2026-PDF.pdf"]')) {
      track('bewaarnummer_pdf_click', 'webmagazine');
    } else if (magazine && link.hasAttribute('data-newsletter-cta')) {
      track('bewaarnummer_newsletter_click', 'afsluiting');
    }
  });
})();
