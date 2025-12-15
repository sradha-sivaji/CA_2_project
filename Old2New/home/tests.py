from django.test import TestCase, Client
from django.urls import reverse
from .models import Order, TrackUpdate

class OrderModelTest(TestCase):
    def setUp(self):
        self.order = Order.objects.create(
            items_json='{"book_id":1,"quantity":2}',
            name="Test User",
            email="test@example.com",
            address="123 Street",
            city="Dublin",
            state="Leinster",
            zip_code="12345",
            phone="0000000000"
        )

    def test_order_str(self):
        self.assertIn("ORDER ID:", str(self.order))

    def test_order_data(self):
        self.assertEqual(self.order.city, "Dublin")
        self.assertTrue(self.order.items_json.startswith("{"))

class TrackUpdateModelTest(TestCase):
    def setUp(self):
        self.order = Order.objects.create(
            items_json="{}",
            name="Update User",
            email="update@example.com",
            address="Apt 5",
            city="Galway",
            state="Connacht",
            zip_code="54321",
            phone="1111111111"
        )
        self.update = TrackUpdate.objects.create(
            order=self.order,
            update="Order Received",
            daysleft="3"
        )

    def test_update_str(self):
        self.assertIn(str(self.order.order_id), str(self.update))

    def test_daysleft_field(self):
        self.assertEqual(self.update.daysleft, "3")

class TrackOrderViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.order = Order.objects.create(
            items_json='{"book_id":2,"quantity":1}',
            name="View User",
            email="view@example.com",
            address="North Ave",
            city="Cork",
            state="Munster",
            zip_code="99999",
            phone="2222222222"
        )
        self.update = TrackUpdate.objects.create(
            order=self.order,
            update="Preparing Shipment",
            daysleft="2"
        )

    def test_trackorder_get(self):
        response = self.client.get(reverse('trackorder'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/trackorder.html')

    def test_trackorder_post_valid(self):
        response = self.client.post(reverse('trackorder'), {
            'order_id': self.order.order_id
        })
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/updatepage.html')
        self.assertContains(response, str(self.order.order_id))  # verifies that correct order is being processed

    def test_trackorder_post_invalid(self):
        response = self.client.post(reverse('trackorder'), {
            'order_id': 99999  # ID that doesn't exist
        })
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/trackorder.html')
        self.assertNotIn("updatepage.html", [t.name for t in response.templates])  # ensures fallback template used