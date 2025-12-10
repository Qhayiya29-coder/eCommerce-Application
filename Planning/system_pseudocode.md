When a user registers, they choose a role as Vendor or Buyer. The system creates the account, assigns it to the correct group, and logs them in, redirecting them to either the vendor dashboard or the home page.

Vendors can see their dashboard listing their stores and can create, edit, or delete stores and products, but only within their own stores. Permissions and ownership are always checked before saving any changes.

Buyers can browse all products publicly and manage a cart stored in their session. They can add, update, or remove items, and checkout only if the cart is not empty. During checkout, an order is created with order items for each product, an invoice is emailed, and the cart is cleared.

Reviews can be submitted by authenticated buyers. If the buyer purchased the product, the review is marked as verified before saving.

Password reset involves requesting a token via email, which must be valid and unused for resetting the password. Expired or used tokens are rejected and cleaned up.

All modifying actions are protected with login checks, permission checks, and ownership validations to ensure users can only manage their own stores, products, and orders.