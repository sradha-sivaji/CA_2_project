from django.shortcuts import render, HttpResponse, redirect, get_object_or_404
from .models import Item, Order, TrackUpdate, OrderUpdate
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .forms import SellItemForm, ContactForm
from django.core.mail import send_mail
from django.views.decorators.csrf import csrf_exempt
from django.template.loader import render_to_string
from xhtml2pdf import pisa
import io
import json

def loginsignup(request):
    return render(request, 'home/loginlink.html')

def home(request):
    current_session_cart = request.session.get('cart', {})
    print(f"\n🏠 HOME VIEW LOADED. Cart on arrival: {current_session_cart}")
    allProds = []
    # FIX: Used 'item_id' because your database does not have 'id'
    catprods = Item.objects.values('category', 'item_id')
    cats = {item['category'] for item in catprods}
    
    for cat in cats:
        prod = Item.objects.filter(category=cat)
        n = len(prod)
        allProds.append([prod, range(n)])
        
    params = {'allProds': allProds}
    return render(request, 'home/home.html', params)

def generate_pdf_receipt(request, order_id):
    order = Order.objects.get(order_id=order_id)
    items = json.loads(order.items_json)
    
    # FIX: Use 'item_id__in'
    selected_items = Item.objects.filter(item_id__in=[int(k) for k in items.keys()])
    
    item_details = []
    for item in selected_items:
        qty = items[str(item.item_id)]
        item_details.append({
            'name': item.name,  # FIX: Your DB uses 'name', not 'item_name'
            'price': item.price,
            'qty': qty,
            'total': qty * item.price
        })
    pdf_total = float(sum(x['total'] for x in item_details))

    html = render_to_string('receipt.html', {
        'order': order,
        'books': item_details, 
        'user': request.user,
        'total': pdf_total
    })

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="receipt.pdf"'
    pisa_status = pisa.CreatePDF(io.BytesIO(html.encode('UTF-8')), dest=response)
    return response if not pisa_status.err else HttpResponse('PDF creation failed')

