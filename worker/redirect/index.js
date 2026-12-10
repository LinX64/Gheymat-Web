// gheymat.pl is retired: every request moves permanently to the same path on gheymatapp.com.
// api.gheymat.pl (the app feed) is a separate host and is not routed here.
const TARGET = "https://gheymatapp.com";

export default {
  fetch(request) {
    const url = new URL(request.url);
    return Response.redirect(TARGET + url.pathname + url.search, 301);
  },
};
