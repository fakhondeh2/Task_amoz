import os
import random
from django.db.models import F , Count
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


def get_file_extension(filename):
    Base_name = os.path.basename(filename)
    name, ext = os.path.splitext(Base_name)
    return name, ext

def upload_image(instance, filename):
    rand_name = random.randint(1, 9999999999999999999999)
    name, ext = get_file_extension(filename)
    final_name = f"{instance.id}-{instance.title}-{rand_name}{ext}"
    return f"cover/{final_name}"

def upload_file(instance, filename):
    rand_name = random.randint(1, 9999999999999999999999)
    name, ext = get_file_extension(filename)
    final_name = f"{instance.id}-{instance.name}-{rand_name}{ext}"
    return f"resume/{final_name}"



# Create your models here.
class Profile(models.Model):
    date_of_birth = models.DateField(verbose_name="تاریخ تولد" , help_text="لطفا تاریخ تولدتان را وارد کنید")
    website = models.URLField(verbose_name="وبسایت" , help_text="لطفا آدرس نمونه کار (وبسایت ) خود را وارد کنید")
    def __str__(self):
        if hasattr(self, 'author'):
            return self.author.name
        return str(self.id)

    class Meta:
        db_table = 'Profile'
        verbose_name = 'profile'
        verbose_name_plural = 'profiles'
        ordering = ['author__name']


class AuthorQuerySet(models.QuerySet):
    def prolific(self, min_book=3):
        with_count=self.annotate(book_count=Count('books'))
        return with_count.filter(review_count__gte=min_book)




class Author(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام نویسنده", help_text="لطفا نام نویسنده را وارد کنید")
    bio = models.TextField(verbose_name="زندگی‌نامه", help_text="لطفا زندگی‌نامه نویسنده را وارد کنید" , null=True, blank=True)
    profile = models.OneToOneField(Profile , on_delete=models.CASCADE , related_name="author")
    resume = models.FileField(upload_to=upload_file , null=True , blank=True , verbose_name="رزومه", help_text="فایل رزومه نویسنده را بارگذاری کنید")

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'author'
        verbose_name = 'Author'
        verbose_name_plural = 'Authors'
        ordering = ['name']


class Tag (models.Model):
    name = models.CharField(max_length=150 , verbose_name="نام تگ" , help_text="لطفا اسم تگ رو وارد کنید")


    def __str__(self):
        return self.name
    class Meta:
        db_table = 'Tag'
        verbose_name = 'Tag'
        verbose_name_plural = 'Tags'
        ordering = ['name']



# class BookDiscountManager(models.Manager):
#     def get_queryset(self):
#         return super().get_queryset().filter(
#             discount_price__isnull=False
#         )






class BookQuerySet(models.QuerySet):
    def available(self):
        return self.filter(stock__gt=0,is_available=True)

    def on_sale(self):
        return self.filter(
            stock__gt=0,
            discount_price__isnull=False,
            discount_price__lte=F('price')
        )

    def by_author(self, name):
        return self.filter(author__name__icontains=name)

    def popular(self, min_reviews=10):
        with_count=self.annotate(review_count=Count('review'))
        return with_count.filter(review_count__gte=min_reviews)


class Book (models.Model):
    LANGUAGE_CHOICES = [
        ("fa","persian"),
        ("en","english"),
        ("ar","arabic"),
    ]
    title = models.CharField(max_length=100 , verbose_name="عنوان" , help_text="لطفا نام کتاب را وارد کنید" , db_index=True)
    isbn = models.CharField(max_length=17 , unique=True, verbose_name="شابک", help_text="لطفا کد شابک کتاب را وارد کنید")
    stock = models.PositiveIntegerField(verbose_name="موجودی در انبار", help_text="لطفا تعداد موجودی در انبار را وارد کنید",default=0)
    price = models.DecimalField(max_digits=10,decimal_places=2, verbose_name="قیمت", help_text="لطفا قیمت کتاب را وارد کنید")
    published_date = models.DateField(verbose_name="تاریخ انتشار", help_text="لطفا تاریخ انتشار کتاب را وارد کنید")
    author = models.ForeignKey(Author, on_delete=models.PROTECT, related_name="written_books" ,verbose_name="نویسنده", help_text="نویسنده این کتاب را انتخاب کنید")
    is_available=models.BooleanField(default=True , verbose_name="وضعیت دسترسی",help_text="وضعیت دسترسی کاربران به کتاب را انتخاب کنید")
    tags = models.ManyToManyField(Tag,through='BookTag',related_name="book_tags" , verbose_name="تگ ها",help_text="لطفا تگ های کتاب را وارد کنید",blank=True)
    cover = models.ImageField(upload_to=upload_image , null=True , blank=True , verbose_name="جلد کتاب", help_text="تصویر جلد کتاب را بارگذاری کنید")
    language = models.CharField(max_length=2 , choices=LANGUAGE_CHOICES , default="fa", verbose_name="زبان", help_text="زبان کتاب را انتخاب کنید")
    editor = models.ForeignKey(Author , related_name="edited_books" , verbose_name="تغییر دهنده ", help_text="لطفا ادیتور کتاب رو نام ببرید", on_delete=models.SET_NULL , null=True, blank=True)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="قیمت با تخفیف", help_text="لطفا قیمت با تخفیف کتاب را وارد کنید")
    objects = BookQuerySet.as_manager()



    def __str__(self):
        return self.title


    class Meta:
        db_table = 'Book'
        verbose_name = 'Book'
        verbose_name_plural = 'Books'
        ordering = ['-published_date']
        constraints=[
            models.CheckConstraint(
                condition=models.Q(price__gte=0),
                name='price_gte_0'
            )
        ]


class BookDiscountManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(
            discount_price__isnull=False
        )


class Books_have_offer(Book):
    discounted = BookDiscountManager()

    class Meta:
        proxy = True
        verbose_name_plural = 'Books have offer'





class ReviewQuerySet(models.QuerySet):
    def positive(self):
        return self.filter(rating__gte=4)



class Review (models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="review" ,verbose_name="کتاب", help_text="کتاب موردنظر را انتخاب کنید")
    rating = models.IntegerField(validators=[MinValueValidator(1) , MaxValueValidator(5)], verbose_name="امتیاز", help_text="امتیازی بین ۱ تا ۵ برای کتاب وارد کنید")
    comment = models.TextField(verbose_name="نظر", help_text="نظر خود را درباره کتاب بنویسید")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت نظر", help_text="زمان ثبت نظر به صورت خودکار ذخیره می‌شود")
    objects = ReviewQuerySet.as_manager()

    def __str__(self):
        return f"{self.book.title} - {self.rating}/5"



    class Meta:
        db_table = 'Review'
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        ordering = ['-created_at']







class BookTag(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag,on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'BookTag'
        constraints = [
            models.UniqueConstraint(
                fields=['book', 'tag'],
                name='unique_book_tag'
            )
        ]