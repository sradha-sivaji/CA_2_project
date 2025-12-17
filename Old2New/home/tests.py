import ast
import json
from django.test import TestCase, Client
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from .models import Item, Order, TrackUpdate
from django.contrib.auth.models import User

# --- Setup for relational tests ---
# We need an Item model entry for Order/TrackUpdate tests that check item names
class TestDataSetup(TestCase):
    def setUp(self):
        super().setUp()
        self.item1 = Item.objects.create(
            item_id=1,
            name="Vintage Blazer",
            brand="Zara",
            category="Jackets",
            condition="Excellent",
            price=50.00,
            sellername="testuser"
        )
        self.item2 = Item.objects.create(
            item_id=2,
            name="Denim Skirt",
            brand="Levi's",
            category="Skirts",
            condition="Good",
            price=25.00,
            sellername="testuser"
        )
        self.user = User.objects.create_user(username='tester', password='password')
        self.client.login(username='tester', password='password')

# --- 1. Order Model Tests ---

class OrderModelTest(TestDataSetup):
    def setUp(self):
        super().setUp()
        self.order = Order.objects.create(
            items_json=f'{{"1": 2, "2": 1}}', # 2 Blazers, 1 Skirt
            name="Test User",
            email="test@example.com",
            address="123 Street",
            city="Dublin",
            state="Leinster",
            zip_code="12345",
            phone="0871234567"
        )

    def test_order_str(self):
        """Tests that the Order's __str__ method returns the ORDER ID."""
        self.assertIn(f"ORDER ID: {self.order.order_id}", str(self.order))

    def test_order_data_retrieval(self):
        """Verifies basic field retrieval."""
        self.assertEqual(self.order.city, "Dublin")
        self.assertTrue(self.order.items_json.startswith("{"))

    # New Test 1: Order creation with empty JSON
    def test_order_creation_with_empty_json(self):
        """Ensures an order can be created successfully even if the cart was empty ({})."""
        empty_order = Order.objects.create(
            items_json="{}", 
            name="Empty Cart",
            email="empty@cart.com",
            address="404 Place",
            city="NoWhere",
            state="Null",
            zip_code="00000",
            phone="0000000000"
        )
        self.assertEqual(empty_order.items_json, "{}")
        self.assertIsNotNone(empty_order.order_id)

    # New Test 2: Order name field check
    def test_order_name_field(self):
        """Checks that the name field is correctly populated and retrievable."""
        self.assertEqual(self.order.name, "Test User")
    
    # New Test 3: Order address field check (assumes it handles the full string)
    def test_order_address_field(self):
        """Verifies the address field is correctly stored (even if concatenated elsewhere)."""
        self.assertEqual(self.order.address, "123 Street")
        
    # New Test 4: Order unique ID check
    def test_order_unique_id(self):
        """Ensures that every new order object is created with a unique order_id."""
        second_order = Order.objects.create(
            items_json='{"1": 1}', 
            name="Second User",
            email="second@test.com",
            address="456 Road",
            city="Cork",
            state="Munster",
            zip_code="54321",
            phone="0867654321"
        )
        self.assertNotEqual(self.order.order_id, second_order.order_id)
        
    # New Test 5: Email field format (Test for IntegrityError if email field constraints were applied)
    def test_email_field_format_integrity(self):
        """Tests saving a potentially invalid email to check database integrity."""
        # Django's models.EmailField often handles this integrity check automatically
        try:
            Order.objects.create(
                items_json="{}", 
                name="Bad Email",
                email="not-an-email",
                address="Bad street",
                city="Test",
                state="Test",
                zip_code="123",
                phone="123"
            )
        except ValidationError:
            pass # Expecting a ValidationError if validation is enabled, but typically DB accepts the string

# --- 2. TrackUpdate Model Tests ---

