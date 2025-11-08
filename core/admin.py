from django.contrib import admin
from .models import Business, Customer, FamilyMember, Redemption

@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ('name', 'business_type', 'discount_percentage', 'is_active')
    list_filter = ('business_type', 'is_active')
    search_fields = ('name',)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'family_id', 'phone', 'is_active')
    search_fields = ('name', 'family_id')


@admin.register(FamilyMember)
class FamilyMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'relation', 'customer')


@admin.register(Redemption)
class RedemptionAdmin(admin.ModelAdmin):
    list_display = ('customer', 'business', 'bill_amount', 'discounted_amount', 'created_at')
    list_filter = ('business', 'created_at')
