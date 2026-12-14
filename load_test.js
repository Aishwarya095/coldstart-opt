import http from 'k6/http';
import { check, sleep } from 'k6';

// Read the image file as a binary array
const imageBin = open('/home/aishwarya/coldstart-opt/test_image.jpg', 'b');

export const options = {
  stages: [
    { duration: '30s', target: 10 },  // Phase 1: Ramp up to 10 concurrent users
    { duration: '30s', target: 50 },  // Phase 2: Ramp up to 50 concurrent users
    { duration: '30s', target: 100 }, // Phase 3: Ramp up to 100 concurrent users
    { duration: '30s', target: 500 }, // Phase 4: Ramp up to 500 concurrent users (max stress)
    { duration: '30s', target: 0 },   // Phase 5: Ramp down to 0 users (scales container down to zero)
  ],
  thresholds: {
    http_req_failed: ['rate<0.05'],   // Allow up to 5% failure tolerance during high cold starts
  },
};

export default function () {
  const url = 'http://192.168.49.2:30113/resize';
  
  const headers = {
    'Host': 'coldstart-service.default.example.com',
  };

  const data = {
    image: http.file(imageBin, 'test_image.jpg', 'image/jpeg'),
  };

  // Execute the request
  const res = http.post(url, data, { headers: headers });

  // Validate that the request was successful
  check(res, {
    'status is 200': (r) => r.status === 200,
  });

  sleep(1); // Wait 1 second before next user action
}
