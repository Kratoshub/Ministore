from decimal import Decimal

from django.contrib import messages
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import CheckoutForm
from .models import Category, Order, OrderItem, Product

def _get_cart(request):
    return request.session.get('cart', {})

def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def _cart_summary(request):
    cart = _get_cart(request)
    product_ids = [int(pid) for pid in cart.keys() if str(pid).isdigit()]
    products = Product.objects.filter(id__in=product_ids)

    items = []
    total = Decimal("0.00")
    for product in products:
        qty = int(cart.get(str(product.id), 0) or 0)
        if qty <= 0:
            continue
        line_total = (product.price or Decimal("0.00")) * Decimal(qty)
        total += line_total
        items.append({"product": product, "qty": qty, "line_total": line_total})

    return items, total

def product_list(request):
    query = (request.GET.get("q") or "").strip()
    cat_slug = (request.GET.get("cat") or "").strip()
    products_qs = Product.objects.select_related("category").all().order_by("name")
    if query:
        products_qs = products_qs.filter(name__icontains=query) | products_qs.filter(description__icontains=query)

    current_category = None
    if cat_slug:
        current_category = Category.objects.filter(slug=cat_slug).first()
        if current_category:
            products_qs = products_qs.filter(category=current_category)

    paginator = Paginator(products_qs, 9)
    page_obj = paginator.get_page(request.GET.get("page"))
    categories = Category.objects.all()
    return render(
        request,
        "store/product_list.html",
        {
            "page_obj": page_obj,
            "products": page_obj.object_list,
            "q": query,
            "categories": categories,
            "current_category": current_category,
        },
    )


def product_detail(request, product_id):
    product = Product.objects.filter(id=product_id).first()
    if not product:
        raise Http404("Product not found")
    return render(request, "store/product_detail.html", {"product": product})

def add_to_cart(request, product_id):
    cart = _get_cart(request)
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    _save_cart(request, cart)
    next_url = request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect('cart')

def remove_from_cart(request, product_id):
    cart = _get_cart(request)
    key = str(product_id)
    if key in cart:
        cart[key] -= 1
        if cart[key] <= 0:
            del cart[key]
        _save_cart(request, cart)
    return redirect('cart')


def remove_item(request, product_id):
    cart = _get_cart(request)
    key = str(product_id)
    if key in cart:
        del cart[key]
        _save_cart(request, cart)
    return redirect('cart')

def cart(request):
    items, total = _cart_summary(request)
    return render(request, 'store/cart.html', {'items': items, 'total': total})

def checkout(request):
    items, total = _cart_summary(request)
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("product_list")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                full_name=form.cleaned_data["full_name"],
                email=form.cleaned_data.get("email", ""),
                phone=form.cleaned_data.get("phone", ""),
                address=form.cleaned_data.get("address", ""),
                city=form.cleaned_data.get("city", ""),
                state=form.cleaned_data.get("state", ""),
                postal_code=form.cleaned_data.get("postal_code", ""),
            )

            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    quantity=item["qty"],
                    unit_price=item["product"].price,
                )

            order.recalc_totals()
            order.save(update_fields=["subtotal", "total"])

            request.session["cart"] = {}
            request.session["last_order_id"] = order.id
            request.session.modified = True

            return redirect("order_success", order_id=order.id)
    else:
        form = CheckoutForm()

    return render(request, "store/checkout.html", {"items": items, "total": total, "form": form})


def order_success(request, order_id):
    last_order_id = request.session.get("last_order_id")
    if int(last_order_id or 0) != int(order_id):
        raise Http404("Order not found")

    order = Order.objects.prefetch_related("items", "items__product").filter(id=order_id).first()
    if not order:
        raise Http404("Order not found")

    return render(request, "store/order_success.html", {"order": order})