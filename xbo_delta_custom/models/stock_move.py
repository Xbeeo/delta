from odoo import api, models, _
from odoo.exceptions import ValidationError
from odoo.tools import float_compare   # Safe way to compare float numbers


class StockMove(models.Model):
    _inherit = 'stock.move'   # Extend the existing stock.move model, no new table is created

    @api.constrains('quantity', 'product_uom_qty')   # Runs whenever either of these fields is saved
    def _check_quantity_not_greater_than_demand(self):
        for move in self:
            # Compare using the UoM rounding, because plain > on floats can give wrong results (e.g. 0.1 + 0.2)
            if float_compare(
                move.quantity,
                move.product_uom_qty,
                precision_rounding=move.product_uom.rounding,
            ) > 0:   # > 0 means quantity is greater than demand
                raise ValidationError(_(
                    "Quantity cannot be greater than demand for product '%(product)s'.\n"
                    "Demand: %(demand)s, Quantity: %(qty)s",
                    product=move.product_id.display_name,   # Product name in the message so the user knows which line
                    demand=move.product_uom_qty,
                    qty=move.quantity,
                ))