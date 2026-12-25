// Fill these in once the accounts exist; both stay off while empty.
window.SiteConfig = {
  goatcounter: '',   // GoatCounter code, the "xyz" in xyz.goatcounter.com (visitor counts, no cookies)
  buttondown: '',    // Buttondown username (email signup list)
};
(function () {
  const c = window.SiteConfig;
  if (c.goatcounter) {
    const s = document.createElement('script');
    s.async = true;
    s.src = '//gc.zgo.at/count.js';
    s.dataset.goatcounter = 'https://' + c.goatcounter + '.goatcounter.com/count';
    document.head.appendChild(s);
  }
  if (c.buttondown) {
    document.querySelectorAll('[data-signup]').forEach((el) => {
      el.innerHTML = '<form action="https://buttondown.com/api/emails/embed-subscribe/' + encodeURIComponent(c.buttondown) +
        '" method="post" target="_blank" class="signup-form"><label class="visually-hidden" for="bd-email">Email address</label>' +
        '<input type="email" name="email" id="bd-email" required placeholder="you@example.com"> <button class="btn btn-primary" type="submit">Get updates</button></form>';
    });
  }
})();
