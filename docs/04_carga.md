# Ítem 4 – Prueba de carga con k6

**Herramienta:** k6 v2.4.0
**Objetivo:** OWASP Juice Shop 20.4.0-SNAPSHOT – http://localhost:3000 (instancia local en Docker)
**Script:** `carga/juiceshop_load.js` · **Resultado bruto:** `carga/resultado_k6.json`
**Fecha:** 27-11-2026

## 1. Escenario

| Etapa | Duración | VUs objetivo |
|---|---|---|
| Rampa de subida | 20 s | 0 → 200 |
| Carga sostenida | 60 s | 200 |
| Rampa de bajada | 10 s | 200 → 0 |
| **Total** | **~1,5 min** | **máx. 200 VUs** |

Cada iteración de usuario virtual hace 4 peticiones GET (`/`, `/rest/products/search?q=apple`, `/api/Products`, `/rest/languages`), cada una con un check de status 200, y espera entre 1 y 3 s. El script tiene un *guard* que aborta si `BASE_URL` no es `localhost:3000`, de modo que la prueba solo puede correr contra la instancia local. Queda comentada una variante de estrés (300–500 VUs).

## 2. Umbrales (SLO) y justificación

| Métrica | Umbral | Justificación (guía 3.4.2) |
|---|---|---|
| `http_req_duration` | **p(95) < 2000 ms** | Una latencia mayor a 2 s se considera una mala experiencia de usuario. |
| `http_req_failed` | **rate < 0,05** | Más de un 5 % de errores indica inestabilidad del servicio. |
| `checks` | **rate > 0,95** | Al menos el 95 % de las respuestas deben ser correctas (status 200). |

## 3. Resultados

| Métrica | Valor | Umbral | Estado |
|---|---|---|---|
| VUs máximos | 200 | 200–500 | ✅ |
| Duración total | ~1 min 39 s (incl. graceful stop) | 1–2 min | ✅ |
| Iteraciones completadas | 1.209 | — | — |
| Peticiones totales (`http_reqs`) | 4.836 | — | — |
| Throughput | **48,4 req/s** (12,1 iter/s) | — | — |
| Latencia promedio | 2,88 s | — | — |
| Latencia mediana | 174,42 ms | — | — |
| Latencia **p90** | 9,08 s | — | — |
| Latencia **p95** | **9,44 s** | < 2000 ms | ❌ **FAIL** |
| Latencia máxima | 10,02 s | — | — |
| Tasa de error (`http_req_failed`) | **0,00 %** (0 de 4.836) | < 5 % | ✅ PASS |
| Checks correctos | **100,00 %** (4.836 de 4.836) | > 95 % | ✅ PASS |
| Datos recibidos | 53 MB | — | — |

> Exit code de k6: **99** (indica que al menos un umbral fue superado). El escaneo se completó sin interrupciones.

## 4. Análisis

- **¿Hubo degradación?** Sí, y marcada. La **mediana** (174 ms) es excelente, pero el promedio (2,88 s), el **p90 (9,08 s)** y el **p95 (9,44 s)** se disparan. Esto indica que, bajo 200 VUs concurrentes, una gran parte de las peticiones queda **encolada** esperando a que el único proceso Node.js las atienda. Juice Shop es monohilo y corre en un solo contenedor, por lo que la saturación del event loop aumenta el tiempo de espera (`http_req_waiting` ≈ p95).

- **¿Cumple el SLO?** **No.** Falla el umbral de latencia p95 (9,44 s frente a los 2.000 ms exigidos), con un margen enorme (≈4,7×). En cambio, **sí cumple** disponibilidad: 0 % de errores y 100 % de checks correctos. Es decir, el servidor **no se cayó ni devolvió errores**, pero respondió **mucho más lento de lo aceptable**. La degradación es de *rendimiento*, no de *disponibilidad*.

- **Conclusión de calidad (ISO/IEC 25010 – Eficiencia de desempeño):** el sistema **no satisface el comportamiento temporal** esperado bajo la carga objetivo. Este es un resultado real de la prueba y **no se maquilla**: constituye el hallazgo que alimenta el **Quality Gate de carga** del pipeline (p95<2000 ms), el cual **bloquearía el despliegue** con estas cifras.

- **Siguientes pasos recomendados:**
  1. **Prueba de estrés escalonada** (300 → 500 VUs) para encontrar el punto de quiebre donde además empiezan a aparecer errores. La variante ya está preparada (comentada) en el script.
  2. **Prueba de spike** (subida brusca a 500 VUs) para evaluar la recuperación.
  3. En producción: escalar horizontalmente (varias réplicas tras un balanceador), activar caché y revisar las consultas más lentas (`/api/Products`, búsqueda).
  4. Repetir la medición aislando recursos del contenedor para una comparación controlada.

## 5. Evidencias

- **EV13** – Terminal con el resumen de k6: los 4 checks ✓, `http_req_duration ✗ p(95)=9.44s`, `http_req_failed ✓ 0.00%`, `http_reqs 4836 (48.4/s)` y el mensaje final `thresholds on metrics 'http_req_duration' have been crossed`.
- **EV14** – Docker Desktop mostrando el uso de CPU y memoria del contenedor `juiceshop` durante la prueba.
