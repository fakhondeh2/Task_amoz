from django.contrib import admin

from shop.models import Book, Review, Author, Profile, Tag, BookTag, Books_have_offer


# Register your models here.
class BookTag_Inline(admin.StackedInline):
    model = BookTag
    extra = 1
    fields = ("tag",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = ['__str__','isbn', 'price','author']
    inlines = [BookTag_Inline]
    exclude = ('tags',)



@admin.register(Books_have_offer)
class Books_have_offerAdmin(admin.ModelAdmin):

    list_display = ['__str__','isbn', 'price','author']
    inlines = [BookTag_Inline]
    exclude = ('tags',)









@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['__str__','book','rating', 'created_at']



@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['__str__','name','bio']


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['__str__','date_of_birth']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['__str__','name']