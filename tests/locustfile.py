import os
from locust import HttpUser, task, between

class ServerlessUser(HttpUser):
    # Simulate realistic user thinking time of 1 to 3 seconds
    wait_time = between(1, 3)

    def on_start(self):
        # Set up routing host header and image payload path
        self.host_header = {"Host": "coldstart-service.default.example.com"}
        self.image_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "test_image.jpg")
        
        # Read the test image bytes into memory once on startup
        if os.path.exists(self.image_path):
            with open(self.image_path, "rb") as f:
                self.image_bytes = f.read()
        else:
            self.image_bytes = b"dummy-image-bytes"

    @task(3)
    def resize_image(self):
        """Simulates a user uploading an image to the API"""
        files = {"image": ("test_image.jpg", self.image_bytes, "image/jpeg")}
        self.client.post("/resize", headers=self.host_header, files=files)

    @task(1)
    def view_home_page(self):
        """Simulates a user viewing the home UI"""
        self.client.get("/", headers=self.host_header)
