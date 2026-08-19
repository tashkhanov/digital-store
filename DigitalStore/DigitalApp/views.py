from itertools import product

import stripe
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import DetailView, ListView
from django.db.models import Q
from unicodedata import category
from django.contrib.auth import login, logout
from django.contrib import messages
from .forms import LoginForm, RegisterForm, DeliveryForm, EditAccountForm, EditCustomerForm
from .models import *
from .utils import CartForAuthenticatedUser, cart_info
from DigitalStore.settings import STRIPE_SECRET_KEY

# Create your views here.
categories = Category.objects.all()


def home(request):
    products = Product.objects.all().order_by('-created_at')
    banners = MainBanner.objects.all().order_by('-id')
    promotions = Promotion.objects.all()

    if request.user.is_authenticated:
        favorites = FavoriteProduct.objects.filter(user=request.user)
        fav_products = [f.product for f in favorites]
    else:
        fav_products = []

    context = {
        'products': products,
        'categories': categories,
        'banners': banners,
        'promotions': promotions,
        'fav_products': fav_products,
        'title': 'Главная'
    }

    return render(request, 'index.html', context)


def login_view(request):
    if not request.user.is_authenticated:
        if request.method == 'POST':
            form = LoginForm(data=request.POST)
            if form.is_valid():
                user = form.get_user()
                if user:
                    login(request, user)
                    return redirect('index')

            messages.error(request, 'Неверный логин или пароль')
            return redirect('login')
    else:
        return redirect('login')

    context = {
        'title': 'Авторизация',
        'form': LoginForm(),
        'categories': categories,
    }
    return render(request, 'login.html', context)


def register_view(request):
    if not request.user.is_authenticated:
        if request.method == 'POST':
            form = RegisterForm(data=request.POST)
            phone = request.POST.get('phone_number')
            photo = request.FILES.get('photo')

            if form.is_valid():
                user = form.save()

                ProfileCustomer.objects.create(
                    user=user,
                    phone=phone,
                    image=photo
                )

                login(request, user)
                return redirect('index')
            else:
                for err in form.errors:
                    messages.error(request, form.errors[err].as_text())
            return redirect('register')

    else:
        return redirect('index')

    context = {
        'title': 'Регистрация',
        'form': RegisterForm(),
        'categories': categories,
    }
    return render(request, 'registration.html', context)


def logout_view(request):
    logout(request)
    return redirect('index')


class ProductDetail(DetailView):
    model = Product
    context_object_name = 'product'
    template_name = 'product_detail.html'

    def get_context_data(self, **kwargs):
        context = super(ProductDetail, self).get_context_data()
        product = context['product']
        context['title'] = product.name
        same_products = Product.objects.filter(
            category=product.category, brand=product.brand).exclude(pk=product.pk)[:6]
        context['same_products'] = same_products
        same_colors = Product.objects.filter(unique_name=product.unique_name)
        context['same_colors'] = same_colors
        context['categories'] = Category.objects.all()
        return context


def filter_products(request, products):
    brand = request.GET.get('brand')
    price_from = request.GET.get('price_from')
    price_till = request.GET.get('price_till')
    color_code = request.GET.get('color_code')

    if brand:
        products = products.filter(brand__name=brand)
    if price_from:
        products = products.filter(price__gte=price_from)
    if price_till:
        products = products.filter(price__lte=price_till)
    if color_code:
        products = products.filter(color_code=color_code)

    return products


class ProductByCategory(ListView):
    model = Product
    context_object_name = 'products'
    template_name = 'category_page.html'
    paginate_by = 3

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        products = Product.objects.filter(category=self.category)
        products = filter_products(self.request, products)

        return products

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.category.name
        context['category'] = self.category
        context['categories'] = Category.objects.all()
        context['brands'] = Brand.objects.filter(products__category=self.category).distinct()
        context['price_values'] = [i for i in range(100000, 30000000, 500000)]
        context['color_codes'] = Product.objects.filter(category=self.category).values_list(
            'color_code', flat=True).distinct()

        if self.request.user.is_authenticated:
            favorites = FavoriteProduct.objects.filter(user=self.request.user)
            context['fav_products'] = [f.product for f in favorites]
        else:
            context['fav_products'] = []

        return context


class SearchListView(ListView):
    model = Product
    template_name = 'category_page.html'
    context_object_name = 'products'
    paginate_by = 3

    def get_queryset(self):
        query = self.request.GET.get('q')
        queryset = Product.objects.all()
        if query:
            queryset = queryset.filter(Q(name__icontains=query))

        queryset = filter_products(self.request, queryset)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get('q')
        context['title'] = f'Поиск по запросу: "{query}"' if query else 'Поиск'
        context['categories'] = Category.objects.all()
        context['brands'] = Brand.objects.filter(products__in=self.object_list).distinct()
        context['price_values'] = [i for i in range(200000, 30000000, 500000)]
        context['color_codes'] = Product.objects.filter(
            id__in=self.object_list.values_list('id', flat=True)
        ).values_list('color_code', flat=True).distinct().exclude(color_code="")

        if self.request.user.is_authenticated:
            favorites = FavoriteProduct.objects.filter(user=self.request.user)
            context['fav_products'] = [f.product for f in favorites]
        else:
            context['fav_products'] = []

        return context


