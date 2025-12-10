from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_migrate
from django.dispatch import receiver

from .models import Store, Product, Order, Review


@receiver(post_migrate)
def create_groups(sender, **kwargs):
    if sender.name != "shop":
        return
    vendors, _ = Group.objects.get_or_create(name="Vendors")
    buyers, _ = Group.objects.get_or_create(name="Buyers")

    store_ct = ContentType.objects.get_for_model(Store)
    product_ct = ContentType.objects.get_for_model(Product)
    order_ct = ContentType.objects.get_for_model(Order)
    review_ct = ContentType.objects.get_for_model(Review)

    vendor_perms = Permission.objects.filter(
        content_type__in=[store_ct, product_ct],
        codename__in=[
            "add_store",
            "change_store",
            "delete_store",
            "add_product",
            "change_product",
            "delete_product",
        ],
    )
    vendors.permissions.add(*vendor_perms)

    buyer_perms = Permission.objects.filter(
        content_type__in=[order_ct, review_ct],
        codename__in=["add_order", "add_review"],
    )
    buyers.permissions.add(*buyer_perms)

