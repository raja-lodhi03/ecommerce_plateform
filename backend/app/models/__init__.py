# Import every model here so Base.metadata knows about all tables.
from app.models.address import Address
from app.models.cart import CartItem
from app.models.category import Category
from app.models.counter import IdCounter
from app.models.coupon import Coupon, CouponType, CouponUsage
from app.models.order import Order, OrderItem, OrderStatus, OrderStatusHistory
from app.models.otp import OtpCode, OtpPurpose
from app.models.product import Product, ProductImage
from app.models.review import Review
from app.models.user import Role, SellerProfile, User
from app.models.wishlist import WishlistItem