class TrackUpdateModelTest(TestDataSetup):
    def setUp(self):
        super().setUp()
        self.order = Order.objects.create(
            items_json="{}", 
            name="Update User",
            email="update@example.com",
            address="Apt 5",
            city="Galway",
            state="Connacht",
            zip_code="54321",
            phone="0911234567"
        )
        self.update = TrackUpdate.objects.create(
            order=self.order,
            update="Order Received",
            daysleft="3"
        )

    def test_update_str(self):
        """Tests that the update string contains the associated order ID."""
        self.assertIn(str(self.order.order_id), str(self.update))

    def test_daysleft_field(self):
        """Verifies the daysleft field value."""
        self.assertEqual(self.update.daysleft, "3")

    # New Test 1: Multiple updates per order
    def test_multiple_updates_per_order(self):
        """Ensures an Order object can correctly have multiple associated TrackUpdate records."""
        update2 = TrackUpdate.objects.create(
            order=self.order,
            update="In Transit",
            daysleft="1"
        )
        updates = TrackUpdate.objects.filter(order=self.order)
        self.assertEqual(updates.count(), 2)

    # New Test 2: Timestamp auto-generation
    def test_timestamp_auto_generation(self):
        """Verifies that the timestamp field is automatically set upon creation."""
        self.assertIsNotNone(self.update.timestamp)
    
    # New Test 3: TrackUpdate update content
    def test_trackupdate_update_content(self):
        """Verifies that a specific, long update string is stored and retrieved correctly."""
        long_update_string = "Your parcel has been handed over to the final mile carrier in the sorting facility."
        long_update = TrackUpdate.objects.create(
            order=self.order,
            update=long_update_string,
            daysleft="1"
        )
        self.assertEqual(long_update.update, long_update_string)
        
    # New Test 4: Update deletion cascades
    def test_update_deletion_cascades(self):
        """Ensures that deleting the parent Order object also deletes its TrackUpdate records."""
        # Create a second update to be sure
        TrackUpdate.objects.create(order=self.order, update="Second Update", daysleft="1")
        
        order_id = self.order.order_id
        
        # Delete the order
        self.order.delete()
        
        # Assert that no updates exist for the deleted order ID
        self.assertEqual(TrackUpdate.objects.filter(order__order_id=order_id).count(), 0)

    # New Test 5: Days left is zero
    def test_daysleft_is_zero(self):
        """Tests that daysleft can be zero (Delivered/Completed status)."""
        delivered_update = TrackUpdate.objects.create(
            order=self.order,
            update="Delivered",
            daysleft="0"
        )
        self.assertEqual(delivered_update.daysleft, "0")
        
    # New Test 6: Order with no update record
    def test_order_with_no_update_record(self):
        """Tests the scenario where an order exists but has *no* associated TrackUpdate records yet."""
        new_order = Order.objects.create(
            items_json="{}", 
            name="New Order",
            email="new@order.com",
            address="Temp",
            city="Temp",
            state="Temp",
            zip_code="11111",
            phone="1111111111"
        )
        self.assertEqual(TrackUpdate.objects.filter(order=new_order).count(), 0)


# --- 3. TrackOrder View Tests ---

class TrackOrderViewTest(TestDataSetup):
    def setUp(self):
        super().setUp()
        self.order = Order.objects.create(
            items_json=f'{{"1": 2}}',
            name="View User",
            email="view@example.com",
            address="North Ave",
            city="Cork",
            state="Munster",
            zip_code="99999",
            phone="0851112223"
        )
        self.update1 = TrackUpdate.objects.create(
            order=self.order,
            update="Preparing Shipment",
            daysleft="2"
        )
        # Create a newer update
        self.update2 = TrackUpdate.objects.create(
            order=self.order,
            update="Out for Delivery",
            daysleft="1"
        )
        self.url = reverse('trackorder')

    def test_trackorder_get(self):
        """Tests that the initial GET request loads the form correctly."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/trackorder.html')

    def test_trackorder_post_valid(self):
        """Tests successful POST with a valid order ID."""
        response = self.client.post(self.url, {
            'order_id': self.order.order_id
        })
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/updatepage.html')
        self.assertContains(response, str(self.order.order_id)) 

    def test_trackorder_post_invalid(self):
        """Tests POST with a non-existent order ID."""
        response = self.client.post(self.url, {
            'order_id': 99999 
        })
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/trackorder.html')
        self.assertContains(response, "❌ Tracking ID not found.") # New: Check for the error message

    # New Test 1: POST with empty ID
    def test_trackorder_post_empty_id(self):
        """Simulates submitting the form with an empty order_id field."""
        response = self.client.post(self.url, {'order_id': ""})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/trackorder.html')
        self.assertContains(response, "⚠️ Please enter a valid Order ID.")
        
    # New Test 2: POST with non-numeric ID
    def test_trackorder_post_non_numeric_id(self):
        """Simulates submitting non-numeric data as the order_id."""
        response = self.client.post(self.url, {'order_id': "InvalidID"})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/trackorder.html')
        self.assertContains(response, "❌ Order ID must be a number.")
        
    # New Test 3: Displays latest update
    def test_trackorder_displays_latest_update(self):
        """Confirms that updatepage.html displays the most recent update."""
        response = self.client.post(self.url, {'order_id': self.order.order_id})
        self.assertEqual(response.status_code, 200)
        
        # Check that the latest update (update2: "Out for Delivery") is prominently displayed.
        # This relies on the view ordering updates by timestamp descending.
        self.assertContains(response, "Out for Delivery")
        self.assertNotContains(response, "Preparing Shipment") # Assuming only the latest is primary

    # New Test 4: Track valid order with no updates
    def test_trackorder_with_no_updates(self):
        """Tests tracking a valid order that has zero associated TrackUpdate records."""
        # Delete the existing updates for this order
        TrackUpdate.objects.filter(order=self.order).delete()
        
        response = self.client.post(self.url, {'order_id': self.order.order_id})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/updatepage.html')
        self.assertContains(response, "Awaiting Updates") 

    # New Test 5: Track order security (No CSRF token)
    def test_trackorder_security_csrf(self):
        """Sends a POST request without a CSRF token. Should result in a 403 Forbidden."""
        # Use a fresh client instance that hasn't read the CSRF cookie
        response = Client().post(self.url, {'order_id': self.order.order_id})
        self.assertEqual(response.status_code, 403)
        
    # New Test 6: Displays estimated days left
    def test_trackorder_displays_daysleft(self):
        """Checks that the estimated days left from the latest update is displayed."""
        response = self.client.post(self.url, {'order_id': self.order.order_id})
        self.assertEqual(response.status_code, 200)
        # Check that the days left from the LATEST update (daysleft="1") is present.
        self.assertContains(response, "1 days")