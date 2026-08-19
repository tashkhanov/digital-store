from django.contrib.auth.models import User
from django.db import models
from colorfield.fields import ColorField
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название категории')
    slug = models.SlugField(unique=True, max_length=200, verbose_name='URL')
    icon = models.FileField(upload_to='icons/', verbose_name='Иконка категории')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('category', kwargs={'slug': self.slug})


class Brand(models.Model):
    name = models.CharField(max_length=100, verbose_name='Бренд')

    class Meta:
        verbose_name = 'Бренд'
        verbose_name_plural = 'Бренды'

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE, verbose_name='Категория')
    brand = models.ForeignKey(Brand, related_name='products', on_delete=models.CASCADE, verbose_name='Бренд')
    name = models.CharField(max_length=200, verbose_name='Название товара')
    slug = models.SlugField(max_length=200, verbose_name='URL', unique=True)
    image = models.ImageField(upload_to='products/', verbose_name='Фото товара')
    price = models.IntegerField(default=1000, verbose_name='Цена')
    discount = models.IntegerField(default=0, verbose_name='Скидка %')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    color_code = ColorField(default='#000000', verbose_name='Код цвета')
    warranty = models.CharField(max_length=20, verbose_name='Срок гарантии', null=True, blank=True)
    quantity = models.IntegerField(default=10, verbose_name='Количество товара')
    unique_name = models.CharField(max_length=200,
                                   verbose_name='Уникальное имя товара (УБРАТЬ ЦВЕТ ИЗ НАЗВАНИЯ)',
                                   null=True, blank=True)

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'

    def __str__(self):
        return self.name

    def get_price(self):
        if self.discount:
            p = self.price - int(self.price * self.discount / 100)
            return p
        else:
            return self.price

    def first_photo(self):
        if self.image:
            try:
                return self.image.first().image.url
            except:
                return ''
        else:
            return ''

    def get_absolute_url(self):
        return reverse('detail', kwargs={'slug': self.slug})

    def is_favorite(self, user):
        return FavoriteProduct.objects.filter(user=user, product=self).exists()


class ProductCharacteristic(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар', related_name='characteristics')
    name = models.CharField(max_length=100, verbose_name='Название характеристики')
    value = models.CharField(max_length=100, verbose_name='Значение')

    class Meta:
        verbose_name = 'Характеристика'
        verbose_name_plural = 'Характеристики'

    def __str__(self):
        return f'{self.name}: {self.value}'


class MainBanner(models.Model):
    text = models.CharField(max_length=300, verbose_name='Текст баннера')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, verbose_name='Продукт', null=True)
    image = models.ImageField(upload_to='banners/', verbose_name='Фото баннера/продукта')

    class Meta:
        verbose_name = 'Баннер'
        verbose_name_plural = 'Баннеры'

    def __str__(self):
        return self.text


class Promotion(models.Model):
    image = models.ImageField(upload_to='promotions/', verbose_name='Фото акции')

    class Meta:
        verbose_name = 'Акцию'
        verbose_name_plural = 'Акции'


class ProfileCustomer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    phone = models.CharField('Номер телефона', max_length=20)
    image = models.ImageField('Фото', upload_to='customers/', null=True, blank=True)
    region = models.CharField('Регион', max_length=100, null=True, blank=True)
    city = models.CharField('Город', max_length=100, null=True, blank=True)
    street = models.CharField('Улица', max_length=100, null=True, blank=True)
    house = models.CharField('Дом/Корпус', max_length=100, null=True, blank=True)
    flat = models.CharField('Квартира №', max_length=100, null=True, blank=True)

    class Meta:
        verbose_name = 'Профиль покупателя'
        verbose_name_plural = 'Профили покупателей'

    def __str__(self):
        return f'Покупатель {self.user.username}'


class FavoriteProduct(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Продукт')
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'

    def __str__(self):
        return f'Товар {self.product.name} пользователя {self.user.username}'






# Корзина и заказы


class Cart(models.Model):
    customer = models.OneToOneField(ProfileCustomer, on_delete=models.CASCADE, verbose_name='Покупатель')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    def __str__(self):
        return f'Корзина покупателя {self.customer.user.username} №: {self.pk}'

    class Meta:
        verbose_name = 'Корзину'
        verbose_name_plural = 'Корзины покупателей'

    @property
    def cart_total_price(self):
        products = self.productcart_set.all()
        price = sum([i.get_total_price for i in products])
        return price

    @property
    def cart_total_quantity(self):
        products = self.productcart_set.all()
        quantity = sum([i.quantity for i in products])
        return quantity


class ProductCart(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    quantity = models.IntegerField(default=0, verbose_name='В количестве')
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, verbose_name='Корзина')
    added_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')

    @property
    def get_total_price(self):
        return self.quantity * self.product.get_price()

    # get_old_price

    def __str__(self):
        return f'Товар {self.product.name} корзины №: {self.cart.pk}'

    class Meta:
        verbose_name = 'Товар в корзине'
        verbose_name_plural = 'Товары корзин'



class Region(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название региона')

    def __str__(self): return self.name

    class Meta: verbose_name = 'Регион'; verbose_name_plural = 'Регионы'


class City(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название города')
    region = models.ForeignKey(Region, on_delete=models.CASCADE, verbose_name='Регион', related_name='cities')

    def __str__(self): return self.name

    class Meta: verbose_name = 'Город'; verbose_name_plural = 'Города'


class Delivery(models.Model):
    customer = models.ForeignKey(ProfileCustomer, on_delete=models.CASCADE, verbose_name='Покупатель')
    phone = models.CharField(max_length=30, verbose_name='Номер получателя')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата оформления')
    region = models.ForeignKey(Region, on_delete=models.CASCADE, verbose_name='Регион')
    city = models.ForeignKey(City, on_delete=models.CASCADE, verbose_name='Город')
    address = models.CharField(max_length=100, verbose_name='Адрес')
    comment = models.CharField(max_length=250, verbose_name='Комментарий к заказу', null=True, blank=True)

    def __str__(self): return f'Доставка {self.customer.user.username}'

    class Meta: verbose_name = 'Доставку'; verbose_name_plural = 'Доставки'


class Order(models.Model):
    customer = models.ForeignKey(ProfileCustomer, on_delete=models.CASCADE, verbose_name='Покупатель')
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, verbose_name='Корзина')
    delivery = models.OneToOneField(Delivery, on_delete=models.CASCADE, verbose_name='Доставка')
    price = models.IntegerField(default=0, verbose_name='Цена заказа')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата заказа')
    completed = models.BooleanField(default=False, verbose_name='Статус оплаты')

    class Meta: verbose_name = 'Заказ'; verbose_name_plural = 'Заказы'


class ProductOrder(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name='Заказ', related_name='products')
    name = models.CharField(max_length=300, verbose_name='Название товара')
    slug = models.CharField(max_length=300, verbose_name='Слаг товара')
    price = models.IntegerField(default=0, verbose_name='Цена товара')
    photo = models.ImageField(upload_to='products/', verbose_name='Фото товара')
    quantity = models.IntegerField(default=0, verbose_name='Количество')
    total_price = models.IntegerField(default=0, verbose_name='Сумма')
