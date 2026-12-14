// Sabit hizda yuk: kapasite olcumu icin. Kullanim: k6 run -e RATE=100 loadgen/constant.js
import http from 'k6/http';

export const options = {
  scenarios: {
    sabit: {
      executor: 'constant-arrival-rate',
      rate: Number(__ENV.RATE || 100),
      timeUnit: '1s',
      duration: '3m',
      preAllocatedVUs: 20,
      maxVUs: 100,
    },
  },
};

export default function () {
  http.get('http://localhost:8080/');
}
