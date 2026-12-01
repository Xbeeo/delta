import re

from odoo import api, fields, models

CODE_MARKER = re.compile(r'\t--(.+?)--')

def _name_first_display_name(records, compute_super):
    ctx = records.env.context
    if ctx.get('formatted_display_name') or not ctx.get('display_default_code', True):
        return compute_super(records)
    formatted = records.with_context(formatted_display_name=True)
    compute_super(formatted)
    for record, formatted_record in zip(records, formatted):
        value = formatted_record.display_name
        record.display_name = CODE_MARKER.sub(r' [\1]', value) if value else value


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    def _compute_display_name(self):
        _name_first_display_name(
            self, lambda recs: super(ProductTemplate, recs)._compute_display_name()
        )

    qty_on_carton = fields.Float(
        string='Quantity On Carton',
        compute='_compute_qty_on_carton',
        digits=(16, 2),
    )
    carton_uom_name = fields.Char(
        compute='_compute_qty_on_carton',
    )

    @api.depends('qty_available', 'uom_id', 'uom_ids')
    def _compute_qty_on_carton(self):
        for product in self:
            qty = 0.0
            name = False
            packagings = product.uom_ids - product.uom_id
            if packagings:
                carton = min(
                    packagings,
                    key=lambda p: product.uom_id._compute_quantity(
                        1.0, p, round=False
                    ),
                )
                qty = product.uom_id._compute_quantity(
                    product.qty_available, carton, round=False
                )
                name = carton.name
            product.qty_on_carton = qty
            product.carton_uom_name = name


class ProductProduct(models.Model):
    _inherit = 'product.product'

    def _compute_display_name(self):
        _name_first_display_name(
            self, lambda recs: super(ProductProduct, recs)._compute_display_name()
        )

    qty_on_carton = fields.Float(
        string='Quantity On Carton',
        compute='_compute_qty_on_carton',
        digits=(16, 2),
    )
    carton_uom_name = fields.Char(
        compute='_compute_qty_on_carton',
    )

    @api.depends('qty_available', 'uom_id', 'uom_ids')
    def _compute_qty_on_carton(self):
        for product in self:
            qty = 0.0
            name = False
            packagings = product.uom_ids - product.uom_id

            if packagings:
                carton = min(
                    packagings,
                    key=lambda p: product.uom_id._compute_quantity(
                        1.0, p, round=False
                    ),
                )
                qty = product.uom_id._compute_quantity(
                    product.qty_available, carton, round=False
                )
                name = carton.name

            product.qty_on_carton = qty
            product.carton_uom_name = name