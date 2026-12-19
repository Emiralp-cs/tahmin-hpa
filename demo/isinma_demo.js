// Demo isinmasi: yuku pencerenin ilk degerine cikarir ve demo baslayana kadar sabit tutar.
// demo/basla.sh bu k6'yi durdurur. Kullanim: k6 run -e RATE=760 isinma_demo.js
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
        { duration: '1m', target: rate },
        { duration: '60m', target: rate },
      ],
    },
  },
};

export default function () {
  http.get(__ENV.URL || 'http://localhost:8080/', { timeout: '10s' });
}

export function handleSummary() {
  return {};
}
