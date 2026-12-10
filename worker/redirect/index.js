// gheymat.pl is retired: every request moves permanently to the same path on gheymatapp.com.
// api.gheymat.pl (the app feed) is a separate host and is not routed here.
// /.well-known/ stays served on gheymat.pl: Apple fetches apple-app-site-association without
// following redirects, and shipped app builds still list webcredentials:gheymat.pl.
const TARGET = "https://gheymatapp.com";
const ORIGIN = "https://gheymat-site.pages.dev";

export default {
  fetch(request) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/.well-known/")) {
      return fetch(ORIGIN + url.pathname + url.search, request);
    }
    return Response.redirect(TARGET + url.pathname + url.search, 301);
  },
};
