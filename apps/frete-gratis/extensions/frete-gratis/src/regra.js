// Regra do frete grátis OMG (Tae, 04/12/2026): só o frete é grátis, a partir de R$ 200 em produtos
// contados ANTES do cupom. Os impostos (II, ICMS) continuam cobrados. A Ship Smart manda tudo numa linha
// só ("Mile Express"), com a conta na descrição: "Frete + Seguro: R$37.87 / Imposto de importação: ...".
// Esta função desconta exatamente o "Frete + Seguro" dessa linha.
//
// Config (metacampo $app/config do desconto, JSON): { "modo": "teste" | "todos" | "desligado", "minimo": 200 }
//   teste  → só vale para carrinho com o atributo _omg_teste_frete=1 ou cliente com a tag "teste-frete"
//   todos  → vale para todo mundo

export const MSG = "Frete grátis acima de R$ 200";

export function valorFreteSeguro(descricao) {
  const m = /Frete\s*\+\s*Seguro:\s*R\$\s*([\d.,]+)/i.exec(String(descricao || ""));
  if (!m) return 0;
  let s = m[1];
  if (s.includes(",") && s.includes(".")) s = s.replace(/\./g, "").replace(",", ".");
  else if (s.includes(",")) s = s.replace(",", ".");
  const n = Number(s);
  return Number.isFinite(n) && n > 0 ? Math.round(n * 100) / 100 : 0;
}

export function calcular(input) {
  const vazio = { operations: [] };
  const cfg = input?.discount?.metafield?.jsonValue || {};
  const modo = cfg.modo || "teste";
  const minimo = Number(cfg.minimo) > 0 ? Number(cfg.minimo) : 200;
  if (modo === "desligado") return vazio;
  if (!(input?.discount?.discountClasses || []).includes("SHIPPING")) return vazio;

  const cart = input.cart || {};
  if (modo !== "todos") {
    const attr = cart.teste?.value === "1";
    const tag = (cart.buyerIdentity?.customer?.hasTags || []).some((t) => t.hasTag);
    if (!attr && !tag) return vazio;
  }

  // valor dos produtos antes de qualquer desconto (cupom não reduz a base)
  const produtos = (cart.lines || []).reduce(
    (t, l) => t + Number(l.cost?.amountPerQuantity?.amount || 0) * Number(l.quantity || 0), 0);
  if (produtos + 1e-9 < minimo) return vazio;

  const candidates = [];
  for (const g of cart.deliveryGroups || []) {
    for (const op of g.deliveryOptions || []) {
      const fs = valorFreteSeguro(op.description);
      if (!fs) continue;
      const custo = Number(op.cost?.amount || 0);
      const valor = Math.min(fs, custo);
      if (valor <= 0) continue;
      candidates.push({
        message: MSG,
        targets: [{ deliveryOption: { handle: op.handle } }],
        value: { fixedAmount: { amount: valor.toFixed(2) } },
      });
    }
  }
  if (!candidates.length) return vazio;
  return { operations: [{ deliveryDiscountsAdd: { candidates, selectionStrategy: "ALL" } }] };
}
