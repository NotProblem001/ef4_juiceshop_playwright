// Prueba de carga de OWASP Juice Shop con k6 (ítem 4 de la EP3).
//
// Escenario: rampa 0->200 VUs en 20s, 200 VUs sostenidos 60s, bajada a 0 en 10s (~1,5 min).
// Ejecutar SOLO contra la instancia local en Docker:  k6 run carga/juiceshop_load.js
import http from 'k6/http';
import { check, sleep } from 'k6';
import { textSummary } from 'https://jslib.k6.io/k6-summary/0.1.0/index.js';

// BASE_URL fija en localhost. El guard aborta si se intenta apuntar a otro host.
const BASE_URL = 'http://localhost:3000';
if (!/^http:\/\/(localhost|127\.0\.0\.1):3000$/.test(BASE_URL)) {
  throw new Error(`Esta prueba solo corre contra localhost:3000, no contra ${BASE_URL}`);
}

export const options = {
  stages: [
    { duration: '20s', target: 200 }, // rampa de subida
    { duration: '60s', target: 200 }, // carga sostenida
    { duration: '10s', target: 0 },   // rampa de bajada
    // --- Variante exigente (estrés 300-500 VUs). Descomentar para usarla en vez de la de arriba:
    // { duration: '30s', target: 500 },
    // { duration: '90s', target: 500 },
    // { duration: '15s', target: 0 },
  ],
  thresholds: {
    // Guía 3.4.2: latencia > 2 s = mala experiencia; error > 5 % = inestabilidad.
    http_req_duration: ['p(95)<2000'], // 95% de las peticiones bajo 2 s
    http_req_failed: ['rate<0.05'],    // menos del 5% de errores
    checks: ['rate>0.95'],             // más del 95% de los checks correctos
  },
};

// Peticiones GET realistas sobre endpoints que usa la tienda.
const ENDPOINTS = [
  '/',
  '/rest/products/search?q=apple',
  '/api/Products',
  '/rest/languages',
];

export default function () {
  for (const path of ENDPOINTS) {
    const res = http.get(`${BASE_URL}${path}`);
    check(res, { [`status 200 ${path}`]: (r) => r.status === 200 });
  }
  sleep(Math.random() * 2 + 1); // pausa de 1 a 3 s entre iteraciones
}

// Exporta el resultado a JSON y deja el resumen de k6 también en consola.
export function handleSummary(data) {
  return {
    'carga/resultado_k6.json': JSON.stringify(data, null, 2),
    stdout: textSummary(data, { indent: ' ', enableColors: true }),
  };
}
