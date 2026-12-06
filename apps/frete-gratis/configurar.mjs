// Cria (ou atualiza) o desconto automático "Frete grátis OMG" que usa a função deste app.
// Uso: node configurar.mjs <modo>   (modo: teste | todos | desligado)
// Precisa de: FRETE_CLIENT_ID, FRETE_CLIENT_SECRET, SHOPIFY_SHOP (ex.: rrgra2-t7.myshopify.com)
const SHOP = process.env.SHOPIFY_SHOP || "rrgra2-t7.myshopify.com";
const VER = "2025-07";
const TITULO = "Frete grátis OMG (acima de R$ 200, antes do cupom)";
const modo = process.argv[2] || "teste";
if (!["teste", "todos", "desligado"].includes(modo)) throw new Error("modo inválido: " + modo);

const tk = await fetch(`https://${SHOP}/admin/oauth/access_token`, {
  method: "POST", headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ client_id: process.env.FRETE_CLIENT_ID, client_secret: process.env.FRETE_CLIENT_SECRET, grant_type: "client_credentials" }),
}).then(async (r) => { if (!r.ok) throw new Error("token: " + r.status + " " + await r.text()); return r.json(); });

async function gql(query, variables) {
  const r = await fetch(`https://${SHOP}/admin/api/${VER}/graphql.json`, {
    method: "POST", headers: { "Content-Type": "application/json", "X-Shopify-Access-Token": tk.access_token },
    body: JSON.stringify({ query, variables }),
  });
  const j = await r.json();
  if (j.errors) throw new Error(JSON.stringify(j.errors));
  return j.data;
}

const fns = await gql(`{ shopifyFunctions(first: 50) { nodes { id title apiType app { title } } } }`);
const fn = fns.shopifyFunctions.nodes.find((f) => /frete/i.test(f.title) && /OMG Frete/i.test(f.app?.title || ""));
if (!fn) throw new Error("função não encontrada: " + JSON.stringify(fns.shopifyFunctions.nodes));
console.log("função:", fn.id, fn.title, fn.apiType);

const config = JSON.stringify({ modo, minimo: 200 });
const ex = await gql(`{ discountNodes(first: 20, query: "title:'Frete grátis OMG*'") { nodes { id discount { __typename ... on DiscountAutomaticApp { title status } } } } }`);
const atual = ex.discountNodes.nodes.find((n) => n.discount?.title === TITULO);

if (!atual) {
  const d = await gql(`mutation($d: DiscountAutomaticAppInput!) { discountAutomaticAppCreate(automaticAppDiscount: $d) { automaticAppDiscount { discountId title status } userErrors { field message } } }`, {
    d: {
      title: TITULO, functionId: fn.id, startsAt: new Date().toISOString(),
      discountClasses: ["SHIPPING"],
      combinesWith: { productDiscounts: true, orderDiscounts: true, shippingDiscounts: false },
      metafields: [{ namespace: "$app", key: "config", type: "json", value: config }],
    },
  });
  const e = d.discountAutomaticAppCreate.userErrors; if (e.length) throw new Error(JSON.stringify(e));
  console.log("criado:", JSON.stringify(d.discountAutomaticAppCreate.automaticAppDiscount), "modo", modo);
} else {
  const m = await gql(`mutation($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { metafields { key value } userErrors { field message } } }`, {
    m: [{ ownerId: atual.id, namespace: "$app", key: "config", type: "json", value: config }],
  });
  const e = m.metafieldsSet.userErrors; if (e.length) throw new Error(JSON.stringify(e));
  console.log("atualizado:", atual.id, atual.discount.status, "modo", modo);
}
