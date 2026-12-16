// Isinma: deneyden once yuku 0'dan pencerenin ilk degerine cikarir ve bekler.
// Boylece Y1 ve Y2 ayni, oturmus pod sayisiyla baslar. Bu kosu olcume girmez.
// Kullanim: k6 run -e RATE=300 loadgen/warmup.js
import http from 'k6/http';

const rate = Number(__ENV.RATE);

export const options = {
  scenarios: {
    isinma: {
      executor: 'ramping-arrival-rate',
      startRate: 5,
      timeUnit: '1s',
      preAllocatedVUs: 50,
      maxVUs: 500,
      stages: [
        { duration: '3m', target: rate }, // yavasca cik, HPA yetissin
        { duration: '5m', target: rate }, // sabit tut, yavas acilan pod'lar otursun (deney 1'de 2m)
      ],
    },
  },
};

export default function () {
  http.get(__ENV.URL || 'http://localhost:8080/', { timeout: '10s' });
}

export function handleSummary() {
  return {}; // ozet yazma
}
