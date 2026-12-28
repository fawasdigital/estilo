// The Estilo storefront pages are static HTML in /public; serve them at clean URLs.
const pages = ["blog", "custom-t-shirt-printing-kerala", "about", "about_us", "cart", "contact", "privacy-policy", "refund-policy", "shipping-policy", "terms", "track", "products"];
const productSlugs = ["estilo-mars-polo", "estilo-mars-contrast-cuff", "estilo-full-sleeve-pocket-polo", "estilo-saleena-round-neck"];
const postSlugs = require("./scripts/posts.json").map((p) => p.slug);

const path = require("path");

module.exports = {
  // The repo root has its own lockfile; pin Next to this folder so tracing/output stay inside web/.
  turbopack: { root: path.join(__dirname) },
  outputFileTracingRoot: path.join(__dirname),
  async rewrites() {
    return {
      beforeFiles: [
        { source: "/", destination: "/index.html" },
        // Courier status lookup, proxied so the tracking page stays on our own domain.
        { source: "/api/track", destination: "https://erp.gokulamspeedandsafe.com/online/getconsignmentstatus" },
        { source: "/api/consignee", destination: "https://erp.gokulamspeedandsafe.com/online/getconsignordetails" },
        ...pages.map((p) => ({ source: `/${p}`, destination: `/${p}/index.html` })),
        ...productSlugs.map((s) => ({ source: `/products/${s}`, destination: `/products/${s}/index.html` })),
        ...postSlugs.map((s) => ({ source: `/blog/${s}`, destination: `/blog/${s}/index.html` })),
      ],
    };
  },
};