def handleSignup(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['signupemail']
        fname = request.POST['fname']
        lname = request.POST['lname']
        pass1 = request.POST['pass1']
        pass2 = request.POST['pass2']

        if len(username) > 25:
            messages.error(request, "User name must be under 25 Characters")
            return redirect('/')
        if pass1 != pass2:
            messages.error(request, "Password do not match")
            return redirect('/')

        myuser = User.objects.create_user(username=username, email=email, password=pass2)
        myuser.first_name = fname
        myuser.last_name = lname
        myuser.save()
        messages.success(request, 'Your account has been created Successfully')
        return redirect('/')
    else:
        return HttpResponse('NOT ALLOWED')

def handleLogin(request):
    loginusername = request.POST['loginusername']
    loginpass = request.POST['loginpass']
    user = authenticate(username=loginusername, password=loginpass)
    if user is not None:
        login(request, user)
        messages.success(request, "Successfully Logged In")
        return redirect('/')
    else:
        messages.error(request, "Invalid Credentials")
        return redirect('/')

@login_required(login_url='/loginsignup')
def handleLogout(request):
    logout(request)
    messages.success(request, "Successfully logged out")
    return redirect('/')

@login_required(login_url='/loginsignup')
def sell_item(request):
    context = {'form': SellItemForm()}
    return render(request, "home/sell_item.html", context) 

@login_required(login_url='/loginsignup')
def save_item(request):
    if request.method == "POST":
        form = SellItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.sellername = request.user.username
            # FIX: item.name (Your DB field)
            item.slug = f"{item.brand}-{item.name}-{request.user.username}".replace(" ", "-").lower()
            item.save()
            messages.success(request, 'Your clothing item has been listed!')
            return redirect('/')
        else:
            messages.error(request, "Error listing item. Please check the form.")
    return redirect('/')

@login_required(login_url='/loginsignup')
def checkout(request):
    if request.method == "POST":
        items_json = request.session.get('cart')
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        address1 = request.POST.get('address1', '')
        address2 = request.POST.get('address2', '')
        city = request.POST.get('city', '')
        state = request.POST.get('state', '')
        zip_code = request.POST.get('zip_code', '')
        phone = request.POST.get('phone', '')

        # 1. Create the Order
        order = Order(
            items_json=str(items_json),
            name=name,
            email=email,
            address=address1 + " " + address2,
            city=city,
            state=state,
            zip_code=zip_code,
            phone=phone
        )
        order.save()
        
        # 2. SAVE TO TrackUpdate (The Original Table)
        # Note: We pass the 'order' object itself, not just the ID, because it's a ForeignKey
        update = TrackUpdate(
            order=order, 
            update="The order has been placed", 
            daysleft="7"  # Default days left
        )
        update.save()
        
        # 3. Clear Cart
        request.session['cart'] = {}
        
        thank = True
        id = order.order_id
        return render(request, 'home/checkout.html', {'thank': thank, 'id': id})

    # GET REQUEST LOGIC (Displaying the page)
    cart = request.session.get('cart', {})
    cart_items = []
    cart_total = 0
    
    if cart:
        ids = list(cart.keys())
        products = Item.objects.filter(item_id__in=ids)
        for product in products:
            qty = cart.get(str(product.item_id))
            total_price = product.price * qty
            cart_total += total_price
            cart_items.append({
                'id': product.item_id,
                'name': product.name,
                'image': product.image,
                'price': product.price,
                'qty': qty,
                'total': total_price
            })
            
    return render(request, 'home/checkout.html', {'cart_items': cart_items, 'cart_total': cart_total})

# In home/views.py

# In home/views.py

@csrf_exempt
def add_to_cart(request):
    try:
        item_id = request.POST.get('item_id') 
        if not item_id:
            raise ValueError("No item_id received")

        item_id = str(item_id)
        cart = request.session.get('cart', {})
        
        # 1. Update Cart Content
        cart.pop('', None)
        cart[item_id] = cart.get(item_id, 0) + 1
        
        request.session['cart'] = cart
        request.session.modified = True 
        
        # --- CRITICAL FIX START: Structure data for cart_popover.html ---
        
        item_ids = [int(k) for k in cart.keys() if k.isdigit()]
        selected_items = Item.objects.filter(item_id__in=item_ids)
        
        cart_total = 0
        cart_details = [] # <--- NEW LIST

        for item in selected_items:
            item_id_str = str(item.item_id)
            qty = cart.get(item_id_str, 0)
            
            if qty > 0:
                total_price = item.price * qty
                cart_total += total_price
                
                # Populate the new list with the structure the template expects
                cart_details.append({
                    'item': item,
                    'qty': qty,
                    'total_price': total_price
                })
        
        # 2. Render the template
        cart_html = render_to_string('home/cart_popover.html', {
            # Change the context here: pass cart_details instead of 'items' and 'cart' separately
            'cart_details': cart_details, 
            'cart_total': cart_total
        })
        # --- CRITICAL FIX END ---
        
        return JsonResponse({
            'cart_count': sum(cart.values()), 
            'cart_html': cart_html
        })

    except Exception as e:
        print("ERROR add_to_cart:", e) 
        return JsonResponse({'error': str(e)}, status=500)
    
    # In home/views.py

@csrf_exempt
def remove_item(request):
    """Handles removing an item completely from the session cart."""
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        
        if item_id:
            cart = request.session.get('cart', {})
            item_id_str = str(item_id)
            
            if item_id_str in cart:
                # Remove the item completely from the cart dictionary
                cart.pop(item_id_str)
                
                request.session['cart'] = cart
                # CRITICAL: Force the session to save the change
                request.session.modified = True
                
                return JsonResponse({'status': 'removed', 'cart_count': sum(cart.values())})
                
        # If item_id is missing or item not found in cart
        return JsonResponse({'status': 'error', 'message': 'Item not found in cart'}, status=400)
        
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=400)

# In home/views.py