@login_required(login_url='login')
def profile_customer_view(request):
    profile = ProfileCustomer.objects.get(user=request.user)
    orders = Order.objects.filter(customer=profile).order_by('-created_at')

    context = {
        'title': f'Профиль: {request.user.username}',
        'profile': profile,
        'orders': orders,
        'categories': categories,
    }

    return render(request, 'profile.html', context)

@login_required(login_url='login')
def change_profile_view(request):
    user = request.user
    profile = ProfileCustomer.objects.get(user=user)

    if request.method == 'POST':
        user_form = EditAccountForm(request.POST, instance=user)
        profile_form = EditCustomerForm(request.POST, request.FILES, instance=profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile')
    else:
        user_form = EditAccountForm(instance=user)
        profile_form = EditCustomerForm(instance=profile)

    context = {
        'title': 'Редактирование профиля',
        'user_form': user_form,
        'profile_form': profile_form,
        'categories': categories,
    }
    return render(request, 'profile_edit.html', context)


@login_required(login_url='login')
def favorite_view(request):
    user = User.objects.get(pk=request.user.pk)
    products = FavoriteProduct.objects.filter(user=user)
    favorites = FavoriteProduct.objects.filter(user=request.user)
    fav_products = [i.product for i in favorites]

    context = {
        'title': 'Избранные товары',
        'products': products,
        'categories': categories,
        'fav_products': fav_products
    }

    return render(request, 'favorite.html', context)


@login_required(login_url='login')
def save_favorite_product(request, slug):
    user = request.user
    product = get_object_or_404(Product, slug=slug)

    fav = FavoriteProduct.objects.filter(user=user, product=product)

    if fav.exists():
        fav.delete()
    else:
        FavoriteProduct.objects.create(user=user, product=product)

    return redirect(request.META.get('HTTP_REFERER', 'index'))


# корзина

@login_required(login_url='login')
def add_or_delete_view(request, slug, action):
    user_cart = CartForAuthenticatedUser(request, slug, action)
    next_page = request.META.get('HTTP_REFERER', 'index')
    return redirect(next_page)


@login_required(login_url='login')
def my_cart_view(request):
    cart = cart_info(request)
    context = {
        'title': 'Корзина',
        'products_cart': cart['products_cart'],
        'cart_price': cart['cart_price'],
        'cart_quantity': cart['cart_quantity'],
        'categories': categories
    }
    return render(request, 'card_goods.html', context)


@login_required(login_url='login')
def clear_cart_view(request):
    user_cart = CartForAuthenticatedUser(request)
    user_cart.clear_cart()
    return redirect('my_cart')


# платежка

@login_required(login_url='login')
def checkout_view(request):
    cart = cart_info(request)
    if cart['products_cart']:
        regions = Region.objects.all()
        dict_city = {i.pk: [[j.name, j.pk] for j in i.cities.all()] for i in regions}

        context = {
            'products_cart': cart['products_cart'],
            'cart': cart['cart'],
            'cart_price': cart['cart_price'],
            'title': 'Оформление заказа',
            'form': DeliveryForm(),
            'dict_city': dict_city,
            'categories': categories
        }

        return render(request, 'make_order.html', context)
    else:
        return redirect('index')


@login_required(login_url='login')
def create_checkout_session(request):
    stripe.api_key = STRIPE_SECRET_KEY
    if request.method == 'POST':
        cart = cart_info(request)
        price = cart['cart_price']

        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd', # доллары из-за того что в сумах выдавало ошибку из-за огромных цифр
                    'product_data': {'name': 'Заказ в DigitalStore'},
                    'unit_amount': int(price / 12500) * 100 # конвертация в центы
                },
                'quantity': 1
            }],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('success')),
            cancel_url=request.build_absolute_uri(reverse('checkout'))
        )

        request.session[f'form_{request.user.pk}'] = request.POST
        return redirect(session.url)


@login_required(login_url='login')
def success_payment(request):
    cart = cart_info(request)
    try:
        form = request.session.get(f'form_{request.user.pk}')
        request.session.pop(f'form_{request.user.pk}')
    except:
        form = False

    if cart['products_cart'] and form:
        ship_form = DeliveryForm(data=form)
        if ship_form.is_valid():
            delivery = ship_form.save(commit=False)
            delivery.customer = ProfileCustomer.objects.get(user=request.user)
            delivery.save()

            cart_user = CartForAuthenticatedUser(request)
            cart_user.save_order(delivery)
            cart_user.clear_cart()
        else:
            return redirect('checkout')

        context = {'title': 'Успешная оплата', 'categories': categories}
        return render(request, 'success.html', context)

    else:
        return redirect('index')
