// STS-70 penceresini web servisine oynatir ve SLO ihlallerini sayar.
// Kullanim: k6 run -e OUT=sonuc.json loadgen/replay.js
import http from 'k6/http';
import { Rate } from 'k6/metrics';

const cfg = JSON.parse(open('../config.json'));
const stages = JSON.parse(open('./stages.json'));
const sloViolation = new Rate('slo_violation'); // 100 ms'yi asan ya da hatali istek orani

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

export default function () {
  const res = http.get(__ENV.URL || 'http://localhost:8080/', { timeout: '10s' });
  sloViolation.add(res.status !== 200 || res.timings.duration > cfg.slo_ms);
}

export function handleSummary(data) {
  const m = data.metrics;
  const line =
    `istek: ${m.http_reqs.values.count}  ` +
    `slo_ihlali: ${(m.slo_violation.values.rate * 100).toFixed(2)}%  ` +
    `p95: ${m.http_req_duration.values['p(95)'].toFixed(1)} ms\n`;
  return { stdout: line, [__ENV.OUT || 'summary.json']: JSON.stringify(data, null, 2) };
}