def load_initial_cart(request):
    """
    Retrieves cart data, pre-processes it to include quantity, and renders popover HTML.
    This entirely bypasses reliance on the custom |get_item template filter.
    """
    cart = request.session.get('cart', {})
    
    if not cart:
        empty_html = '<p class="mb-0 text-center p-3 text-white">Your cart is empty 🛒</p>'
        return JsonResponse({'cart_count': 0, 'cart_html': empty_html})
        
    item_ids = [int(k) for k in cart.keys() if k.isdigit()]
    
    # 1. Fetch Item objects
    selected_items = Item.objects.filter(item_id__in=item_ids)
    
    cart_total = 0
    
    # 2. Create a unified list of data for the template (e.g., {'item': Item, 'qty': 3})
    #    The template will now loop over 'cart_details' instead of 'items'.
    cart_details = []
    
    for item in selected_items:
        item_id_str = str(item.item_id)
        qty = cart.get(item_id_str, 0)
        
        if qty > 0:
            total_price = item.price * qty
            cart_total += total_price
            
            cart_details.append({
                'item': item,
                'qty': qty,
                'total_price': total_price
            })

    # 3. Render the popover template
    cart_html = render_to_string('home/cart_popover.html', {
        'cart_details': cart_details, # NEW: Pass the pre-processed list
        'cart_total': cart_total,    # Pass the total
        'cart': cart                 # Keep original 'cart' for backwards compatibility
    }, request=request)

    return JsonResponse({
        'cart_count': sum(cart.values()),
        'cart_html': cart_html
    })
    
def TrackOrder(request):
    if request.method == "POST":
        order_id = request.POST.get('order_id')
        
        # --- 1. SAFETY CHECK: Check if empty ---
        if not order_id or order_id.strip() == "":
            return render(request, 'home/trackorder.html', {'error': "⚠️ Please enter a valid Order ID."})

        try:
            # --- 2. QUERY THE DATABASE ---
            # We explicitly convert to int to catch non-number inputs like "abc" safely
            # If order_id is just numbers, this works fine.
            # If it fails, it jumps to 'except ValueError' below.
            order = Order.objects.get(order_id=order_id)
            
            # Query the updates
            updates = TrackUpdate.objects.filter(order=order).order_by('-timestamp')
            
            return render(request, 'home/updatepage.html', {'updates': updates, 'order_id': order_id})
            
        except Order.DoesNotExist:
            return render(request, 'home/trackorder.html', {'error': "❌ Tracking ID not found."})
            
        except ValueError:
            # This catches cases where the user types letters instead of numbers
            return render(request, 'home/trackorder.html', {'error': "❌ Order ID must be a number."})
            
    return render(request, 'home/trackorder.html')

def ajax_clear_cart(request):
    request.session['cart'] = {}
    request.session.modified = True
    return JsonResponse({'status': 'cleared', 'cart_count': 0})

@csrf_exempt
def increment_cart(request):
    item_id = request.POST.get('item_id')
    cart = request.session.get('cart', {})
    cart[item_id] = cart.get(item_id, 0) + 1
    request.session['cart'] = cart
    request.session.modified = True
    return JsonResponse({'status': 'incremented'})

@csrf_exempt
def decrement_cart(request):
    item_id = request.POST.get('item_id')
    cart = request.session.get('cart', {})
    if cart.get(item_id, 0) > 1:
        cart[item_id] -= 1
    else:
        cart.pop(item_id, None)
    request.session['cart'] = cart
    request.session.modified = True
    return JsonResponse({'status': 'decremented'})

def search(request):
    searchquery = request.GET.get('search', '')
    if len(searchquery) < 3:
        messages.error(request, 'Please enter more than 3 characters')
        return redirect('/')
    
    # FIX: name__icontains (Matches your database)
    results = Item.objects.filter(name__icontains=searchquery) | \
              Item.objects.filter(brand__icontains=searchquery) | \
              Item.objects.filter(category__icontains=searchquery)
              
    return render(request, 'home/search.html', {'allposts': results, 'search': searchquery})

def contact(request):
    form = ContactForm(request.POST or None)
    if form.is_valid():
        name = form.cleaned_data.get("name")
        return render(request, 'home/contact.html', {'name': name})
    return render(request, 'home/contact.html', {'form': form})

def product_view(request, myid):
    # Fetch the item using the ID
    product = get_object_or_404(Item, item_id=myid)
    return render(request, 'home/prod_view.html', {'product': product})