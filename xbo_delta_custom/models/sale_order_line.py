from odoo import api, fields, models

UNIT_NAMES = ('units', 'unit', 'pcs', 'pc')

class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    sr_no = fields.Integer(
        string='Sr#',
        compute='_compute_sr_no',
        store=False
    )

    product_categ_id = fields.Many2one(
        comodel_name='product.category',
        string='Product Category',
        related='product_id.categ_id',
        store=True,
        readonly=True,
    )

    is_carton_uom = fields.Boolean(
        compute='_compute_is_carton_uom',
        store=False,
    )

    unit_price = fields.Float(
        string='Unit Price',
        compute='_compute_unit_price',
        store=False,
    )

    carton_price = fields.Float(
        string='Carton Price',
        related='price_unit',
        store=False,
    )

    pcs_qty = fields.Float(
        string='Pcs',
        compute='_compute_pcs_qty',
        store=False,
    )

    @api.depends(
        'product_uom_qty',
        'product_uom_id',
        'product_uom_id.relative_factor',
    )
    def _compute_pcs_qty(self):
        for line in self:
            if line.display_type:
                line.pcs_qty = 0.0
                continue

            factor = line.product_uom_id.relative_factor or 0.0
            line.pcs_qty = line.product_uom_qty * factor

    @api.depends('product_uom_id', 'product_uom_id.name')
    def _compute_is_carton_uom(self):
        for line in self:
            uom_name = (
                    line.product_uom_id.with_context(lang='en_US').name or ''
            ).strip().lower()

            line.is_carton_uom = bool(
                line.product_uom_id and uom_name not in UNIT_NAMES
            )

    @api.depends(
        'product_id',
        'order_id.pricelist_id',
        'order_id.partner_id',
        'order_id.date_order',
        'product_uom_id',
    )
    def _compute_unit_price(self):
        for line in self:
            if line.product_id and line.order_id.pricelist_id:
                line.unit_price = line.order_id.pricelist_id._get_product_price(
                    line.product_id,
                    1.0,
                    uom=line.product_id.uom_id,
                    date=line.order_id.date_order,
                )
            else:
                line.unit_price = line.product_id.list_price or 0.0

    @api.depends('order_id.order_line')
    def _compute_sr_no(self):
        for order in self.mapped('order_id'):
            sr = 1
            for line in order.order_line.sorted('sequence'):
                line.sr_no = sr
                sr += 1


    def _prepare_invoice_line(self, **optional_values):
        res = super()._prepare_invoice_line(**optional_values)
        res.update({
            'unit_price': self.unit_price or 0.0,
        })
        return res