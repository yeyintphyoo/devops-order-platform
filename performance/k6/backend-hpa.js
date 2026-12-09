import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://order.test';

export const options = {
    stages: [
        { duration: '30s', target: 10 },
        { duration: '60s', target: 25 },
        { duration: '60s', target: 50 },
        { duration: '180s', target: 50 },
        { duration: '30s', target: 0 },
    ],
    thresholds: {
        http_req_failed: [
            {
                threshold: 'rate<0.01',
                abortOnFail: true,
                delayAbortEval: '30s',
            },
        ],
        http_req_duration: ['p(95)<1000'],
        checks: ['rate>0.99'],
    },
};

export default function () {
    const response = http.get(`${BASE_URL}/products`, {
        timeout: '5s',
    });

    check(response, {
        'HTTP status is 200': (r) => r.status === 200,
        'Response contains products': (r) =>
            r.status === 200 && r.body.includes('Laptop'),
    });

    sleep(0.1);
}