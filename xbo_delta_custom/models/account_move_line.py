# -*- coding: utf-8 -*-

from odoo import fields, models, api
from odoo.orm.decorators import readonly

UNIT_NAMES = ('units', 'unit', 'pcs', 'pc')

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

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
        string='Unit Price',readonly=True,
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
        'quantity',
        'product_uom_id',
        'product_uom_id.relative_factor',
    )
    def _compute_pcs_qty(self):
        for line in self:
            if not line.product_uom_id:
                line.pcs_qty = 0.0
                continue

            factor = line.product_uom_id.relative_factor or 0.0
            line.pcs_qty = line.quantity * factor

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
        'move_id.invoice_line_ids.sequence',
        'move_id.invoice_line_ids.display_type',
    )
    def _compute_sr_no(self):
        for line in self:
            line.sr_no = 0

        for move in self.move_id:
            product_lines = move.invoice_line_ids.filtered(
                lambda l: l.display_type == 'product'
            ).sorted(lambda l: (l.sequence, l.id))

            numbering = {
                l: index for index, l in enumerate(product_lines, start=1)
            }

            for line in self.filtered(lambda l: l.move_id == move):
                line.sr_no = numbering.get(line, 0)