import assert from "node:assert/strict";
import { calcular, valorFreteSeguro } from "../apps/frete-gratis/extensions/frete-gratis/src/regra.js";

const desc = "Frete  + Seguro: R$37.87 / Imposto de importação: R$29.09 / ICMS: R$74.30 / IBS: R$0.00 / CBS: R$0.00 / 1 USD = 5.6940 BRL";
const base = (linhas, cfg, teste = true) => ({
  cart: {
    teste: teste ? { value: "1" } : null,
    buyerIdentity: null,
    lines: linhas.map(([p, q]) => ({ quantity: q, cost: { amountPerQuantity: { amount: String(p) } } })),
    deliveryGroups: [{ id: "g1", deliveryOptions: [{ handle: "h1", title: "Mile Express", code: "shipsmart|Mile Express|x", description: desc, cost: { amount: "141.26" } }] }],
  },
  discount: { discountClasses: ["SHIPPING"], metafield: { jsonValue: cfg } },
});

assert.equal(valorFreteSeguro(desc), 37.87);
assert.equal(valorFreteSeguro("Frete + Seguro: R$ 1.234,56"), 1234.56);
assert.equal(valorFreteSeguro("sem nada"), 0);

// 2x 147,90 = 295,80 → desconta 37,87
let r = calcular(base([[147.9, 2]], { modo: "teste" }));
assert.equal(r.operations[0].deliveryDiscountsAdd.candidates[0].value.fixedAmount.amount, "37.87");
assert.deepEqual(r.operations[0].deliveryDiscountsAdd.candidates[0].targets, [{ deliveryOption: { handle: "h1" } }]);
// 1x 147,90 → nada
assert.deepEqual(calcular(base([[147.9, 1]], { modo: "teste" })).operations, []);
// exatamente 200 → vale
assert.equal(calcular(base([[100, 2]], { modo: "todos" }, false)).operations.length, 1);
// modo teste sem marca de teste → nada
assert.deepEqual(calcular(base([[147.9, 2]], { modo: "teste" }, false)).operations, []);
// modo todos sem marca → vale
assert.equal(calcular(base([[147.9, 2]], { modo: "todos" }, false)).operations.length, 1);
// desligado → nada
assert.deepEqual(calcular(base([[147.9, 2]], { modo: "desligado" })).operations, []);
// sem config → padrão teste
assert.deepEqual(calcular(base([[147.9, 2]], undefined, false)).operations, []);
// tag de cliente
const comTag = base([[147.9, 2]], { modo: "teste" }, false);
comTag.cart.buyerIdentity = { customer: { hasTags: [{ tag: "teste-frete", hasTag: true }] } };
assert.equal(calcular(comTag).operations.length, 1);
console.log("frete-gratis ok");
