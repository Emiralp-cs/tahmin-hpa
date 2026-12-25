// STS-70 penceresini web servisine oynatir ve SLO ihlallerini sayar.
// Kullanim: k6 run -e OUT=sonuc.json loadgen/replay.js
import http from 'k6/http';
import { Rate } from 'k6/metrics';

// Deney 3: k6 run -e CONFIG=config_deney3.json ... (varsayilan config.json)
const cfg = JSON.parse(open('../' + (__ENV.CONFIG || 'config.json')));
const stages = JSON.parse(open('../' + (cfg.stages_file || 'loadgen/stages.json')));
const sloViolation = new Rate('slo_violation'); // 100 ms'yi asan ya da hatali istek orani
// Deney 2: ayni oran iki faz icin ayrica olculur (kayitta 07:00-09:29 sabah, 09:30-10:29 firlatma)
const sloSabah = new Rate('slo_sabah');
const sloFirlatma = new Rate('slo_firlatma');
const FAZ_SINIRI = 150 * cfg.step_seconds; // 150. adim = kayitta 09:30, yani 2250 sn

export const options = {
  scenarios: {
    nasa: {
      executor: 'ramping-arrival-rate', // saniyede kac istek gidecegini biz belirleriz
      startRate: stages[0].target,
      timeUnit: '1s',
      preAllocatedVUs: 50,
      maxVUs: 500,
      stages: stages,
    },
  },
  summaryTrendStats: ['avg', 'med', 'p(95)', 'p(99)', 'max'],
};

export function setup() {
  return { t0: Date.now() }; // olcumun baslangic ani
}

export default function (data) {
  const res = http.get(__ENV.URL || 'http://localhost:8080/', { timeout: '10s' });
  const bad = res.status !== 200 || res.timings.duration > cfg.slo_ms;
  sloViolation.add(bad);
  const faz = (Date.now() - data.t0) / 1000 < FAZ_SINIRI ? sloSabah : sloFirlatma;
  faz.add(bad);
}

// Faz metrigi yoksa (olmamali) ozet yine de yazilsin
const pct = (x) => (x ? (x.values.rate * 100).toFixed(2) + '%' : 'yok');

export function handleSummary(data) {
  const m = data.metrics;
  const line =
    `istek: ${m.http_reqs.values.count}  ` +
    `slo_ihlali: ${(m.slo_violation.values.rate * 100).toFixed(2)}%  ` +
    `p95: ${m.http_req_duration.values['p(95)'].toFixed(1)} ms  ` +
    `sabah: ${pct(m.slo_sabah)}  firlatma: ${pct(m.slo_firlatma)}\n`;
  return { stdout: line, [__ENV.OUT || 'summary.json']: JSON.stringify(data, null, 2) };
}
